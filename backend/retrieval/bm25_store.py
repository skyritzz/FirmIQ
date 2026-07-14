"""BM25 keyword search index over document chunks."""

import logging
from typing import Optional

from rank_bm25 import BM25Okapi

logger = logging.getLogger(__name__)

# In-memory BM25 index
_bm25_index: Optional[BM25Okapi] = None
_corpus: list[str] = []
_payloads: list[dict] = []


def _tokenize(text: str) -> list[str]:
    """Simple whitespace + lowercased tokenization."""
    import re
    text = text.lower()
    tokens = re.findall(r'\b\w+\b', text)
    return tokens


def rebuild_index():
    """Rebuild the BM25 index from the current corpus."""
    global _bm25_index
    if not _corpus:
        _bm25_index = None
        return

    tokenized_corpus = [_tokenize(doc) for doc in _corpus]
    _bm25_index = BM25Okapi(tokenized_corpus)
    logger.info(f"BM25 index rebuilt with {len(_corpus)} documents")


def add_document_to_bm25(document_id: int, texts: list[str], payloads: list[dict]):
    """Add document chunks to the BM25 index.

    Args:
        document_id: The document ID
        texts: List of chunk texts
        payloads: List of payload dicts matching the texts
    """
    global _corpus, _payloads

    for text, payload in zip(texts, payloads):
        _corpus.append(text)
        _payloads.append(payload)

    rebuild_index()
    logger.info(f"Added {len(texts)} chunks to BM25 index for document {document_id}")


def remove_document_from_bm25(document_id: int):
    """Remove all chunks for a document from the BM25 index."""
    global _corpus, _payloads

    indices_to_remove = [
        i for i, p in enumerate(_payloads) if p.get("document_id") == document_id
    ]

    for i in sorted(indices_to_remove, reverse=True):
        _corpus.pop(i)
        _payloads.pop(i)

    rebuild_index()
    logger.info(f"Removed document {document_id} from BM25 index")


def search_bm25(query: str, top_k: int = 20, filters: Optional[dict] = None) -> list[dict]:
    """Search the BM25 index.

    Args:
        query: The search query
        top_k: Number of results to return
        filters: Optional filters dict (e.g., {"doc_type": "contract"})

    Returns:
        List of results with score and payload
    """
    if _bm25_index is None or not _corpus:
        return []

    tokenized_query = _tokenize(query)
    scores = _bm25_index.get_scores(tokenized_query)

    valid_indices = range(len(scores))
    if filters:
        if "doc_type" in filters and filters["doc_type"]:
            valid_indices = [
                i for i in valid_indices 
                if _payloads[i].get("doc_type") == filters["doc_type"]
            ]
        if "document_id" in filters and filters["document_id"]:
            valid_indices = [
                i for i in valid_indices 
                if _payloads[i].get("document_id") == filters["document_id"]
            ]

    # Get top-k indices
    top_indices = sorted(valid_indices, key=lambda i: scores[i], reverse=True)[:top_k]

    results = []
    for idx in top_indices:
        if scores[idx] > 0:
            results.append({
                "score": float(scores[idx]),
                **_payloads[idx],
            })

    return results


def load_from_qdrant():
    """Load all chunks from Qdrant to rebuild the in-memory BM25 index for the API process."""
    from retrieval.vector_store import get_client
    from core.config import settings
    global _corpus, _payloads
    
    try:
        client = get_client()
        # Scroll through all points in Qdrant
        records, next_page_offset = client.scroll(
            collection_name=settings.QDRANT_COLLECTION,
            limit=10000,
            with_payload=True,
            with_vectors=False
        )
        
        _corpus = []
        _payloads = []
        for record in records:
            if record.payload and "text" in record.payload:
                _corpus.append(record.payload["text"])
                _payloads.append(record.payload)
                
        rebuild_index()
        logger.info(f"Loaded {len(_corpus)} chunks from Qdrant into BM25 index")
    except Exception as e:
        logger.error(f"Failed to load BM25 from Qdrant: {e}")


def get_bm25_stats() -> dict:
    """Get statistics about the BM25 index."""
    return {
        "index_ready": _bm25_index is not None,
        "document_count": len(set(p.get("document_id") for p in _payloads if p.get("document_id"))),
        "chunk_count": len(_corpus),
    }
