import requests

API_BASE = "http://localhost:8000/api"

req_data = {
    "document_ids": [4],
    "fields": ["indemnification cap"]
}

resp = requests.post(f"{API_BASE}/extract-table", json=req_data)
data = resp.json()

for row in data.get("rows", []):
    cell = row["cells"]["indemnification cap"]
    print("=== RAW EXTRACTED VALUE ===")
    print(cell["extracted_value"])
    print("=== SOURCE CHUNK ===")
    print(cell["source_chunk"])
