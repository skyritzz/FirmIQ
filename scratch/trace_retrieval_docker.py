import asyncio
import os
import sys
from pathlib import Path
import json

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

# The api container sets QDRANT_URL already

from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import get_reranker
from api.routes.extraction import get_sufficiency_threshold

async def trace_retrieval():
    document_id = 1
    field = "post-probation termination notice period"
    
    print(f"--- TASK 1: RETRIEVAL TRACE ---")
    print(f"a) Exact query string sent to hybrid search: '{field}'")
    
    search_results = await hybrid_search(
        query=field,
        top_k=10,
        filters={"document_id": document_id}
    )
    
    reranker = get_reranker()
    texts_to_rerank = [r.get("text", "") for r in search_results]
    rerank_scores = list(reranker.rerank(field, texts_to_rerank))
    
    scored_results = []
    for score_obj, result in zip(rerank_scores, search_results):
        score = float(score_obj)
        scored_results.append((score, result))
        
    scored_results.sort(key=lambda x: x[0], reverse=True)
    
    threshold = get_sufficiency_threshold()
    print(f"\nc) Sufficiency Threshold: {threshold}")
    
    print("\nb) Raw text of every chunk returned (in rank order):")
    for idx, (score, result) in enumerate(scored_results):
        passed = "PASSED" if score >= threshold else "FAILED"
        print(f"\n[Chunk {idx+1}]")
        print(f"Score: {score:.4f} vs Threshold: {threshold:.4f} -> {passed}")
        print(f"Raw Text:\n{result.get('text', '')}")

if __name__ == "__main__":
    asyncio.run(trace_retrieval())
