import asyncio
import os
import sys

# Set up environment for direct script execution
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:////app/data/firmiq.db"

from core.config import settings
from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import rerank_results

DOCS = [
    (37, "Jeet Hang Subba vs State Of Sikkim"),
    (38, "Dr Thongram Kamala Devi vs The Dhanamanjuri University"),
    (41, "Mayura Maru vs State Of Maharashtra"),
    (42, "Ved Parkash Kharbanda vs Vimal Bindal"),
    (43, "Bachan Singh vs State Of Punjab")
]

QUERIES = [
    "What did the court hold on the primary issue in {case}?",
    "What relief or remedy did the court grant in {case}?",
    "What is the case citation and date of judgment for {case}?"
]
OOS_QUERY = "What is the recommended dosage for paracetamol?"

async def main():
    print("Testing Retrieval Pipeline Directly (Bypassing LLM)...")
    for doc_id, case_name in DOCS:
        print(f"\n--- Testing {case_name} (Doc {doc_id}) ---")
        
        # Test standard queries
        for q_template in QUERIES:
            query_text = q_template.format(case=case_name)
            print(f"\nQuery: {query_text}")
            
            results = await hybrid_search(query=query_text, top_k=20, filters={})
            reranked = rerank_results(query_text, results, top_k=5)
            
            retrieved_doc_ids = set()
            for i, chunk in enumerate(reranked):
                retrieved_doc_ids.add(str(chunk.get("document_id")))
                
            leak_flag = ""
            if retrieved_doc_ids and str(doc_id) not in retrieved_doc_ids:
                leak_flag = f" [LEAK: Got docs {retrieved_doc_ids} instead of {doc_id}]"
            elif len(retrieved_doc_ids) > 1:
                leak_flag = f" [PARTIAL LEAK: Got docs {retrieved_doc_ids}]"
                
            print(f"Retrieved {len(reranked)} chunks.{leak_flag}")
            for i, chunk in enumerate(reranked):
                score = chunk.get("rerank_score", chunk.get("score", 0))
                print(f"  {i+1}. Doc {chunk.get('document_id')}, Page {chunk.get('page_number', '?')} (Score: {score:.3f}): {chunk.get('text', '')[:100].replace(chr(10), ' ')}...")
                
        # Test OOS query for first 3
        if doc_id in [37, 38, 41]:
            print(f"\nQuery: {OOS_QUERY}")
            results = await hybrid_search(query=OOS_QUERY, top_k=20, filters={})
            reranked = rerank_results(OOS_QUERY, results, top_k=5)
            print(f"Retrieved {len(reranked)} chunks.")
            for i, chunk in enumerate(reranked):
                score = chunk.get("rerank_score", chunk.get("score", 0))
                print(f"  {i+1}. Doc {chunk.get('document_id')}, Page {chunk.get('page_number', '?')} (Score: {score:.3f}): {chunk.get('text', '')[:100].replace(chr(10), ' ')}...")

if __name__ == "__main__":
    asyncio.run(main())
