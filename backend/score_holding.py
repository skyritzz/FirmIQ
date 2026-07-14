import asyncio
import sys
from qdrant_client import QdrantClient
from retrieval.reranker import rerank_results

async def main():
    client = QdrantClient(url="http://qdrant:6333")
    
    cases = [
        ("Ved Parkash Kharbanda vs Vimal Bindal", 42, ["we hold", "accordingly", "petition is", "disposed of", "allow", "dismiss", "finding"])
    ]
    
    for case_name, doc_id, keywords in cases:
        q = f"What did the court hold on the primary issue in {case_name}?"
        
        offset = 0
        chunks = []
        while True:
            res = client.scroll(collection_name="firmiq_chunks", limit=1000, offset=offset, with_payload=True)
            records, next_page_offset = res
            for r in records:
                if r.payload.get("document_id") == doc_id:
                    chunks.append({"chunk_id": r.id, "text": r.payload.get("text", "")})
            if next_page_offset is None:
                break
            offset = next_page_offset
                
        # Find 1 holding chunk
        holding_chunk = None
        for c in chunks:
            if "decree of the trial court is upheld" in c["text"].lower() or "appeal is dismissed" in c["text"].lower():
                holding_chunk = c
                break
        if not holding_chunk:
            for c in chunks:
                if "appeal is" in c["text"].lower() and ("dismissed" in c["text"].lower() or "allowed" in c["text"].lower()):
                    holding_chunk = c
                    break
        
        if holding_chunk:
            print(f"Found holding chunk ID: {holding_chunk['chunk_id']}")
            print(f"Text: {holding_chunk['text'][:200]}")
            # Score it
            reranked = rerank_results(q, [holding_chunk], top_k=1)
            score = reranked[0].get('rerank_score', reranked[0].get('score', 0))
            print(f"Reranker Score for true holding: {score:.4f}")
            
            # Score a top procedural one
            reranked_top = rerank_results(q, chunks, top_k=1)
            top_score = reranked_top[0].get('rerank_score', reranked_top[0].get('score', 0))
            print(f"Reranker Score for rank 1 chunk (ID {reranked_top[0]['chunk_id']}): {top_score:.4f}")

if __name__ == "__main__":
    asyncio.run(main())
