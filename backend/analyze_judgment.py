import asyncio
import sys
import time
from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import rerank_results

async def main():
    if len(sys.argv) < 2:
        print("Usage: python analyze_judgment.py <doc_id> <case_name>")
        return
        
    doc_id = int(sys.argv[1])
    case_name = " ".join(sys.argv[2:])
    
    q = f"What did the court hold on the primary issue in {case_name}?"
    print(f"Query: {q}")
    
    filters = {"document_id": doc_id, "doc_type": "judgment"}
    
    t0 = time.time()
    search_results = await hybrid_search(q, filters=filters, top_k=100)
    t1 = time.time()
    
    print(f"Vector+BM25 pool size: {len(search_results)}")
    print(f"Hybrid search latency: {t1 - t0:.4f}s")
    
    # Check if a holding chunk is in the candidate pool
    pool_holding = []
    for c in search_results:
        text = c.get("text", "").lower()
        if "we hold" in text or "petition is" in text or "appeal is" in text or "disposed of" in text or "accordingly" in text:
            pool_holding.append((c.get('chunk_id') or c.get('id'), text[:100].replace('\n', ' ')))
            
    if pool_holding:
        print(f"Potential holding chunks in candidate pool: {len(pool_holding)}")
        for i, (cid, txt) in enumerate(pool_holding[:3]):
            print(f"  - {cid}: {txt}")
    else:
        print("No potential holding chunks found in candidate pool.")

    t2 = time.time()
    reranked = rerank_results(q, search_results, top_k=15)
    t3 = time.time()
    
    print(f"Reranking latency: {t3 - t2:.4f}s")
    print(f"Total latency: {t3 - t0:.4f}s")
    
    print(f"\nTop 15 Reranked chunks for {case_name}:")
    for i, c in enumerate(reranked):
        text = c.get("chunk_text") or c.get("text", "")
        score = c.get("rerank_score", c.get("score", 0))
        print(f"Rank {i+1} (ID: {c.get('chunk_id') or c.get('id')}, Score: {score:.4f})")
        print(text[:150].replace('\n', ' ') + "...")

if __name__ == "__main__":
    asyncio.run(main())
