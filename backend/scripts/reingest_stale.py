import asyncio
import os
import sys

# Ensure backend directory is in the path when running from anywhere
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy import select, or_
from core.database import async_session_factory
from models.document import Document
from ingestion.tasks import ingest_document
from core.config import settings

async def main():
    current_model = settings.EMBEDDING_MODEL
    print(f"Current Configured Embedding Model: {current_model}")
    
    async with async_session_factory() as session:
        # Find documents where the embedding_model_version is NULL or doesn't match current config
        query = select(Document).where(
            or_(
                Document.embedding_model_version.is_(None),
                Document.embedding_model_version != current_model
            )
        )
        
        result = await session.execute(query)
        stale_docs = result.scalars().all()
        
        if not stale_docs:
            print("All documents are up-to-date. Nothing to re-ingest.")
            return
            
        print(f"Found {len(stale_docs)} stale document(s) requiring re-ingestion.")
        
        queued_count = 0
        for doc in stale_docs:
            file_path = os.path.join(settings.UPLOAD_DIR, doc.filename)
            if not os.path.exists(file_path):
                print(f"WARNING: File {file_path} not found for document {doc.id}, skipping.")
                continue
                
            print(f"Queueing re-ingestion for document {doc.id} ({doc.original_filename}) ...")
            ingest_document.delay(doc.id, file_path, doc.original_filename)
            queued_count += 1
            
        print(f"\nSuccessfully queued {queued_count} document(s) for background re-ingestion.")
        print("Documents will be processed by Celery workers.")

if __name__ == "__main__":
    asyncio.run(main())
