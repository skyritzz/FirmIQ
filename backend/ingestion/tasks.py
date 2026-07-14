"""Celery tasks for async document ingestion pipeline."""

import logging
import os
from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from core.celery_app import celery_app
from core.config import settings
from ingestion.parser import parse_pdf
from ingestion.chunker import chunk_document
from ingestion.embedder import embed_texts
from retrieval.vector_store import upsert_chunks
from retrieval.bm25_store import add_document_to_bm25
from models.document import Document

logger = logging.getLogger(__name__)

# Sync engine for Celery tasks (Celery doesn't support async)
sync_engine = create_engine(
    settings.DATABASE_URL.replace("sqlite+aiosqlite", "sqlite"),
    echo=False,
)
SyncSession = sessionmaker(bind=sync_engine)


@celery_app.task(
    bind=True, 
    name="ingestion.tasks.ingest_document",
    acks_late=True,
    reject_on_worker_lost=True
)
def ingest_document(self, document_id: int, file_path: str, filename: str):
    """Full ingestion pipeline: parse → chunk → embed → store.

    Args:
        document_id: Database ID of the document
        file_path: Path to the uploaded PDF file
        filename: Original filename
    """
    session = SyncSession()

    try:
        # Update status to processing
        doc = session.query(Document).filter(Document.id == document_id).first()
        if not doc:
            logger.error(f"Document {document_id} not found in database")
            return

        doc.status = "processing"
        session.commit()
        logger.info(f"📄 Starting ingestion for: {filename}")

        # Step 1: Parse PDF
        logger.info(f"  Step 1/4: Parsing PDF...")
        parsed = parse_pdf(file_path, filename)
        logger.info(f"  ✓ Parsed {parsed.page_count} pages, type: {parsed.doc_type}")

        # Step 2: Chunk document
        logger.info(f"  Step 2/4: Chunking...")
        chunks = chunk_document(parsed, max_tokens=settings.CHUNK_SIZE, overlap_tokens=settings.CHUNK_OVERLAP)
        logger.info(f"  ✓ Created {len(chunks)} chunks")

        # Step 2.5: Extract Knowledge Graph (Async)
        logger.info(f"  Step 2.5/4: Queuing Knowledge Graph Extraction...")
        graph_text = "\n\n".join([p.text for p in parsed.pages[:5] if p.text.strip()])
        if graph_text:
            extract_graph_async.delay(document_id, graph_text)

        if not chunks:
            doc.status = "failed"
            doc.error_message = "No text content could be extracted from the PDF"
            session.commit()
            return

        # Step 3: Embed chunks
        logger.info(f"  Step 3/4: Embedding {len(chunks)} chunks in batches...")
        chunk_texts = [c.text for c in chunks]
        
        embeddings = []
        batch_size = 32
        try:
            for i in range(0, len(chunk_texts), batch_size):
                batch = chunk_texts[i:i + batch_size]
                batch_embeddings = embed_texts(batch)
                embeddings.extend(batch_embeddings)
                logger.info(f"    Embedded batch {i//batch_size + 1}/{(len(chunk_texts) + batch_size - 1)//batch_size}")
            logger.info(f"  ✓ Generated {len(embeddings)} embeddings")
        except Exception as embed_e:
            logger.error(f"  Failed to embed chunks: {embed_e}")
            doc.status = "failed"
            doc.error_message = f"Embedding failed: {str(embed_e)[:200]}"
            session.commit()
            return

        # Step 4: Store in Qdrant
        logger.info(f"  Step 4/4: Storing in vector database...")
        payloads = []
        for chunk in chunks:
            payloads.append({
                "document_id": document_id,
                "filename": filename,
                "page_number": chunk.page_number,
                "section": chunk.section,
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
                "char_count": chunk.char_count,
                "parent_text": chunk.parent_text,
                "doc_type": parsed.doc_type,
            })

        upsert_chunks(
            document_id=document_id,
            embeddings=embeddings,
            payloads=payloads,
        )
        logger.info(f"  ✓ Stored {len(chunks)} chunks in Qdrant")

        # Add to BM25 index
        add_document_to_bm25(document_id, chunk_texts, payloads)

        # Update document record
        doc.status = "ready" if not doc.error_message else "partial"
        doc.page_count = parsed.page_count
        doc.chunk_count = len(chunks)
        doc.doc_type = parsed.doc_type
        doc.title = parsed.title
        doc.extracted_text_preview = parsed.full_text[:500]
        doc.embedding_model_version = settings.EMBEDDING_MODEL
        doc.processed_time = datetime.now(timezone.utc)
        session.commit()

        status_msg = "✅ Ingestion complete" if doc.status == "ready" else "⚠️ Ingestion partially completed"
        logger.info(f"{status_msg} for: {filename} ({len(chunks)} chunks)")

    except Exception as e:
        logger.exception(f"❌ Ingestion failed for {filename}: {e}")
        try:
            doc = session.query(Document).filter(Document.id == document_id).first()
            if doc:
                # If some chunks were generated, mark as partial, otherwise failed
                if doc.chunk_count > 0:
                    doc.status = "partial"
                    doc.error_message = (doc.error_message or "") + f" | Error: {str(e)[:500]}"
                else:
                    doc.status = "failed"
                    doc.error_message = str(e)[:500]
                session.commit()
        except Exception:
            pass
    finally:
        session.close()


from celery.exceptions import SoftTimeLimitExceeded

@celery_app.task(
    bind=True, 
    name="ingestion.tasks.extract_graph_async",
    soft_time_limit=300, 
    time_limit=330,
    acks_late=True,
    reject_on_worker_lost=True
)
def extract_graph_async(self, document_id: int, graph_text: str):
    """Background task to extract knowledge graph without blocking ingestion."""
    from ingestion.graph_extractor import extract_and_store_graph
    
    session = SyncSession()
    try:
        logger.info(f"🕸️ Starting background graph extraction for document {document_id}")
        extract_and_store_graph(document_id, graph_text, session)
        logger.info(f"🕸️ ✅ Finished background graph extraction for document {document_id}")
    except SoftTimeLimitExceeded:
        logger.error(f"🕸️ ❌ Background graph extraction timed out (300s limit) for document {document_id}")
    except Exception as e:
        logger.error(f"🕸️ ❌ Background graph extraction failed: {e}")
    finally:
        session.close()
