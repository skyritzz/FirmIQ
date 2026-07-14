import requests
import time
import json
import os
import sseclient

DOCS = [
    (37, "Jeet Hang Subba vs State Of Sikkim"),
    (38, "Dr Thongram Kamala Devi vs The Dhanamanjuri University"),
    (41, "Mayura Maru vs State Of Maharashtra"),
    (42, "Ved Parkash Kharbanda vs Vimal Bindal"),
    (43, "Bachan Singh vs State Of Punjab")
]

QUERIES = [
    "What did the court hold on the primary issue in {case}?",
    "What relief or remedy did the court grant in {case}?",
    "What is the case citation and date of judgment for {case}?"
]
OOS_QUERY = "What is the recommended dosage for paracetamol?"

API_URL = "http://localhost:8000/api/query"

results = []
MD_FILE = "/Users/ayushisharma/.gemini/antigravity-ide/brain/44d179db-dda4-4da3-9c66-495140fa3f81/qa_results.md"

with open(MD_FILE, "w") as f:
    f.write("# QA Pipeline Results\n\n")
    f.write("| Document | Query | Answer | Cited Source (verbatim) | Confidence Score | Latency |\n")
    f.write("|----------|-------|--------|-------------------------|------------------|---------|\n")

def run_query(query_text, intended_doc_id):
    start = time.time()
    try:
        print(f"  Sending query: {query_text}", flush=True)
        resp = requests.post(API_URL, json={"query": query_text}, stream=True, timeout=300)
        resp.raise_for_status()
        
        client = sseclient.SSEClient(resp)
        answer = ""
        confidence = "N/A"
        chunks = []
        
        for event in client.events():
            try:
                data = json.loads(event.data)
                if event.event == "token":
                    answer += data.get("text", "")
                elif event.event == "metadata":
                    confidence = data.get("grounding_score", "N/A")
                elif event.event == "citations":
                    chunks = data.get("source_chunks", [])
                elif event.event == "done":
                    break
            except json.JSONDecodeError:
                pass
                
        latency = round(time.time() - start, 2)
        answer = answer.strip().replace('\n', ' ')
        
        cited_sources = []
        retrieved_doc_ids = []
        for c in chunks:
            doc_id = c.get("document_id")
            retrieved_doc_ids.append(str(doc_id))
            page = c.get("page_number", "?")
            text = c.get("text", "")[:150].replace('\n', ' ') + "..."
            cited_sources.append(f"[Doc {doc_id}, Page {page}]: {text}")
            
        sources_str = "<br><br>".join(cited_sources) if cited_sources else "None"
        
        # Check leak
        unique_docs = set(retrieved_doc_ids)
        leak_flag = ""
        if unique_docs and str(intended_doc_id) not in unique_docs:
            leak_flag = f" **[LEAK: Retrieved {', '.join(unique_docs)} instead of {intended_doc_id}]**"
            
        final_answer = answer + leak_flag
        print(f"  -> Done in {latency}s. Leak? {'Yes' if leak_flag else 'No'}", flush=True)
        
        row = f"| {intended_doc_id} | {query_text} | {final_answer} | {sources_str} | {confidence} | {latency}s |\n"
        with open(MD_FILE, "a") as f:
            f.write(row)
            
        results.append({
            "Document": f"{intended_doc_id}",
            "Query": query_text,
            "Answer": final_answer,
            "Cited Source": sources_str,
            "Confidence Score": confidence,
            "Latency": f"{latency}s"
        })
    except Exception as e:
        print(f"  -> ERROR: {e}", flush=True)
        row = f"| {intended_doc_id} | {query_text} | ERROR: {e} | N/A | N/A | N/A |\n"
        with open(MD_FILE, "a") as f:
            f.write(row)
        results.append({
            "Document": f"{intended_doc_id}",
            "Query": query_text,
            "Answer": f"ERROR: {e}",
            "Cited Source": "N/A",
            "Confidence Score": "N/A",
            "Latency": "N/A"
        })

print("Running QA queries...", flush=True)
for doc_id, case_name in DOCS:
    print(f"\nTesting {case_name} (Doc {doc_id})...", flush=True)
    for q_template in QUERIES:
        q = q_template.format(case=case_name)
        run_query(q, doc_id)
        
    if doc_id in [37, 38, 41]:
        run_query(OOS_QUERY, doc_id)

with open("/Users/ayushisharma/FirmIQ/backend/qa_output.json", "w") as f:
    json.dump(results, f, indent=2)
print("\nDone! Results saved to qa_output.json and qa_results.md", flush=True)
