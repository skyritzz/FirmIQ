import asyncio
import sys
import time
from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import rerank_results

async def main():
    q = "What is the payment amount in Sharma Associates Service Agreement 2023?"
    print(f"Query: {q}")
    
    filters = {"doc_type": "contract"}
    
    search_results = await hybrid_search(q, filters=filters, top_k=20)
    
    reranked = rerank_results(q, search_results, top_k=5)
    
    print("\nTop 5 Reranked chunks for Contract Test:")
    for i, c in enumerate(reranked):
        text = c.get("chunk_text") or c.get("text", "")
        score = c.get("rerank_score", c.get("score", 0))
        print(f"Rank {i+1} (ID: {c.get('chunk_id') or c.get('id')}, Score: {score:.4f})")
        print(text[:150].replace('\n', ' ') + "...")

if __name__ == "__main__":
    asyncio.run(main())
