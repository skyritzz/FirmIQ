import sys
import os
import json
import random
import asyncio
from pathlib import Path
import numpy as np

os.environ["QDRANT_URL"] = "http://localhost:6335"
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root / "backend"))
sys.path.append(str(project_root))

from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import rerank_results
from agents.query_agent import analyze_query, QueryState
from scripts.build_labeled_set import QUERIES, evaluate_chunk

async def main():
    print("Testing HyDE Retrieval Calibration Shift...")
    
    # 5. Randomly sample 20 queries to avoid bias
    random.seed(42)
    test_queries = random.sample(QUERIES, 20)
    
    results_data = []
    
    # Track identities for assertion
    identity_failures = 0
    identity_checks = 0
    
    for i, q in enumerate(test_queries):
        print(f"\n[{i+1}/{len(test_queries)}] Query: {q}")
        
        # A. Get Non-HyDE results
        raw_nohyde = await hybrid_search(q, hypothetical_excerpt="", top_k=20)
        reranked_nohyde = rerank_results(q, raw_nohyde, top_k=10)
        nohyde_map = {chunk["text"]: chunk.get("rerank_score", 0) for chunk in reranked_nohyde if "text" in chunk}
        
        # B. Get HyDE results
        state = QueryState(query=q)
        state = await analyze_query(state)
        hyde = state.hypothetical_excerpt
        print(f"  HyDE Excerpt generated: {bool(hyde)}")
        
        raw_hyde = await hybrid_search(q, hypothetical_excerpt=hyde, top_k=20)
        reranked_hyde = rerank_results(q, raw_hyde, top_k=10)
        hyde_map = {chunk["text"]: chunk.get("rerank_score", 0) for chunk in reranked_hyde if "text" in chunk}
        
        # 3. Architecture check: Logit Identity
        intersection = set(nohyde_map.keys()).intersection(set(hyde_map.keys()))
        for text in intersection:
            identity_checks += 1
            if abs(nohyde_map[text] - hyde_map[text]) > 1e-5:
                identity_failures += 1
                
        # 4. LLM Labeling (on the HyDE path for ECE calculation)
        for j, chunk in enumerate(reranked_hyde):
            logit = chunk.get("rerank_score", 0)
            text = chunk.get("text", "")
            if not text: continue
            
            # Skip evaluation if it failed (-1)
            label = await evaluate_chunk(q, text)
            if label != -1:
                results_data.append({"logit": logit, "label": label})
                
    # Load calibration.json to check ECE
    calib_path = project_root / "backend" / "core" / "calibration.json"
    with open(calib_path, "r") as f:
        calib = json.load(f)
        
    bias = calib["bias"]
    temp = calib["temperature"]
    
    logits = np.array([d["logit"] for d in results_data])
    labels = np.array([d["label"] for d in results_data])
    
    probs = 1 / (1 + np.exp(-(logits - bias) / temp))
    
    def calc_ece(preds, trues):
        ece = 0.0
        bins = np.linspace(0, 1, 11)
        bucket_indices = np.digitize(preds, bins) - 1
        for i in range(10):
            mask = bucket_indices == i
            if np.sum(mask) > 0:
                bin_pred = np.mean(preds[mask])
                bin_acc = np.mean(trues[mask])
                ece += (np.sum(mask) / len(preds)) * abs(bin_pred - bin_acc)
        return ece
        
    ece = calc_ece(probs, labels)
    
    print("\n" + "="*50)
    print("HyDE Calibration Sanity Check Results")
    print("="*50)
    
    # 1. & 2. Baseline is 0.096
    baseline_ece = 0.096
    allowed_variance = 0.05
    
    print(f"Logit Identity Checks:  {identity_checks} chunks compared")
    print(f"Logit Identity Fails:   {identity_failures}")
    print(f"Old Held-out ECE:       {baseline_ece:.4f}")
    print(f"New HyDE Path ECE:      {ece:.4f}")
    
    passed_identity = (identity_failures == 0)
    passed_ece = abs(ece - baseline_ece) <= allowed_variance
    
    if passed_identity and passed_ece:
        print("✅ SUCCESS: The architecture is strictly isolated and logit distribution holds.")
    else:
        print("❌ WARNING: Sanity check failed!")
        if not passed_identity:
            print("  -> Reranker logits changed for the same chunk! Isolation is broken.")
        if not passed_ece:
            print("  -> ECE shifted outside the 2-std allowed variance (0.096 ± 0.05).")
        
if __name__ == "__main__":
    asyncio.run(main())
