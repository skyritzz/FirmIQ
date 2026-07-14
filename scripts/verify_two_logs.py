import requests

API_BASE = "http://localhost:8000/api"

print("--- 1. Extracting 2 fields from the same request (Doc 5) ---", flush=True)
res = requests.post(f"{API_BASE}/extract-table", json={
    "document_ids": [5],
    "fields": ["probation period", "post-probation termination notice period"]
})
if res.status_code != 200:
    print("Extract Failed:", res.text)
    exit(1)

data = res.json()
cells = data["rows"][0]["cells"]
log_id_1 = cells["probation period"]["extraction_log_id"]
log_id_2 = cells["post-probation termination notice period"]["extraction_log_id"]

print(f"Log ID 1 (probation period): {log_id_1}", flush=True)
print(f"Log ID 2 (notice period): {log_id_2}", flush=True)

print("\n--- 2. PATCH log 1 'correct' ---", flush=True)
requests.patch(f"{API_BASE}/extraction-logs/{log_id_1}/review", json={
    "human_label": "correct",
    "reviewed_by": "auditor_A"
})

print("--- 3. PATCH log 2 'incorrect' ---", flush=True)
requests.patch(f"{API_BASE}/extraction-logs/{log_id_2}/review", json={
    "human_label": "incorrect",
    "corrected_value": "90 Days",
    "reviewed_by": "auditor_B"
})

