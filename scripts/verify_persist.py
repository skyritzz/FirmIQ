import requests

API_BASE = "http://localhost:8000/api"

print("--- 1. First Extraction ---", flush=True)
res1 = requests.post(f"{API_BASE}/extract-table", json={
    "document_ids": [4],
    "fields": ["indemnification cap"]
})
if res1.status_code != 200:
    print("Extract Failed:", res1.text)
    exit(1)

cell1 = res1.json()["rows"][0]["cells"]["indemnification cap"]
log_id = cell1["extraction_log_id"]
print("Initial cell output (should not have human_label if new, or might have if we already reviewed it in previous tests. Wait, we did review doc 4 indemnification cap in previous tests!):")
print(cell1)

print("\n--- 2. PATCH log to 'incorrect' with new value ---", flush=True)
requests.patch(f"{API_BASE}/extraction-logs/{log_id}/review", json={
    "human_label": "incorrect",
    "corrected_value": "Persisted 25% Cap",
    "reviewed_by": "tester_X"
})

print("\n--- 3. Second Extraction (Simulating refresh) ---", flush=True)
res2 = requests.post(f"{API_BASE}/extract-table", json={
    "document_ids": [4],
    "fields": ["indemnification cap"]
})
cell2 = res2.json()["rows"][0]["cells"]["indemnification cap"]

print("\n--- 4. API Response Cell Output ---")
import json
print(json.dumps(cell2, indent=2))
