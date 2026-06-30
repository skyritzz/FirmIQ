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
    QUERY_CLASSIFICATION_PROMPT,
    QUERY_EXPANSION_PROMPT,
    CONTEXT_TEMPLATE,
)
from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import rerank_results
from agents.citation_agent import extract_citations, compute_grounding_score

logger = logging.getLogger(__name__)


@dataclass
class QueryState:
    """State object flowing through the LangGraph agent pipeline."""
    query: str
    language: str = "en"
    filters: dict = field(default_factory=dict)
    query_type: str = "factual"
    expanded_queries: list[str] = field(default_factory=list)
    retrieved_chunks: list[dict] = field(default_factory=list)
    is_sufficient: bool = True
    answer: str = ""
    citations: list[dict] = field(default_factory=list)
    grounding_score: float = 0.0
    latency_ms: int = 0
    error: Optional[str] = None
    graph_relationships: list[str] = field(default_factory=list)


async def call_ollama(prompt: str, system: str = "", stream: bool = False, num_predict: int = 2048) -> Any:
    """Call Ollama API for LLM inference.

    Args:
        prompt: The user prompt
        system: Optional system prompt
        stream: Whether to stream the response
        num_predict: Maximum number of tokens to generate

    Returns:
        Full response text or async generator of tokens
    """
    url = f"{settings.OLLAMA_URL}/api/generate"
    payload = {
        "model": settings.OLLAMA_MODEL,
        "prompt": prompt,
        "system": system,
        "stream": stream,
        "keep_alive": -1,
        "options": {
            "temperature": 0.3,
            "top_p": 0.9,
            "num_predict": num_predict,
        },
    }

    if stream:
        return _stream_ollama(url, payload)
    else:
        logger.info(f"Ollama request started: {num_predict} tokens")
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, json=payload)
            response.raise_for_status()
            logger.info("Ollama request finished")
            return response.json().get("response", "")


async def _stream_ollama(url: str, payload: dict) -> AsyncGenerator[str, None]:
    """Stream tokens from Ollama."""
    async with httpx.AsyncClient(timeout=120.0) as client:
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


async def classify_query(state: QueryState) -> QueryState:
    """Classify the query type: factual / comparative / summary / timeline."""
    print("DEBUG: classify_query started", flush=True)
    try:
        prompt = QUERY_CLASSIFICATION_PROMPT.format(query=state.query)
        print("DEBUG: classify_query formatted prompt", flush=True)
        result = await call_ollama(prompt, num_predict=10)
        print(f"DEBUG: classify_query result {result}", flush=True)
        result = result.strip().lower()

        valid_types = ["factual", "comparative", "summary", "timeline"]
        if result in valid_types:
            state.query_type = result
        else:
            state.query_type = "factual"

        logger.info(f"Query classified as: {state.query_type}")
    except Exception as e:
        logger.error(f"Query classification failed: {e}")
        state.query_type = "factual"

    return state


async def expand_query(state: QueryState) -> QueryState:
    """Generate alternative query phrasings for HyDE-lite retrieval."""
    try:
        prompt = QUERY_EXPANSION_PROMPT.format(query=state.query)
        result = await asyncio.wait_for(call_ollama(prompt, num_predict=100), timeout=10.0)
        expansions = [q.strip() for q in result.strip().split("\n") if q.strip()][:1]
        state.expanded_queries = expansions
        logger.info(f"Generated {len(expansions)} query expansions")
    except asyncio.TimeoutError:
        logger.warning("Query expansion timed out after 10s, skipping.")
        state.expanded_queries = []
    except Exception as e:
        logger.error(f"Query expansion failed: {e}")
        state.expanded_queries = []

    return state


async def decompose_query(state: QueryState) -> QueryState:
    """Decompose a complex comparative query into sub-queries."""
    try:
        from agents.prompts import QUERY_DECOMPOSITION_PROMPT
        prompt = QUERY_DECOMPOSITION_PROMPT.format(query=state.query)
        result = await asyncio.wait_for(call_ollama(prompt, num_predict=100), timeout=10.0)
        sub_queries = [q.strip() for q in result.strip().split("\n") if q.strip()][:2]
        state.expanded_queries = sub_queries
        logger.info(f"Decomposed into {len(sub_queries)} sub-queries")
    except Exception as e:
        logger.error(f"Query decomposition failed: {e}")
        state.expanded_queries = []
    return state


async def extract_filters(state: QueryState) -> QueryState:
    """Extract metadata filters from the query using LLM."""
    try:
        import json
        from agents.prompts import FILTER_EXTRACTION_PROMPT
        prompt = FILTER_EXTRACTION_PROMPT.format(query=state.query)
        result = await asyncio.wait_for(call_ollama(prompt, num_predict=50), timeout=5.0)
        
        # Parse JSON
        start = result.find('{')
        end = result.rfind('}') + 1
        if start != -1 and end != 0:
            extracted = json.loads(result[start:end])
            if isinstance(extracted, dict):
                state.filters.update(extracted)
                logger.info(f"Extracted filters: {extracted}")
    except Exception as e:
        logger.error(f"Filter extraction failed: {e}")
    return state


async def retrieve(state: QueryState) -> QueryState:
    """Retrieve relevant chunks using hybrid search and graph search."""
    try:
        from retrieval.graph_search import search_graph
        # Run graph search
        state.graph_relationships = await search_graph(state.query, state.filters)

        # Search with original query
        results = await hybrid_search(state.query, top_k=10, filters=state.filters)

        # Also search with expanded queries and merge
        for expanded_query in state.expanded_queries:
            expanded_results = await hybrid_search(expanded_query, top_k=5, filters=state.filters)
            # Add unique results
            seen_texts = {r["text"] for r in results}
            for r in expanded_results:
                if r["text"] not in seen_texts:
                    results.append(r)
                    seen_texts.add(r["text"])

        # Rerank combined results to top-5
        state.retrieved_chunks = rerank_results(state.query, results, top_k=5)
        logger.info(f"Retrieved and reranked {len(state.retrieved_chunks)} chunks")

    except Exception as e:
        logger.error(f"Retrieval failed: {e}")
        state.retrieved_chunks = []
        state.error = f"Retrieval failed: {str(e)}"

    return state


async def assess_sufficiency(state: QueryState) -> QueryState:
    """Check if retrieved context is sufficient (>2 chunks with score >0.7)."""
    if not state.retrieved_chunks:
        state.is_sufficient = False
        return state

    # Simple heuristic: at least 2 chunks with rerank/rrf score > 0.7
    high_score_chunks = [
        c for c in state.retrieved_chunks
        if c.get("rerank_score", c.get("rrf_score", c.get("score", 0))) > 0.3
    ]
    state.is_sufficient = len(high_score_chunks) >= 2
    logger.info(f"Sufficiency check: {state.is_sufficient} ({len(high_score_chunks)} high-score chunks)")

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
        stream = await call_ollama(prompt, system=SYNTHESIS_SYSTEM_PROMPT, stream=True)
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
    # Stage 1: Classify query and Extract Filters (concurrently)
    yield {"event": "status", "data": {"stage": "classifying"}}
    print("DEBUG: yielded status classifying", flush=True)
    import asyncio
    classify_task = asyncio.create_task(classify_query(state))
    filter_task = asyncio.create_task(extract_filters(state))
    print("DEBUG: awaiting gather", flush=True)
    await asyncio.gather(classify_task, filter_task)
    print("DEBUG: gather completed", flush=True)
    
    # Stage 2: Expand or Decompose query
    if state.query_type == "comparative":
        yield {"event": "status", "data": {"stage": "decomposing"}}
        state = await decompose_query(state)
    elif state.query_type not in ["summary", "factual"]:
        yield {"event": "status", "data": {"stage": "expanding"}}
        state = await expand_query(state)
    else:
        state.expanded_queries = []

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
    sources = []
    for chunk in state.retrieved_chunks:
        sources.append({
            "document_id": chunk.get("document_id"),
            "filename": chunk.get("filename", "Unknown"),
            "page": chunk.get("page_number"),
            "section": chunk.get("section", "General"),
            "chunk_text": chunk.get("text", "")[:300],
            "score": round(chunk.get("rerank_score", chunk.get("rrf_score", chunk.get("score", 0))), 3),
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
