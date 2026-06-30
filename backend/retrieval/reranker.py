"""Cross-encoder reranker using FastEmbed."""

from loguru import logger
import numpy as np

# Use FastEmbed for much faster local cross-encoder reranking
from fastembed.rerank.cross_encoder import TextCrossEncoder

# Global reranker instance (lazy loaded)
_reranker = None


def get_reranker():
    """Get or create the FastEmbed reranker model instance."""
    global _reranker

    if _reranker is not None:
        return _reranker

    try:
        logger.info("Loading FastEmbed BGE reranker model...")
        _reranker = TextCrossEncoder(model_name="BAAI/bge-reranker-base")
        logger.info("✅ FastEmbed BGE reranker loaded successfully")
        return _reranker
    except Exception as e:
        logger.warning(f"Reranker model unavailable: {e}. Will skip reranking.")
        return None


def rerank_results(
    query: str,
    results: list[dict],
    top_k: int = 5,
) -> list[dict]:
    """Rerank search results using FastEmbed cross-encoder model.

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
        # FastEmbed TextCrossEncoder expects pairs as tuples or strings but typically:
        # texts = [query]
        # documents = [r.get("text", "") for r in results]
        
        # We need to construct a list of (query, document) tuples:
        pairs = [(query, r.get("text", "")) for r in results]

        # Score all pairs
        scores = list(reranker.rerank(query, [r.get("text", "") for r in results]))
        # Note: fastembed rerank yields numpy arrays of scores, one per document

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
