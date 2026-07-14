"""Qdrant vector store client wrapper — upsert and search operations."""

import logging
from typing import Optional

from qdrant_client import QdrantClient
from qdrant_client.http import models as qmodels

from core.config import settings

logger = logging.getLogger(__name__)

# Global client instance
_client: Optional[QdrantClient] = None


def get_client() -> QdrantClient:
    """Get or create a Qdrant client instance."""
    global _client
    if _client is None:
        _client = QdrantClient(url=settings.QDRANT_URL, timeout=30, prefer_grpc=False)
    return _client


def ensure_collection(dim: int = None):
    """Ensure the Qdrant collection exists with the correct configuration."""
    if dim is None:
        dim = settings.EMBEDDING_DIM

    client = get_client()
    collections = client.get_collections().collections
    collection_names = [c.name for c in collections]

    if settings.QDRANT_COLLECTION not in collection_names:
        client.create_collection(
            collection_name=settings.QDRANT_COLLECTION,
            vectors_config=qmodels.VectorParams(
                size=dim,
                distance=qmodels.Distance.COSINE,
            ),
        )
        logger.info(f"✅ Created Qdrant collection: {settings.QDRANT_COLLECTION} (dim={dim})")
    else:
        logger.info(f"ℹ️ Qdrant collection already exists: {settings.QDRANT_COLLECTION}")


def upsert_chunks(
    document_id: int,
    embeddings: list[list[float]],
    payloads: list[dict],
):
    """Upsert document chunks with embeddings into Qdrant.

    Args:
        document_id: The document ID
        embeddings: List of embedding vectors
        payloads: List of payload dicts (one per chunk)
    """
    client = get_client()

    # Ensure collection exists
    dim = len(embeddings[0]) if embeddings else settings.EMBEDDING_DIM
    ensure_collection(dim=dim)

    # Generate unique point IDs based on document_id and chunk_index
    points = []
    for i, (embedding, payload) in enumerate(zip(embeddings, payloads)):
        point_id = document_id * 10000 + i  # Unique ID per chunk
        points.append(
            qmodels.PointStruct(
                id=point_id,
                vector=embedding,
                payload=payload,
            )
        )

    # Batch upsert
    batch_size = 100
    for i in range(0, len(points), batch_size):
        batch = points[i : i + batch_size]
        client.upsert(
            collection_name=settings.QDRANT_COLLECTION,
            points=batch,
        )

    logger.info(f"Upserted {len(points)} chunks for document {document_id}")


def search_vectors(
    query_embedding: list[float],
    top_k: int = 20,
    filters: Optional[dict] = None,
) -> list[dict]:
    """Search Qdrant for similar chunks."""
    client = get_client()

    query_filter = None
    if filters:
        conditions = []
        if "doc_type" in filters and filters["doc_type"]:
            conditions.append(
                qmodels.FieldCondition(
                    key="doc_type",
                    match=qmodels.MatchValue(value=filters["doc_type"]),
                )
            )
        if "document_id" in filters and filters["document_id"]:
            conditions.append(
                qmodels.FieldCondition(
                    key="document_id",
                    match=qmodels.MatchValue(value=filters["document_id"]),
                )
            )
        if conditions:
            query_filter = qmodels.Filter(must=conditions)

    try:
        results = client.search(
            collection_name=settings.QDRANT_COLLECTION,
            query_vector=query_embedding,
            limit=top_k,
            query_filter=query_filter,
            with_payload=True,
        )

        return [
            {
                "id": hit.id,
                "score": hit.score,
                **hit.payload,
            }
            for hit in results
        ]
    except Exception as e:
        logger.error(f"Qdrant search failed: {e}")
        return []


def delete_document_vectors(document_id: int):
    """Delete all vectors for a given document ID."""
    client = get_client()
    try:
        client.delete(
            collection_name=settings.QDRANT_COLLECTION,
            points_selector=qmodels.FilterSelector(
                filter=qmodels.Filter(
                    must=[
                        qmodels.FieldCondition(
                            key="document_id",
                            match=qmodels.MatchValue(value=document_id),
                        )
                    ]
                )
            ),
        )
        logger.info(f"Deleted vectors for document {document_id}")
    except Exception as e:
        logger.error(f"Failed to delete vectors for document {document_id}: {e}")


def get_collection_info() -> dict:
    """Get collection statistics."""
    client = get_client()
    try:
        info = client.get_collection(settings.QDRANT_COLLECTION)
        return {
            "points_count": info.points_count,
            "vectors_count": info.vectors_count,
            "status": info.status.value if info.status else "unknown",
        }
    except Exception:
        return {"points_count": 0, "vectors_count": 0, "status": "not_found"}
