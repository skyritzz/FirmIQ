import asyncio
from core.config import settings
from retrieval.hybrid_search import hybrid_search
from retrieval.bm25_store import load_from_qdrant
from ingestion.embedder import get_embedder

async def main():
    print("Loading BM25 index...")
    load_from_qdrant()
    print("Preloading embedding model...")
    get_embedder()
    
    query = "What are the key deadlines in the Delhi HC judgment?"
    filters = {"doc_type": "judgment"}
    print(f"Running hybrid search for: {query} with filters: {filters}")
    
    results = await hybrid_search(query, top_k=10, filters=filters)
    print(f"Hybrid search returned {len(results)} results")
    if len(results) == 0:
        print("Debugging why it returned 0 results...")
        from retrieval.search import embed_query
        from retrieval.vector_store import search_vectors
        from retrieval.bm25_store import search_bm25
        
        q_emb = embed_query(query)
        print(f"Query embedding length: {len(q_emb) if q_emb else 0}")
        
        v_res = search_vectors(q_emb, top_k=20, filters=filters)
        print(f"Vector search returned {len(v_res)} results")
        
        b_res = search_bm25(query, top_k=20, filters=filters)
        print(f"BM25 search returned {len(b_res)} results")

if __name__ == "__main__":
    asyncio.run(main())
