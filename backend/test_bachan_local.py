import asyncio
import time
from agents.query_agent import run_query_pipeline

async def main():
    q = "What did the court hold on the primary issue in Bachan Singh vs State Of Punjab?"
    print(f"Sending query: {q}")
    start = time.time()
    
    answer = ""
    async for event in run_query_pipeline(q):
        if event["event"] == "token":
            answer += event["data"].get("text", "")
        elif event["event"] == "citations":
            sources = event["data"].get("sources", [])
            print(f"Retrieved {len(sources)} chunks.")
            for i, s in enumerate(sources):
                text = s.get("chunk_text", "")
                print(f"Chunk {i+1} (Doc {s.get('document_id')} Page {s.get('page')}): {len(text)} chars")
        elif event["event"] == "metadata":
            print("Metadata:", event["data"])
    
    latency = time.time() - start
    print(f"Total Latency: {latency:.2f}s")
    print(f"Answer Length: {len(answer)} chars")
    print(f"Answer snippet: {answer[:100]}...")

if __name__ == "__main__":
    asyncio.run(main())
