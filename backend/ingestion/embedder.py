"""Embedding utilities using FastEmbed."""

import logging
from fastembed import TextEmbedding
from core.config import settings

logger = logging.getLogger(__name__)

# Global embedder instance
_embedder = None

def get_embedder():
    """Get or create the FastEmbed TextEmbedding instance."""
    global _embedder
    if _embedder is None:
        logger.info("Loading FastEmbed TextEmbedding model...")
        # Using a fast, lightweight model with 384 dimensions matching current DB
        _embedder = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        logger.info("✅ FastEmbed TextEmbedding loaded successfully")
    return _embedder

def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a list of texts using FastEmbed.

    Args:
        texts: List of strings to embed

    Returns:
        List of embedding vectors
    """
    if not texts:
        return []

    try:
        embedder = get_embedder()
        # FastEmbed returns a generator of numpy arrays
        embeddings_gen = embedder.embed(texts)
        return [list(emb) for emb in embeddings_gen]
    except Exception as e:
        logger.error(f"Error getting FastEmbed embedding: {e}")
        raise RuntimeError(f"FastEmbed embedding failed: {e}")


def embed_query(text: str) -> list[float]:
    """Generate an embedding for a single query."""
    embeddings = embed_texts([text])
    return embeddings[0] if embeddings else [0.0] * 384


def get_embedding_dim() -> int:
    """Return the dimensionality of the embeddings."""
    return 384
