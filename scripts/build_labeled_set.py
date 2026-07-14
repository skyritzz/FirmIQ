#!/usr/import/env python3
"""
Empirical Calibration for FirmIQ (Platt Scaling)

Runs a smoke test of 20 queries against the indexed corpus.
Uses LLM-as-a-judge to label the top retrieved chunks as relevant (1) or irrelevant (0).
Fits a Logistic Regression on the raw cross-encoder logits.
Updates calibration.json with the optimal bias and temperature.
"""

import sys
import os
import json
import asyncio
from pathlib import Path

# Override Qdrant URL for host machine execution (port 6335)
os.environ["QDRANT_URL"] = "http://localhost:6335"

# Add backend to path so we can import modules
sys.path.append(str(Path(__file__).parent.parent / "backend"))

try:
    from sklearn.linear_model import LogisticRegression
    import numpy as np
    import fastembed
    import qdrant_client
    import pydantic_settings
except ImportError:
    print("Installing required packages and backend dependencies...")
    req_path = Path(__file__).parent.parent / "backend" / "requirements.txt"
    os.system(f"{sys.executable} -m pip install -r {req_path}")
    os.system(f"{sys.executable} -m pip install scikit-learn numpy fastembed qdrant-client rank_bm25")
    from sklearn.linear_model import LogisticRegression
    import numpy as np

from retrieval.hybrid_search import hybrid_search
from retrieval.reranker import get_reranker
from retrieval.bm25_store import load_from_qdrant
from agents.query_agent import call_ollama

# The 20-query smoke test set based on the seeded corpus
QUERIES = [
    # Sharma Associates Service Agreement
    "What is the monthly retainer fee for Sharma Associates?",
    "Can the client terminate the agreement if there's a conflict of interest?",
    "What is the penalty for early termination without cause?",
    "Is there a cap on the service provider's liability?",
    "Who is the arbitration seat for disputes in the Service Agreement?",
    "How much notice is required for terminating the Service Agreement?",
    "Are out-of-pocket expenses included in the monthly retainer?",
    "What happens to intellectual property created during the service?",
    "Is there a non-solicitation clause for Sharma Associates?",

    # Delhi HC Judgment
    "Why did the Assessing Officer make additions under Section 68?",
    "Did the petitioner submit bank statements for the cash credits?",
    "What did the High Court rule regarding the CIT(A) order?",
    "What is the deadline for the Assessing Officer to pass a fresh order?",
    "Was the section 14A disallowance computed correctly?",
    "Who represented the respondent revenue department?",
    "Did the court find the assessee's explanation satisfactory?",
    "What assessment year does the Delhi HC judgment pertain to?",
    "Was the matter remanded back to the Assessing Officer?",

    # SEBI Compliance Audit
    "What was the overall compliance rating for BlueStar Financial Services?",
    "How many clients delayed their KYC re-verification?",
    "Was there any penalty for margin shortfall?",
    "Who is the compliance officer for insider trading?",
    "What was the net worth maintained by the broker?",
    "Did the SEBI audit find any issues with the algorithmic trading system?",
    "Were there any customer complaints pending for more than 30 days?",
    "Did the broker maintain adequate disaster recovery systems?",
    "What was the penalty proposed by the auditor?",

    # Merger Agreement
    "What is the total consideration for the InnoTech DataForge merger?",
    "How much of the consideration is in cash vs stock?",
    "What happens to the employees of the Target Company?",
    "What is the indemnification cap for the shareholders?",
    "How long is the non-compete period for the founders?",
    "Who is acting as the legal counsel for the Acquirer?",
    "What are the conditions precedent to the closing?",
    "Is there a material adverse effect clause in the merger?",
    "What is the jurisdiction for disputes under the merger agreement?",
    
    # Employment Contract
    "What is the employee's base salary?",
    "How many days of paid leave is the employee entitled to?",
    "What is the notice period for resignation?",
    "Does the employment contract contain a non-compete clause?"
]

JUDGE_PROMPT = """
You are an expert legal assistant. Your task is to evaluate if a given document chunk is relevant to answering the user's query.

Query: "{query}"

Document Chunk:
"{chunk_text}"

Does this document chunk contain information that directly helps answer the query?
Respond with EXACTLY ONE NUMBER: "1" if relevant, or "0" if irrelevant. Do not provide any explanation or other text.
"""

async def evaluate_chunk(query: str, chunk_text: str) -> int:
    """Use local LLM to judge relevance."""
    prompt = JUDGE_PROMPT.format(query=query, chunk_text=chunk_text[:1000])
    try:
        # call_ollama returns the string response
        response = await call_ollama(prompt, num_predict=10)
        text = response.strip()
        if "1" in text:
            return 1
        return 0
    except Exception as e:
        print(f"      LLM Evaluation failed: {e}")
        return -1

async def main():
    print("=" * 60)
    print("⚖️  FirmIQ Empirical Calibration (Platt Scaling)")
    print("=" * 60)
    
    # 1. Load BM25 index
    print("\nLoading BM25 Index from Qdrant...")
    load_from_qdrant()
    
    # 2. Get Reranker
    print("\nLoading BGE Reranker...")
    reranker = get_reranker()
    if not reranker:
        print("❌ Could not load reranker.")
        return

    raw_logits = []
    labels = []
    
    print(f"\nRunning {len(QUERIES)} queries to build labeled set...")
    for i, query in enumerate(QUERIES):
        print(f"\n[{i+1}/{len(QUERIES)}] Query: {query}")
        
        # Hybrid search (get top 10 to balance positive and negative examples)
        results = await hybrid_search(query, top_k=10)
        print(f"  Retrieved {len(results)} chunks")
        
        if not results:
            continue
            
        # Get raw logits from the reranker directly
        texts = [r.get("text", "") for r in results]
        scores = list(reranker.rerank(query, texts))
        
        for j, (result, score) in enumerate(zip(results, scores)):
            logit = float(score)
            text = result.get("text", "")
            
            # Use LLM as Judge
            label = await evaluate_chunk(query, text)
            
            raw_logits.append(logit)
            labels.append(label)
            
            # Print sample to watch progress
            label_str = "✅ Relevant" if label == 1 else "❌ Irrelevant"
            print(f"    Chunk {j+1}: Logit {logit:+.2f} | {label_str}")

    # Ensure we have enough data
    if len(raw_logits) < 20 or len(set(labels)) < 2:
        print("\n⚠️  Not enough labeled data or only one class (all 1s or all 0s) found. Cannot run logistic regression.")
        print(f"Found {len(labels)} total chunks. Positives: {sum(labels)}, Negatives: {len(labels) - sum(labels)}")
        return

    # 3. Fit Logistic Regression
    print("\nFitting Logistic Regression (Platt Scaling)...")
    X = np.array(raw_logits).reshape(-1, 1)
    y = np.array(labels)
    
    # We use a standard LogisticRegression
    # Probability P(y=1|X) = 1 / (1 + exp(-(X*w + b)))
    # Our formula in query_agent.py is 1 / (1 + exp(-(raw_score - bias) / temperature))
    # So w = 1 / temperature  ==> temperature = 1 / w
    # b_lr = -bias / temperature ==> bias = -b_lr / w
    
    clf = LogisticRegression(C=1.0, solver='lbfgs')
    clf.fit(X, y)
    
    w = clf.coef_[0][0]
    b_lr = clf.intercept_[0]
    
    if w <= 0:
        print("⚠️ Warning: Reranker logits are negatively correlated with relevance (w <= 0). Reverting to defaults.")
        temperature = 1.0
        bias = 0.0
    else:
        temperature = 1.0 / w
        bias = -b_lr / w

    # Calculate an optimal sufficiency threshold (e.g. where probability = 0.5, which is exactly `bias`)
    # To be conservative as discussed, we can set threshold at 80% probability
    # logit for 80% = bias + temperature * ln(0.8/0.2) = bias + temperature * 1.386
    threshold = bias + (temperature * 1.386)

    print(f"\n📊 Calibration Results:")
    print(f"  Total samples: {len(labels)}")
    print(f"  Positives:     {sum(labels)}")
    print(f"  Negatives:     {len(labels) - sum(labels)}")
    print(f"  ---")
    print(f"  Bias (b):      {bias:.4f}")
    print(f"  Temp (T):      {temperature:.4f}")
    print(f"  Sufficiency:   {threshold:.4f} (Raw logit for 80% confidence)")
    
    # 4. Save to calibration.json
    calib_path = Path(__file__).parent.parent / "backend" / "core" / "calibration.json"
    
    config = {
        "bias": round(float(bias), 4),
        "temperature": round(float(temperature), 4),
        "sufficiency_threshold": round(float(threshold), 4)
    }
    
    with open(calib_path, "w") as f:
        json.dump(config, f, indent=2)
        
    print(f"\n✅ Updated {calib_path.relative_to(Path.cwd())}")

if __name__ == "__main__":
    asyncio.run(main())
