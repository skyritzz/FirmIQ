from qdrant_client import QdrantClient
from qdrant_client.http import models

client = QdrantClient(url="http://qdrant:6333")

# Fetch all chunks for document 43
offset = 0
all_chunks = []

while True:
    res = client.scroll(
        collection_name="firmiq_chunks",
        scroll_filter=models.Filter(
            must=[
                models.FieldCondition(
                    key="document_id",
                    match=models.MatchValue(value=43)
                )
            ]
        ),
        limit=1000,
        offset=offset,
        with_payload=True
    )
    records, next_page_offset = res
    all_chunks.extend(records)
    if next_page_offset is None:
        break
    offset = next_page_offset

print(f"Total chunks retrieved for doc 43: {len(all_chunks)}")

found = False
for chunk in all_chunks:
    text = chunk.payload.get("text", "").lower()
    if "rarest of rare" in text or "rarest" in text:
        print(f"--- FOUND in Chunk ID: {chunk.id} ---")
        print(chunk.payload.get("text", ""))
        found = True

if not found:
    print("Phrase 'rarest of rare' NOT FOUND in any ingested chunks for document 43.")
