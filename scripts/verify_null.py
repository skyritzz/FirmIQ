import requests

API_BASE = "http://localhost:8000/api"

print("--- Testing extract-table with simulated DB failure ---")
res = requests.post(f"{API_BASE}/extract-table", json={
    "document_ids": [4],
    "fields": ["indemnification cap"]
})
if res.status_code != 200:
    print("Extract Failed:", res.text)
    exit(1)

data = res.json()
cell = data["rows"][0]["cells"]["indemnification cap"]
print("Response cell:")
print(cell)
print("Extracted log ID:", cell.get("extraction_log_id"))
