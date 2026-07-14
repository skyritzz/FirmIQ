import asyncio
from agents.query_agent import QueryState, analyze_query, retrieve, assess_sufficiency, synthesize_stream
import json

async def main():
    q = "What did the court hold on the primary issue in Bachan Singh vs State Of Punjab?"
    state = QueryState(query=q, filters={})
    
    # 1. Analyze
    state = await analyze_query(state)
    print("Filters after analysis:", state.filters)
    
    # 2. Retrieve
    state = await retrieve(state)
    print(f"Retrieved {len(state.retrieved_chunks)} chunks.")
    
    # 3. Print the chunks
    print("================== CHUNKS ==================")
    for i, c in enumerate(state.retrieved_chunks):
        print(f"\n--- CHUNK {i+1} (Doc {c.get('document_id')}) ---")
        print(c.get("text", ""))
        
    # 4. Assess sufficiency
    state = await assess_sufficiency(state)
    
    # 5. Synthesize
    print("================== ANSWER ==================")
    full_answer = ""
    async for token in synthesize_stream(state):
        full_answer += token
        print(token, end="", flush=True)
    
    print("\n\n============================================")

if __name__ == "__main__":
    asyncio.run(main())
