"""LangGraph query agent — orchestrates the full query → retrieve → synthesize → cite pipeline."""

import json
import logging
import time
import asyncio
from typing import Any, AsyncGenerator, Optional
from dataclasses import dataclass, field

import httpx

from core.config import settings
from agents.prompts import (
    SYNTHESIS_SYSTEM_PROMPT,
    SYNTHESIS_USER_TEMPLATE,
    QUERY_ANALYSIS_PROMPT,
    CONTEXT_TEMPLATE,
)
from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import rerank_results
from agents.citation_agent import extract_citations, compute_grounding_score

logger = logging.getLogger(__name__)

def get_calibration_params() -> dict:
    """Load scoring calibration parameters from calibration.json."""
    import os
    calib_path = os.path.join(os.path.dirname(__file__), "..", "core", "calibration.json")
    default_params = {
        "bias": 0.0,
        "temperature": 1.0,
        "sufficiency_threshold": 1.5
    }
    
    if os.path.exists(calib_path):
        try:
            with open(calib_path, "r") as f:
                params = json.load(f)
                # Merge with defaults in case some keys are missing
                return {**default_params, **params}
        except Exception as e:
            logger.warning(f"Failed to load calibration.json, using defaults: {e}")
            return default_params
    return default_params



@dataclass
class QueryState:
    """State object flowing through the LangGraph agent pipeline."""
    query: str
    language: str = "en"
    filters: dict = field(default_factory=dict)
    query_type: str = "factual"
    expanded_queries: list[str] = field(default_factory=list)
    hypothetical_excerpt: str = ""
    retrieved_chunks: list[dict] = field(default_factory=list)
    is_sufficient: bool = True
    answer: str = ""
    citations: list[dict] = field(default_factory=list)
    grounding_score: float = 0.0
    latency_ms: int = 0
    error: Optional[str] = None
    graph_relationships: list[str] = field(default_factory=list)


async def call_ollama(prompt: str, system: str = "", stream: bool = False, num_predict: int = 2048, temperature: float = 0.3, num_ctx: int = 8192) -> Any:
    """Call Ollama API for LLM inference.

    Args:
        prompt: The user prompt
        system: Optional system prompt
        stream: Whether to stream the response
        num_predict: Maximum number of tokens to generate
        temperature: Temperature for sampling (0.0 for deterministic)
        num_ctx: Context window size

    Returns:
        Full response text or async generator of tokens
    """
    url = f"{settings.OLLAMA_URL}/api/generate"
    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": prompt,
        "system": system,
        "stream": stream,
        "keep_alive": "5m",
        "options": {
            "temperature": temperature,
            "top_p": 0.9,
            "num_predict": num_predict,
            "num_ctx": num_ctx,
        },
    }

    if stream:
        return _stream_ollama(url, payload)
    else:
        logger.info(f"Ollama request started: {num_predict} tokens")
        async with httpx.AsyncClient(timeout=600.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            logger.info("Ollama request finished")
            return response.json().get("response", "")


async def _stream_ollama(url: str, payload: dict) -> AsyncGenerator[str, None]:
    """Stream tokens from Ollama."""
    async with httpx.AsyncClient(timeout=600.0) as client:
        async with client.stream("POST", url, json=payload) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line:
                    try:
                        data = json.loads(line)
                        token = data.get("response", "")
                        if token:
                            yield token
                        if data.get("done", False):
                            break
                    except json.JSONDecodeError:
                        continue


async def analyze_query(state: QueryState) -> QueryState:
    """Analyze the query in one shot: classification, expansion, filters."""
    try:
        prompt = QUERY_ANALYSIS_PROMPT.format(query=state.query)
        result = await asyncio.wait_for(call_ollama(prompt, num_predict=150), timeout=15.0)
        
        # Parse JSON
        start = result.find('{')
        end = result.rfind('}') + 1
        if start != -1 and end != 0:
            json_str = result[start:end]
            try:
                parsed = json.loads(json_str)
            except json.JSONDecodeError as e:
                # Try cleaning up markdown block artifacts if any
                import re
                json_str = re.sub(r'```json\n?', '', json_str)
                json_str = re.sub(r'```\n?', '', json_str)
                try:
                    parsed = json.loads(json_str)
                except Exception as ex:
                    logger.error(f"JSON Parse Error: {ex}. Raw string: {json_str}")
                    parsed = {}
            
            state.query_type = parsed.get("query_type", "factual")
            state.expanded_queries = parsed.get("expanded_queries", [])[:2]
            state.expanded_queries = parsed.get("expanded_queries", [])
            
            filters = parsed.get("filters", {})
            if isinstance(filters, dict) and filters.get("doc_type") != "null":
                # Remove nulls
                filters = {k: v for k, v in filters.items() if v and v != "null"}
                
                # Fix doc_type if it is a list
                if "doc_type" in filters and isinstance(filters["doc_type"], list):
                    if len(filters["doc_type"]) > 0:
                        filters["doc_type"] = filters["doc_type"][0]
                    else:
                        del filters["doc_type"]
                        
                state.filters.update(filters)
                
            logger.info(f"Analyzed query: type={state.query_type}, expanded={len(state.expanded_queries)}, filters={filters}")
    except asyncio.TimeoutError:
        logger.warning("Query analysis timed out after 15s")
        state.query_type = "factual"
    except Exception as e:
        logger.error(f"Query analysis failed: {e}")
        state.query_type = "factual"

    return state


async def retrieve(state: QueryState) -> QueryState:
    """Retrieve relevant chunks using hybrid search and graph search."""
    try:
        from retrieval.graph_search import search_graph
        
        # Combine original query and expanded queries
        all_queries = [state.query] + state.expanded_queries
        
        # Run graph search for all queries
        for q in all_queries:
            rels = await search_graph(q, state.filters)
            for r in rels:
                if r not in state.graph_relationships:
                    state.graph_relationships.append(r)

        # Search with original query for vector search
        results = await hybrid_search(
            query=state.query,
            top_k=20, 
            filters=state.filters
        )

        # Also search with expanded queries and merge
        for expanded_query in state.expanded_queries:
            expanded_results = await hybrid_search(
                query=expanded_query,
                top_k=20, 
                filters=state.filters
            )
            # Add unique results
            seen_texts = {r["text"] for r in results}
            for r in expanded_results:
                if r["text"] not in seen_texts:
                    results.append(r)
                    seen_texts.add(r["text"])

        # Rerank combined results or bypass for summary
        if state.query_type == "summary":
            # Cross-encoders are trained for QA and will heavily penalize chunks that don't "answer" a summary request.
            # Bypass the reranker entirely and rely on BM25 (which matches the document name) + Vector fusion.
            results.sort(key=lambda x: x.get("rrf_score", 0), reverse=True)
            state.retrieved_chunks = results[:15]
            logger.info(f"Bypassed reranker for summary query. Returning top 15 RRF chunks.")
        else:
            state.retrieved_chunks = rerank_results(state.query, results, top_k=5)
            logger.info(f"Retrieved and reranked {len(state.retrieved_chunks)} chunks")

    except Exception as e:
        logger.error(f"Retrieval failed: {e}")
        state.retrieved_chunks = []
        state.error = f"Retrieval failed: {str(e)}"

    return state


async def assess_sufficiency(state: QueryState) -> QueryState:
    """Check if retrieved context is sufficient based on raw cross-encoder logit."""
    if not state.retrieved_chunks:
        state.is_sufficient = False
        return state

    calib = get_calibration_params()
    threshold = calib["sufficiency_threshold"]

    # Sufficiency gate must run on the raw cross-encoder logit
    high_score_chunks = [
        c for c in state.retrieved_chunks
        if c.get("rerank_score", c.get("rrf_score", c.get("score", 0))) >= threshold
    ]
    # At least 2 chunks meeting the absolute threshold
    state.is_sufficient = len(high_score_chunks) >= 2
    logger.info(f"Sufficiency check: {state.is_sufficient} ({len(high_score_chunks)} chunks >= {threshold} raw logit)")

    return state


def build_context(chunks: list[dict]) -> str:
    """Build the context string from retrieved chunks for the synthesis prompt."""
    context_parts = []
    seen_docs = {}

    for chunk in chunks:
        doc_id = chunk.get("document_id", 0)
        if doc_id not in seen_docs:
            seen_docs[doc_id] = len(seen_docs) + 1

        doc_index = seen_docs[doc_id]
        context_parts.append(CONTEXT_TEMPLATE.format(
            doc_index=doc_index,
            page_number=chunk.get("page_number", "?"),
            filename=chunk.get("filename", "Unknown"),
            section=chunk.get("section", "General"),
            text=chunk.get("parent_text", chunk.get("text", "")),
        ))

    return "\n".join(context_parts)


async def synthesize_stream(state: QueryState) -> AsyncGenerator[str, None]:
    """Stream the synthesis response from the LLM."""
    context = build_context(state.retrieved_chunks)
    
    if state.graph_relationships:
        graph_text = "\\n".join(state.graph_relationships)
        context = f"--- GRAPH RELATIONSHIPS ---\\n{graph_text}\\n\\n--- DOCUMENT CHUNKS ---\\n{context}"
        
    prompt = SYNTHESIS_USER_TEMPLATE.format(query=state.query, context=context)

    full_response = ""
    try:
        lang_map = {"en": "English", "hi": "Hindi", "mr": "Marathi"}
        full_lang = lang_map.get(state.language, "English")
        system_prompt = SYNTHESIS_SYSTEM_PROMPT.format(language=full_lang)
        stream = await call_ollama(prompt, system=system_prompt, stream=True)
        async for token in stream:
            full_response += token
            yield token
    except Exception as e:
        error_msg = f"Error generating response: {str(e)}"
        logger.error(error_msg)
        yield error_msg
        full_response = error_msg

    state.answer = full_response


async def run_query_pipeline(
    query: str,
    language: str = "en",
    filters: Optional[dict] = None,
) -> AsyncGenerator[dict, None]:
    """Run the full query pipeline and yield SSE events.

    Pipeline: classify → expand → retrieve → assess → synthesize → cite

    Yields SSE-compatible event dicts:
        {"event": "status", "data": {"stage": "..."}}
        {"event": "token", "data": {"text": "..."}}
        {"event": "citations", "data": {"sources": [...]}}
        {"event": "metadata", "data": {...}}
        {"event": "done", "data": {}}
    """
    start_time = time.time()
    state = QueryState(
        query=query,
        language=language,
        filters=filters or {},
    )

    print("DEBUG: pipeline started", flush=True)
    # Stage 1: Analyze query (single shot for classification, expansion, filters)
    yield {"event": "status", "data": {"stage": "analyzing"}}
    state = await analyze_query(state)

    # Stage 3: Retrieve
    yield {"event": "status", "data": {"stage": "retrieving"}}
    state = await retrieve(state)

    if state.error:
        yield {"event": "error", "data": {"message": state.error}}
        yield {"event": "done", "data": {}}
        return

    # Stage 4: Assess sufficiency
    if state.query_type == "summary":
        state.is_sufficient = True
    else:
        state = await assess_sufficiency(state)

    # Stage 5: Synthesize (streaming)
    yield {"event": "status", "data": {"stage": "synthesizing"}}

    full_answer = ""
    async for token in synthesize_stream(state):
        full_answer += token
        yield {"event": "token", "data": {"text": token}}

    state.answer = full_answer

    # Stage 6: Extract citations
    yield {"event": "status", "data": {"stage": "citing"}}
    state.citations = extract_citations(state.answer, state.retrieved_chunks)
    state.grounding_score = compute_grounding_score(state.answer, state.citations)

    # Yield citations
    import math
    sources = []
    
    calib = get_calibration_params()
    bias = calib["bias"]
    temperature = calib["temperature"]

    seen_docs_ui = set()
    for chunk in state.retrieved_chunks:
        doc_id = chunk.get("document_id")
        if doc_id not in seen_docs_ui:
            seen_docs_ui.add(doc_id)
            
            raw_score = chunk.get("rerank_score", chunk.get("rrf_score", chunk.get("score", 0)))
            try:
                # Fixed Platt scaling instead of per-query dynamic shift
                normalized_score = 1 / (1 + math.exp(-(raw_score - bias) / temperature))
            except Exception:
                normalized_score = 0.5
                
            sources.append({
                "document_id": doc_id,
                "filename": chunk.get("filename", "Unknown"),
                "page": chunk.get("page_number"),
                "section": chunk.get("section", "General"),
                "chunk_text": chunk.get("text", "")[:300],
                "score": round(normalized_score, 3),
            })
            
    yield {"event": "citations", "data": {"sources": sources}}

    # Yield metadata
    latency_ms = int((time.time() - start_time) * 1000)
    state.latency_ms = latency_ms

    doc_ids = list(set(c.get("document_id") for c in state.retrieved_chunks if c.get("document_id")))

    yield {
        "event": "metadata",
        "data": {
            "grounding_score": round(state.grounding_score, 2),
            "chunks_used": len(state.retrieved_chunks),
            "latency_ms": latency_ms,
            "query_type": state.query_type,
            "is_sufficient": state.is_sufficient,
            "doc_ids_used": doc_ids,
        },
    }

    yield {"event": "done", "data": {}}
