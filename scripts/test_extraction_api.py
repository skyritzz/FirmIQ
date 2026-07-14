import requests
import json
import time

API_BASE = "http://localhost:8000/api"

print("1. Fetching available documents...")
try:
    resp = requests.get(f"{API_BASE}/documents/")
    resp.raise_for_status()
    docs = resp.json()
except Exception as e:
    print(f"Failed to fetch documents: {e}")
    exit(1)

if not docs:
    print("No documents found! Let's trigger a seed...")
    try:
        import subprocess
        subprocess.run(["python3", "../scripts/seed_documents.py"], check=True)
        print("Waiting 10s for ingestion...")
        time.sleep(10)
        resp = requests.get(f"{API_BASE}/documents/")
        docs = resp.json()
    except Exception as e:
        print(f"Failed to seed: {e}")
        exit(1)

if len(docs) < 2:
    print("Still not enough documents (need 2).")
    exit(1)

# Grab the first two document IDs
doc_ids = [docs[0]["id"], docs[1]["id"]]
print(f"Selected Document IDs: {doc_ids}")
for doc in docs[:2]:
    print(f"  - [{doc['id']}] {doc['original_filename']}")

# 2. Run Extraction
fields = [
    "termination notice period",
    "governing law",
    "indemnification cap"
]

print("\n2. Calling POST /api/extract-table...")
req_data = {
    "document_ids": doc_ids,
    "fields": fields
}

try:
    start_t = time.time()
    extract_resp = requests.post(f"{API_BASE}/extract-table", json=req_data)
    extract_resp.raise_for_status()
    data = extract_resp.json()
    elapsed = time.time() - start_t
    print(f"Extraction completed in {elapsed:.1f}s\n")
except Exception as e:
    print(f"Extraction failed: {e}")
    if 'extract_resp' in locals():
        print(extract_resp.text)
    exit(1)

# 3. Print Results
print("="*90)
print("  EXTRACTION RESULTS")
print("="*90)

col_width = 25
header = f"{'Document':<35} | " + " | ".join([f"{f[:col_width]:<{col_width}}" for f in fields])
print(header)
print("-" * len(header))

for row in data.get("rows", []):
    doc_name = row.get("document_title") or f"Doc {row.get('document_id')}"
    if len(doc_name) > 33:
        doc_name = doc_name[:30] + "..."
        
    row_str = f"{doc_name:<35} | "
    
    cells_str = []
    for f in fields:
        cell = row.get("cells", {}).get(f)
        if cell:
            val = cell.get("extracted_value", "")
            if cell.get("confidence") == "Insufficient Evidence":
                val = "[Not Found]"
                
            val = val.replace("\n", " ")
            if len(val) > col_width - 2:
                val = val[:col_width-5] + "..."
            cells_str.append(f"{val:<{col_width}}")
        else:
            cells_str.append(f"{'ERROR':<{col_width}}")
            
    print(row_str + " | ".join(cells_str))

print("\nAll done!")
