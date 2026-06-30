"""Embedding utilities using Ollama."""

import logging
import requests
from core.config import settings

logger = logging.getLogger(__name__)

# Use all-minilm which has 384 dimensions matching the current DB
OLLAMA_EMBED_MODEL = "all-minilm"

def get_embedder():
    """No-op for Ollama, but kept for compatibility if needed."""
    return None, "ollama"

def embed_texts(texts: list[str]) -> list[list[float]]:
    """Embed a list of texts using Ollama.

    Args:
        texts: List of strings to embed

    Returns:
        List of embedding vectors
    """
    if not texts:
        return []

    embeddings = []
    for text in texts:
        try:
            response = requests.post(
                f"{settings.OLLAMA_URL}/api/embeddings",
                json={
                    "model": OLLAMA_EMBED_MODEL,
                    "prompt": text
                },
                timeout=30.0
            )
            response.raise_for_status()
            data = response.json()
            embeddings.append(data.get("embedding", []))
        except Exception as e:
            logger.error(f"Error getting Ollama embedding: {e}")
            # Fallback zero vector if embedding fails to avoid crashing pipeline
            embeddings.append([0.0] * 384)
            
    return embeddings


def embed_query(text: str) -> list[float]:
    """Generate an embedding for a single query."""
    embeddings = embed_texts([text])
    return embeddings[0] if embeddings else [0.0] * 384


def get_embedding_dim() -> int:
    """Return the dimensionality of the embeddings."""
    return 384
