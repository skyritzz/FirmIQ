import requests
import time
import json
import sseclient

API_URL = "http://localhost:8000/api/query"
q = "What did the court hold on the primary issue in Bachan Singh vs State Of Punjab?"
doc_id = 43

print(f"Sending query: {q}", flush=True)
start = time.time()
ttft = None

try:
    resp = requests.post(API_URL, json={"query": q}, stream=True, timeout=300)
    resp.raise_for_status()
    client = sseclient.SSEClient(resp)
    answer = ""
    for event in client.events():
        try:
            data = json.loads(event.data)
            if event.event == "token":
                if ttft is None:
                    ttft = time.time() - start
                    print(f"TTFT: {ttft:.2f}s", flush=True)
                answer += data.get("text", "")
            elif event.event == "citations":
                sources = data.get("sources", [])
                print(f"Retrieved {len(sources)} chunks.")
                for i, s in enumerate(sources):
                    text = s.get("chunk_text", "")
                    print(f"Chunk {i+1} (Doc {s.get('document_id')} Page {s.get('page')}): {len(text)} chars")
            elif event.event == "metadata":
                print("Metadata:", data)
            elif event.event == "done":
                break
        except json.JSONDecodeError:
            pass
    latency = time.time() - start
    print(f"Total Latency: {latency:.2f}s", flush=True)
    print(f"Answer Length: {len(answer)} chars", flush=True)
    print(f"Answer snippet: {answer[:100]}...", flush=True)
except Exception as e:
    print("Error:", e)
