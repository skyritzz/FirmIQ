"""Document management API routes — upload, list, delete, status."""

import os
import uuid
import logging
from typing import Optional

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Query
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession

from core.config import settings
from core.database import get_db
from models.document import Document
from api.schemas import DocumentResponse, DocumentStatusResponse, UploadResponse
from ingestion.tasks import ingest_document
from retrieval.vector_store import delete_document_vectors
from retrieval.bm25_store import remove_document_from_bm25

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload a PDF document and queue it for ingestion."""
    # Validate file type
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    # Check for duplicate filename
    existing = await db.execute(select(Document).where(Document.original_filename == file.filename))
    if existing.first():
        raise HTTPException(status_code=400, detail="A document with this name already exists")

    # Validate file size
    content = await file.read()
    file_size = len(content)
    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

    if file_size > max_size:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum of {settings.MAX_UPLOAD_SIZE_MB}MB",
        )

    # Generate unique filename
    ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

    # Ensure upload directory exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    # Save file
    with open(file_path, "wb") as f:
        f.write(content)

    # Create database record
    doc = Document(
        filename=unique_filename,
        original_filename=file.filename,
        file_path=file_path,
        file_size=file_size,
        status="pending",
    )
    db.add(doc)
    await db.flush()
    await db.refresh(doc)

    doc_id = doc.id

    # Queue Celery task
    try:
        ingest_document.delay(doc_id, file_path, file.filename)
        logger.info(f"Queued ingestion task for document {doc_id}: {file.filename}")
    except Exception as e:
        logger.error(f"Failed to queue ingestion task: {e}")
        doc.status = "failed"
        doc.error_message = f"Failed to queue processing: {str(e)}"

    return UploadResponse(
        document_id=doc_id,
        filename=file.filename,
        status=doc.status,
        message="Document uploaded and queued for processing",
    )


@router.post("/{document_id}/retry", response_model=DocumentStatusResponse)
async def retry_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Retry ingestion for a failed document."""
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
        
    if doc.status not in ["failed", "pending"]:
        raise HTTPException(status_code=400, detail="Only failed or stuck pending documents can be retried")

    # Reset status
    doc.status = "pending"
    doc.error_message = None
    
    # Optional: Delete existing vectors and BM25 index if partially completed
    # (Since it failed, it might be safer to clean up first, but for now we'll just let ingestion overwrite or append)
    # The ingestion task typically clears existing chunks for the doc.id

    await db.flush()
    await db.refresh(doc)

    # Queue Celery task
    try:
        ingest_document.delay(doc.id, doc.file_path, doc.original_filename)
        logger.info(f"Re-queued ingestion task for document {doc.id}: {doc.original_filename}")
    except Exception as e:
        logger.error(f"Failed to queue ingestion task: {e}")
        doc.status = "failed"
        doc.error_message = f"Failed to queue processing: {str(e)}"

    return DocumentStatusResponse(
        id=doc.id,
        status=doc.status,
        chunk_count=doc.chunk_count,
        error_message=doc.error_message,
    )



@router.get("/", response_model=list[DocumentResponse])
async def list_documents(
    status: Optional[str] = Query(None, description="Filter by status"),
    doc_type: Optional[str] = Query(None, description="Filter by document type"),
    db: AsyncSession = Depends(get_db),
):
    """List all documents, optionally filtered by status or type."""
    query = select(Document).order_by(Document.upload_time.desc())

    if status:
        query = query.where(Document.status == status)
    if doc_type:
        query = query.where(Document.doc_type == doc_type)

    result = await db.execute(query)
    documents = result.scalars().all()

    return [DocumentResponse.model_validate(doc) for doc in documents]


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a single document by ID."""
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    return DocumentResponse.model_validate(doc)


@router.get("/{document_id}/status", response_model=DocumentStatusResponse)
async def get_document_status(
    document_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get the ingestion status of a document."""
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    return DocumentStatusResponse(
        id=doc.id,
        status=doc.status,
        chunk_count=doc.chunk_count,
        error_message=doc.error_message,
    )


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a document and its associated vectors."""
    result = await db.execute(select(Document).where(Document.id == document_id))
    doc = result.scalar_one_or_none()

    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")

    # Delete file from disk
    if doc.file_path and os.path.exists(doc.file_path):
        try:
            os.remove(doc.file_path)
        except Exception as e:
            logger.warning(f"Failed to delete file {doc.file_path}: {e}")

    # Delete vectors from Qdrant
    try:
        delete_document_vectors(document_id)
    except Exception as e:
        logger.warning(f"Failed to delete vectors for document {document_id}: {e}")

    # Remove from BM25 index
    try:
        remove_document_from_bm25(document_id)
    except Exception as e:
        logger.warning(f"Failed to remove from BM25 index: {e}")

    # Delete from database
    await db.execute(delete(Document).where(Document.id == document_id))

    return {"message": f"Document {document_id} deleted successfully"}


@router.delete("/")
async def delete_all_documents(
    db: AsyncSession = Depends(get_db),
):
    """Delete all documents (bulk operation)."""
    result = await db.execute(select(Document))
    documents = result.scalars().all()

    for doc in documents:
        if doc.file_path and os.path.exists(doc.file_path):
            try:
                os.remove(doc.file_path)
            except Exception:
                pass
        try:
            delete_document_vectors(doc.id)
        except Exception:
            pass

    await db.execute(delete(Document))

    return {"message": f"Deleted {len(documents)} documents"}
