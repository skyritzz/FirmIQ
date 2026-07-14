import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
import json

import sys
sys.path.append("/Users/ayushisharma/FirmIQ/backend")

from core.database import SessionLocal
from api.routes.extraction import hybrid_search, call_ollama, EXTRACTION_SYSTEM_PROMPT

async def main():
    field = "indemnification cap"
    doc_id = 4
    
    search_results = await hybrid_search(query=field, top_k=5, filters={"document_id": doc_id})
    combined_source_text = "\n\n...\n\n".join(c.get("text", "") for c in search_results)
    
    extraction_prompt = f"Field to extract: {field}\n\nSource Text:\n{combined_source_text}"
    
    extraction_response = await call_ollama(
        prompt=extraction_prompt,
        system=EXTRACTION_SYSTEM_PROMPT,
        stream=False,
        num_predict=500
    )
    
    print("=== SOURCE CHUNK ===")
    print(combined_source_text)
    print("=== RAW EXTRACTED VALUE ===")
    print(extraction_response.strip())

asyncio.run(main())
