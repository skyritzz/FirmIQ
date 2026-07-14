import requests
import time

API_BASE = "http://localhost:8000/api"

# Document IDs based on our listing
# ID 1: Sharma_Associates_Service_Agreement_2023.pdf
# ID 4: Merger_Agreement_Draft_2023.pdf
# ID 5: Employment_Contract_Template.pdf
doc_ids = [1, 4, 5]

fields = [
    "indemnification cap",                 # Exists in Merger
    "post-probation termination notice period", # Specific for Employment
    "probation period",                    # Exists in Employment
    "liquidated damages for delay",        # DOES NOT EXIST (OOD test for contract)
]

print("Running Synthetic Contracts Extraction Test...")
print(f"Document IDs: {doc_ids}")
print(f"Fields: {fields}")

req_data = {
    "document_ids": doc_ids,
    "fields": fields
}

start_t = time.time()
try:
    resp = requests.post(f"{API_BASE}/extract-table", json=req_data)
    resp.raise_for_status()
    data = resp.json()
except Exception as e:
    print(f"Extraction failed: {e}")
    exit(1)

elapsed = time.time() - start_t
print(f"Extraction completed in {elapsed:.1f}s\n")

# Expected mapping (Doc ID -> Field -> Expected Value)
expected = {
    1: { # Service Agreement
        "indemnification cap": "[Not Found]",
        "post-probation termination notice period": "[Not Found]", # Or could be 90 days if LLM extrapolates
        "probation period": "[Not Found]",
        "liquidated damages for delay": "[Not Found]",
    },
    4: { # Merger Agreement
        "indemnification cap": "20% of the total consideration (INR 150 Crores)",
        "post-probation termination notice period": "[Not Found]",
        "probation period": "[Not Found]",
        "liquidated damages for delay": "[Not Found]",
    },
    5: { # Employment Contract
        "indemnification cap": "[Not Found]",
        "post-probation termination notice period": "90 days' written notice",
        "probation period": "6 months",
        "liquidated damages for delay": "[Not Found]",
    }
}

# Print results as a simple table
print(f"{'Document (ID)':<20} | {'Field':<30} | {'Expected':<30} | {'Extracted':<30} | Match?")
print("-" * 125)

for row in data.get("rows", []):
    d_id = row["document_id"]
    for f in fields:
        cell = row["cells"].get(f, {})
        extracted = cell.get("extracted_value", "")
        if cell.get("confidence") == "Insufficient Evidence":
            extracted = "[Not Found]"
            
        # Clean newlines for display
        extracted = extracted.replace("\n", " ")
            
        exp = expected.get(d_id, {}).get(f, "Unknown")
        
        match = "N"
        if exp == "[Not Found]" and extracted == "[Not Found]":
            match = "Y"
        elif exp != "[Not Found]" and extracted != "[Not Found]":
            # Strict per-field check: check if the extracted value's core figure 
            # is exactly contained in the SPECIFIC expected value for this row only.
            import re
            nums_in_ext = re.findall(r'\d+', extracted)
            nums_in_exp = set(re.findall(r'\d+', exp))
            if nums_in_ext:
                # If there are numbers in the extracted text, check if ALL of them have an EXACT match in the expected text numbers
                if all(num in nums_in_exp for num in nums_in_ext):
                    match = "Y"
            else:
                # Fallback to string containment if no numbers exist
                if extracted.lower() in exp.lower() or exp.lower() in extracted.lower():
                    match = "Y"
        
        # Trim for display
        exp_disp = exp[:27] + "..." if len(exp) > 30 else exp
        ext_disp = extracted[:27] + "..." if len(extracted) > 30 else extracted
            
        print(f"Doc {d_id:<16} | {f:<30} | {exp_disp:<30} | {ext_disp:<30} | {match}")

