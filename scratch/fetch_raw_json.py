import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
import json

import sys
sys.path.append("/Users/ayushisharma/FirmIQ/backend")

from core.database import SessionLocal
from api.routes.extraction import hybrid_search, call_ollama, JUDGMENT_SYSTEM_PROMPT

async def main():
    field = "liquidated damages for delay"
    doc_id = 1
    
    search_results = await hybrid_search(query=field, top_k=5, filters={"document_id": doc_id})
    combined_source_text = "\n\n...\n\n".join(c.get("text", "") for c in search_results)
    
    raw_extracted_text = "3 months' retainer fees"
    
    judgment_prompt = f"Field: {field}\nExtracted Value: {raw_extracted_text}\n\nSource Text:\n{combined_source_text}\n\nValidate this extraction."
    
    judgment_response = await call_ollama(
        prompt=judgment_prompt,
        system=JUDGMENT_SYSTEM_PROMPT,
        stream=False,
        num_predict=500
    )
    
    print("RAW LLM RESPONSE:")
    print(judgment_response)

asyncio.run(main())
