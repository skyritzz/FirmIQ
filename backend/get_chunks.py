import asyncio
import os
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:////app/data/firmiq.db"

from core.config import settings
from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import rerank_results

async def main():
    q1 = "What did the court hold on the primary issue in Jeet Hang Subba vs State Of Sikkim?"
    res1 = await hybrid_search(query=q1, top_k=5, filters={})
    reranked1 = rerank_results(q1, res1, top_k=1)
    
    q2 = "What did the court hold on the primary issue in Dr Thongram Kamala Devi vs The Dhanamanjuri University?"
    res2 = await hybrid_search(query=q2, top_k=5, filters={})
    reranked2 = rerank_results(q2, res2, top_k=1)
    
    print("--- Jeet Hang Subba (Doc 37) TOP CHUNK ---")
    print(reranked1[0].get("text") if reranked1 else "None")
    
    print("\n--- Dr Thongram Kamala Devi (Doc 38) TOP CHUNK ---")
    print(reranked2[0].get("text") if reranked2 else "None")

if __name__ == "__main__":
    asyncio.run(main())
