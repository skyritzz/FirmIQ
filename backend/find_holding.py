import asyncio
import sys
from qdrant_client import QdrantClient
from retrieval.reranker import rerank_results

async def main():
    client = QdrantClient(url="http://qdrant:6333")
    
    for case_name, doc_id in [("Mayura Maru vs State Of Maharashtra", 41), ("Ved Parkash Kharbanda vs Vimal Bindal", 42), ("Dr Thongram Kamala Devi vs The Dhanamanjuri University", 38)]:
        q = f"What did the court hold on the primary issue in {case_name}?"
        
        offset = 0
        chunks = []
        while True:
            res = client.scroll(
                collection_name="firmiq_chunks",
                limit=1000,
                offset=offset,
                with_payload=True
            )
            records, next_page_offset = res
            for r in records:
                if r.payload.get("document_id") == doc_id:
                    chunks.append({"chunk_id": r.id, "text": r.payload.get("text", "")})
            if next_page_offset is None:
                break
            offset = next_page_offset
                
        print(f"\nTotal chunks for {case_name}: {len(chunks)}")
        
        reranked = rerank_results(q, chunks, top_k=len(chunks))
        
        # find the holding
        print(f"Holding chunks in {case_name}:")
        for i, c in enumerate(reranked):
            text = c["text"].lower()
            if ("we hold" in text or "accordingly" in text or "petition is" in text or "are of the view" in text or "disposed of" in text or "allow" in text or "dismiss" in text):
                # only print a few to avoid clutter
                if i > 50:
                    continue
                score = c.get('rerank_score', 0)
                if score == 0 and 'score' in c:
                     score = c['score']
                print(f"Rank {i+1} | Score: {score:.4f} | ID: {c.get('chunk_id')}")
                print(c["text"][:200].replace('\n', ' '))
                print("-" * 40)

if __name__ == "__main__":
    asyncio.run(main())
