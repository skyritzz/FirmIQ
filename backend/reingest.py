import asyncio
import os
from sqlalchemy import select
from core.database import async_session_factory
from models.document import Document
from ingestion.tasks import ingest_document
from retrieval.bm25_store import remove_document_from_bm25, load_from_qdrant
from core.config import settings

async def main():
    load_from_qdrant()
    
    async with async_session_factory() as session:
        result = await session.execute(select(Document))
        docs = result.scalars().all()
        
        for doc in docs:
            print(f"Re-ingesting {doc.original_filename} (ID: {doc.id})")
            file_path = os.path.join(settings.UPLOAD_DIR, doc.filename)
            
            # Remove old BM25 entries
            remove_document_from_bm25(doc.id)
            
            # Re-process (this will overwrite Qdrant chunks and append new BM25 chunks)
            await asyncio.to_thread(ingest_document, doc.id, file_path, doc.original_filename)

if __name__ == "__main__":
    asyncio.run(main())
