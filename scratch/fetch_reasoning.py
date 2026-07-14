import requests
import json

API_BASE = "http://localhost:8000/api"

req_data = {
    "document_ids": [1, 5],
    "fields": [
        "post-probation termination notice period",
        "liquidated damages for delay",
        "probation period"
    ]
}

resp = requests.post(f"{API_BASE}/extract-table", json=req_data)
data = resp.json()

for row in data.get("rows", []):
    d_id = row["document_id"]
    for f in req_data["fields"]:
        cell = row["cells"].get(f, {})
        reason = cell.get("reason", "No reason provided")
        print(f"Doc {d_id} | {f} => REASON: {reason}")
