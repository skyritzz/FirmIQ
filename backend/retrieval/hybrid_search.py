"""Hybrid search with Reciprocal Rank Fusion (RRF) of vector + BM25 results."""

import logging
from typing import Optional

from ingestion.embedder import embed_query
from retrieval.vector_store import search_vectors
from retrieval.bm25_store import search_bm25

logger = logging.getLogger(__name__)


def reciprocal_rank_fusion(
    result_lists: list[list[dict]],
    k: int = 60,
) -> list[dict]:
    """Fuse multiple ranked lists using Reciprocal Rank Fusion.

    RRF score = sum over lists of: 1 / (k + rank)
    where rank is 1-indexed position in each list.

    Args:
        result_lists: List of ranked result lists
        k: RRF constant (default 60)

    Returns:
        Fused and re-ranked list of results
    """
    scores = {}
    result_map = {}

    for result_list in result_lists:
        for rank, result in enumerate(result_list, 1):
            # Use chunk text as unique key
            key = result.get("text", "")
            if not key:
                continue

            if key not in scores:
                scores[key] = 0.0
                result_map[key] = result

            scores[key] += 1.0 / (k + rank)

    # Sort by fused score
    sorted_keys = sorted(scores.keys(), key=lambda x: scores[x], reverse=True)

    fused = []
    for key in sorted_keys:
        result = result_map[key].copy()
        result["rrf_score"] = scores[key]
        fused.append(result)

    return fused


async def hybrid_search(
    query: str,
    hypothetical_excerpt: str = "",
    top_k: int = 10,
    filters: Optional[dict] = None,
) -> list[dict]:
    """Perform hybrid search combining vector and BM25 retrieval with RRF fusion.

    Pipeline:
    1. Embed query with BGE-M3
    2. Vector search in Qdrant (top-20)
    3. BM25 keyword search (top-20)
    4. RRF fusion (k=60) → top-k results

    Args:
        query: The search query
        top_k: Number of final results to return
        filters: Optional filters (doc_type, date_range)

    Returns:
        Fused list of results sorted by RRF score
    """
    logger.info(f"Hybrid search for: '{query[:80]}...'")

    # Step 1: Embed query
    from fastapi.concurrency import run_in_threadpool
    import asyncio
    
    # Global lock to serialize PyTorch inference to prevent CPU deadlocks
    from fastapi.concurrency import run_in_threadpool
    
    try:
        text_to_embed = hypothetical_excerpt if hypothetical_excerpt else query
        query_embedding = await run_in_threadpool(embed_query, text_to_embed)
    except Exception as e:
        logger.error(f"Embedding failed: {e}")
        query_embedding = None

    # Step 2: Vector search
    vector_results = []
    if query_embedding:
        try:
            vector_results = await run_in_threadpool(
                search_vectors, query_embedding, 50, filters
            )
            logger.info(f"  Vector search: {len(vector_results)} results")
        except Exception as e:
            logger.error(f"Vector search failed: {e}")

    # Step 3: BM25 search
    bm25_results = []
    try:
        bm25_results = search_bm25(query, top_k=50, filters=filters)
        logger.info(f"  BM25 search: {len(bm25_results)} results")
    except Exception as e:
        logger.error(f"BM25 search failed: {e}")

    # If both searches failed, return empty
    if not vector_results and not bm25_results:
        logger.warning("Both vector and BM25 searches returned no results")
        return []

    # Step 4: RRF fusion
    result_lists = [r for r in [vector_results, bm25_results] if r]
    fused = reciprocal_rank_fusion(result_lists, k=60)

    # Return top-k
    final = fused[:top_k]
    logger.info(f"  Hybrid search returned {len(final)} fused results")

    # Add rank
    for i, result in enumerate(final):
        result["rank"] = i + 1

    return final
