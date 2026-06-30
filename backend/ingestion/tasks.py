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


@celery_app.task(bind=True, name="ingestion.tasks.ingest_document")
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
        chunks = chunk_document(parsed, max_tokens=150, overlap_tokens=settings.CHUNK_OVERLAP)
        logger.info(f"  ✓ Created {len(chunks)} chunks")

        # Step 2.5: Extract Knowledge Graph (first 5 pages max)
        logger.info(f"  Step 2.5/4: Extracting Knowledge Graph...")
        import asyncio
        from ingestion.graph_extractor import extract_and_store_graph
        graph_text = "\\n\\n".join([p.text for p in parsed.pages[:5] if p.text.strip()])
        if graph_text:
            asyncio.run(extract_and_store_graph(document_id, graph_text, session))

        if not chunks:
            doc.status = "failed"
            doc.error_message = "No text content could be extracted from the PDF"
            session.commit()
            return

        # Step 3: Embed chunks
        logger.info(f"  Step 3/4: Embedding {len(chunks)} chunks...")
        chunk_texts = [c.text for c in chunks]
        embeddings = embed_texts(chunk_texts)
        logger.info(f"  ✓ Generated {len(embeddings)} embeddings")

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
        doc.status = "ready"
        doc.page_count = parsed.page_count
        doc.chunk_count = len(chunks)
        doc.doc_type = parsed.doc_type
        doc.title = parsed.title
        doc.extracted_text_preview = parsed.full_text[:500]
        doc.processed_time = datetime.now(timezone.utc)
        session.commit()

        logger.info(f"✅ Ingestion complete for: {filename} ({len(chunks)} chunks)")

    except Exception as e:
        logger.exception(f"❌ Ingestion failed for {filename}: {e}")
        try:
            doc = session.query(Document).filter(Document.id == document_id).first()
            if doc:
                doc.status = "failed"
                doc.error_message = str(e)[:500]
                session.commit()
        except Exception:
            pass
    finally:
        session.close()
