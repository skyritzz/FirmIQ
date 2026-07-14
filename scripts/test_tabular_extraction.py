import asyncio
import sys
import os
from pathlib import Path

# Add backend to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root / "backend"))

from core.database import async_session_factory
from sqlalchemy.future import select
from models.document import Document
from api.schemas import TabularExtractionRequest
from api.routes.extraction import extract_tabular_data
from retrieval.bm25_store import load_from_qdrant

async def main():
    print("Initializing test for Tabular Extraction...")
    
    # Load BM25 index from Qdrant
    print("Loading BM25 index...")
    load_from_qdrant()
    
    # 1. Get 2 test documents from the database
    async with async_session_factory() as db:
        result = await db.execute(select(Document).limit(2))
        documents = result.scalars().all()
        
    if len(documents) < 2:
        print("Not enough documents in database. Please ensure the system has at least 2 indexed documents.")
        return
        
    doc_ids = [doc.id for doc in documents]
    print(f"Testing with documents: {[(doc.id, doc.filename) for doc in documents]}")
    
    fields = [
        "termination notice period",
        "governing law",
        "indemnification cap"
    ]
    
    req = TabularExtractionRequest(
        document_ids=doc_ids,
        fields=fields
    )
    
    print("\nRunning Tabular Extraction (this will call Ollama concurrently with semaphore=3)...")
    
    async with async_session_factory() as db:
        response = await extract_tabular_data(req, db)
        
    print("\n" + "="*80)
    print("EXTRACTION RESULTS")
    print("="*80)
    
    # Print as a formatted table
    col_width = 30
    header = f"{'Document':<40} | " + " | ".join([f"{f:<{col_width}}" for f in fields])
    print(header)
    print("-" * len(header))
    
    for row in response.rows:
        doc_name = row.document_title if row.document_title else f"Doc {row.document_id}"
        if len(doc_name) > 38:
            doc_name = doc_name[:35] + "..."
            
        row_str = f"{doc_name:<40} | "
        
        cells_str = []
        for f in fields:
            cell = row.cells.get(f)
            if cell:
                val = cell.extracted_value
                if cell.confidence == "Insufficient Evidence":
                    val = "[Not Found]"
                if len(val) > col_width - 2:
                    val = val[:col_width-5] + "..."
                cells_str.append(f"{val:<{col_width}}")
            else:
                cells_str.append(f"{'ERROR':<{col_width}}")
                
        print(row_str + " | ".join(cells_str))

    print("\nFull JSON Response:")
    print(response.model_dump_json(indent=2))

if __name__ == "__main__":
    asyncio.run(main())
