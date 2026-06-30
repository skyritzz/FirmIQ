"""Cross-encoder reranker using BGE-reranker-base."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Global reranker instance (lazy loaded)
_reranker = None


def get_reranker():
    """Get or create the reranker model instance."""
    global _reranker

    if _reranker is not None:
        return _reranker

    try:
        from sentence_transformers import CrossEncoder
        logger.info("Loading BGE reranker model...")
        _reranker = CrossEncoder("BAAI/bge-reranker-base", max_length=512)
        logger.info("✅ BGE reranker loaded successfully")
        return _reranker
    except Exception as e:
        logger.warning(f"Reranker model unavailable: {e}. Will skip reranking.")
        return None


def rerank_results(
    query: str,
    results: list[dict],
    top_k: int = 5,
) -> list[dict]:
    """Rerank search results using cross-encoder model.

    Args:
        query: The original query
        results: List of search results with 'text' field
        top_k: Number of results to return after reranking

    Returns:
        Reranked list of results (top-k)
    """
    if not results:
        return []

    reranker = get_reranker()

    if reranker is None:
        # Fallback: just return top-k by existing score
        logger.info("Reranker unavailable, using original ranking")
        return results[:top_k]

    try:
        # Create query-document pairs
        pairs = [(query, r.get("text", "")) for r in results]

        # Score all pairs
        scores = reranker.predict(pairs)

        # Attach reranker scores
        for result, score in zip(results, scores):
            result["rerank_score"] = float(score)

        # Sort by reranker score
        reranked = sorted(results, key=lambda x: x.get("rerank_score", 0), reverse=True)

        # Return top-k
        final = reranked[:top_k]

        # Update ranks
        for i, result in enumerate(final):
            result["rank"] = i + 1

        logger.info(f"Reranked {len(results)} results → top {len(final)}")
        return final

    except Exception as e:
        logger.error(f"Reranking failed: {e}. Using original ranking.")
        return results[:top_k]
