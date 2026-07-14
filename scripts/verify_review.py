import requests
import time

API_BASE = "http://localhost:8000/api"

print("--- 1. Testing extract-table for log IDs ---")
res = requests.post(f"{API_BASE}/extract-table", json={
    "document_ids": [4],
    "fields": ["indemnification cap"]
})
if res.status_code != 200:
    print("Extract Failed:", res.text)
    exit(1)

data = res.json()
cell = data["rows"][0]["cells"]["indemnification cap"]
log_id = cell.get("extraction_log_id")
print("Response cell:")
print(cell)
print("Extracted log ID:", log_id)

if not log_id:
    print("No log ID found, cannot test PATCH!")
    exit(1)

print("\n--- 2. Testing PATCH 'correct' ---")
res2 = requests.patch(f"{API_BASE}/extraction-logs/{log_id}/review", json={
    "human_label": "correct",
    "reviewed_by": "test_user_1"
})
print(res2.status_code, res2.json())

print("\n--- 3. Testing PATCH 'incorrect' with corrected_value ---")
res3 = requests.patch(f"{API_BASE}/extraction-logs/{log_id}/review", json={
    "human_label": "incorrect",
    "corrected_value": "Actually, it's 30%",
    "reviewed_by": "test_user_2"
})
print(res3.status_code, res3.json())

print("\n--- 4. Testing PATCH 422 case (incorrect without value) ---")
res4 = requests.patch(f"{API_BASE}/extraction-logs/{log_id}/review", json={
    "human_label": "incorrect"
})
print(res4.status_code, res4.text)
