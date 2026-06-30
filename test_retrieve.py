import asyncio
import logging
import sys
import os

# Add /app to sys.path so we can import from backend modules inside Docker
sys.path.append("/app")

from retrieval.hybrid_search import hybrid_search

logging.basicConfig(level=logging.INFO)

async def test():
    print("Testing retrieval for 'syyed naved case'...")
    results = await hybrid_search("syyed naved case", top_k=10)
    for i, r in enumerate(results):
        print(f"[{i+1}] File: {r.get('filename')} | RRF Score: {r.get('rrf_score', 0)} | Text: {r.get('text', '')[:60].replace(chr(10), ' ')}")

asyncio.run(test())
