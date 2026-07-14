from qdrant_client import QdrantClient
from collections import defaultdict

client = QdrantClient(url="http://qdrant:6333")

offset = 0
doc_counts = defaultdict(int)
doc_names = {}

while True:
    res = client.scroll(
        collection_name="firmiq_chunks",
        limit=1000,
        offset=offset,
        with_payload=True
    )
    records, next_page_offset = res
    for r in records:
        if r.payload.get("doc_type") == "judgment":
            did = r.payload.get("document_id")
            doc_counts[did] += 1
            doc_names[did] = r.payload.get("filename")
    if next_page_offset is None:
        break
    offset = next_page_offset

print("Judgments in Qdrant by length (chunks):")
for doc_id, count in sorted(doc_counts.items(), key=lambda x: x[1], reverse=True):
    print(f"ID: {doc_id} | Chunks: {count} | Filename: {doc_names[doc_id]}")
