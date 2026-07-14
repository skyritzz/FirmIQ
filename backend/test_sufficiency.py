import asyncio
from agents.query_agent import QueryState, retrieve, assess_sufficiency, get_calibration_params
from retrieval.bm25_store import load_from_qdrant

async def main():
    print("Loading BM25 index...")
    load_from_qdrant()
    
    calib = get_calibration_params()
    print(f"Loaded calibration params: {calib}")
    
    # Adversarial query: corpus is legal docs, this is a recipe request
    query = "Give me a recipe for pancakes"
    print(f"\n--- Testing Query: '{query}' ---")
    
    state = QueryState(query=query)
    
    # Mock retrieval to avoid needing LLM query analysis
    print("Retrieving chunks...")
    state = await retrieve(state)
    print(f"Retrieved {len(state.retrieved_chunks)} chunks.")
    
    for i, c in enumerate(state.retrieved_chunks):
        print(f"  [{i+1}] Raw Score: {c.get('rerank_score', c.get('rrf_score', 0)):.2f} - {c.get('text', '')[:60]}...")
        
    print("Assessing sufficiency...")
    state = await assess_sufficiency(state)
    
    print(f"\nResulting is_sufficient: {state.is_sufficient}")
    if not state.is_sufficient:
        print("✅ SUCCESS: Adversarial query correctly flagged as insufficient.")
    else:
        print("❌ FAILED: Adversarial query passed sufficiency check!")

if __name__ == "__main__":
    asyncio.run(main())
