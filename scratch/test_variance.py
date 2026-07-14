import requests
import time

API_BASE = "http://localhost:8000/api"

req_data = {
    "document_ids": [1],
    "fields": ["post-probation termination notice period"]
}

print("Running variance test for Doc 1: post-probation termination notice period")
print("Target: 5 iterations")

for i in range(5):
    start_t = time.time()
    try:
        resp = requests.post(f"{API_BASE}/extract-table", json=req_data)
        data = resp.json()
        cell = data["rows"][0]["cells"]["post-probation termination notice period"]
        extracted = cell["extracted_value"]
        print(f"Iter {i+1}: Extracted = '{extracted}' (Time: {time.time()-start_t:.1f}s)")
    except Exception as e:
        print(f"Iter {i+1}: Failed - {e}")
