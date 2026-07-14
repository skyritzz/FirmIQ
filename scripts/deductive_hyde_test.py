#!/usr/bin/env python3
"""
Deductive Query Stress Test for HyDE.

Tests HyDE's core intended use case: queries that require INFERENCE
beyond literal document text (multi-hop, cross-document, comparative,
negation, implication queries).

For each deductive query:
  1. Retrieves chunks WITHOUT HyDE (baseline).
  2. Retrieves chunks WITH HyDE.
  3. Runs logit-identity check on overlapping chunks.
  4. Uses LLM-as-judge to label relevance of top-5 reranked chunks.
  5. Reports per-query and aggregate precision for HyDE-on vs HyDE-off.
"""

import sys
import os
import json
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
from scripts.build_labeled_set import evaluate_chunk

# 15 deductive/multi-hop queries requiring inference across chunks,
# NOT literal lookup. These target the seeded corpus documents:
# Service Agreement, Delhi HC Judgment, SEBI Audit, Merger Agreement, Employment Contract.
DEDUCTIVE_QUERIES = [
    # Cross-document comparison
    "Which agreement has stricter termination penalties — the Service Agreement or the Employment Contract?",
    "Compare the dispute resolution mechanisms across the Service Agreement and the Merger Agreement.",
    "Are the non-compete periods consistent between the Employment Contract and the Merger Agreement?",

    # Multi-hop inference
    "If the employee resigns during the non-compete period, what financial consequences arise from both the Employment Contract and any related clauses?",
    "Could the findings in the Delhi HC judgment about Section 68 additions affect the tax compliance posture of a company undergoing the InnoTech merger?",
    "If BlueStar Financial Services were being acquired, would the SEBI compliance audit findings constitute a material adverse effect under the Merger Agreement?",

    # Negation / absence queries
    "Is there any document in the corpus that explicitly addresses data privacy or GDPR compliance?",
    "Which of the agreements does NOT include an arbitration clause?",
    "Are there any documents that contradict each other on the topic of intellectual property ownership?",

    # Implication / consequence queries
    "What would happen legally if the Service Provider under the Sharma Associates agreement also had an employment contract with the same client?",
    "If the Assessing Officer fails to pass a fresh order by the court-mandated deadline, what are the legal consequences?",
    "Based on the SEBI audit findings, what is the most likely regulatory action if the broker does not remediate the KYC re-verification delays?",

    # Temporal reasoning
    "List all time-bound obligations across the Merger Agreement and identify which ones have the shortest compliance window.",
    "If the merger closes today, which representations and warranties would expire first?",

    # Synthesis across documents
    "Draft a risk summary covering the top 3 legal risks for a hypothetical firm that holds all five documents in this corpus.",
]


async def main():
    print("=" * 70)
    print("  HyDE Deductive Query Stress Test")
    print("  15 multi-hop / inference queries — HyDE ON vs OFF comparison")
    print("=" * 70)

    # Track results
    identity_checks = 0
    identity_failures = 0

    per_query_results = []

    for i, query in enumerate(DEDUCTIVE_QUERIES):
        print(f"\n{'─'*70}")
        print(f"[{i+1}/{len(DEDUCTIVE_QUERIES)}] {query}")
        print(f"{'─'*70}")

        # ── A. Baseline: No HyDE ──
        raw_nohyde = await hybrid_search(query, hypothetical_excerpt="", top_k=20)
        reranked_nohyde = rerank_results(query, raw_nohyde, top_k=5)

        nohyde_map = {}
        for chunk in reranked_nohyde:
            text = chunk.get("text", "")
            if text:
                nohyde_map[text] = chunk.get("rerank_score", 0)

        # Label baseline chunks
        nohyde_labels = []
        for chunk in reranked_nohyde:
            text = chunk.get("text", "")
            if not text:
                continue
            label = await evaluate_chunk(query, text)
            if label != -1:
                nohyde_labels.append(label)

        nohyde_precision = np.mean(nohyde_labels) if nohyde_labels else 0.0

        # ── B. HyDE path ──
        state = QueryState(query=query)
        state = await analyze_query(state)
        hyde_excerpt = state.hypothetical_excerpt
        print(f"  HyDE excerpt: {hyde_excerpt[:120]}..." if hyde_excerpt else "  HyDE excerpt: (empty)")

        raw_hyde = await hybrid_search(query, hypothetical_excerpt=hyde_excerpt, top_k=20)
        reranked_hyde = rerank_results(query, raw_hyde, top_k=5)

        hyde_map = {}
        for chunk in reranked_hyde:
            text = chunk.get("text", "")
            if text:
                hyde_map[text] = chunk.get("rerank_score", 0)

        # Logit-identity check on overlapping chunks
        intersection = set(nohyde_map.keys()).intersection(set(hyde_map.keys()))
        for text in intersection:
            identity_checks += 1
            if abs(nohyde_map[text] - hyde_map[text]) > 1e-5:
                identity_failures += 1

        # Label HyDE chunks
        hyde_labels = []
        for chunk in reranked_hyde:
            text = chunk.get("text", "")
            if not text:
                continue
            label = await evaluate_chunk(query, text)
            if label != -1:
                hyde_labels.append(label)

        hyde_precision = np.mean(hyde_labels) if hyde_labels else 0.0

        # Recall-like metric: how many unique relevant chunks did each path find?
        nohyde_texts = set(c.get("text", "") for c in reranked_nohyde)
        hyde_texts = set(c.get("text", "") for c in reranked_hyde)
        hyde_unique = hyde_texts - nohyde_texts
        nohyde_unique = nohyde_texts - hyde_texts

        per_query_results.append({
            "query": query,
            "nohyde_precision": nohyde_precision,
            "hyde_precision": hyde_precision,
            "nohyde_top5_count": len(nohyde_labels),
            "hyde_top5_count": len(hyde_labels),
            "overlap_chunks": len(intersection),
            "hyde_unique_chunks": len(hyde_unique),
            "nohyde_unique_chunks": len(nohyde_unique),
        })

        delta = hyde_precision - nohyde_precision
        indicator = "▲" if delta > 0 else ("▼" if delta < 0 else "=")
        print(f"  No-HyDE Precision@5: {nohyde_precision:.0%}  |  HyDE Precision@5: {hyde_precision:.0%}  |  {indicator} {delta:+.0%}")
        print(f"  Overlap: {len(intersection)} chunks  |  HyDE-unique: {len(hyde_unique)}  |  NoHyDE-unique: {len(nohyde_unique)}")

    # ── Aggregate Report ──
    print(f"\n{'='*70}")
    print(f"  AGGREGATE RESULTS")
    print(f"{'='*70}")

    all_nohyde_p = [r["nohyde_precision"] for r in per_query_results]
    all_hyde_p = [r["hyde_precision"] for r in per_query_results]

    mean_nohyde = np.mean(all_nohyde_p)
    mean_hyde = np.mean(all_hyde_p)

    print(f"\n  Mean Precision@5 (No HyDE):  {mean_nohyde:.2%}")
    print(f"  Mean Precision@5 (HyDE):     {mean_hyde:.2%}")
    print(f"  Delta:                       {mean_hyde - mean_nohyde:+.2%}")

    wins = sum(1 for h, n in zip(all_hyde_p, all_nohyde_p) if h > n)
    losses = sum(1 for h, n in zip(all_hyde_p, all_nohyde_p) if h < n)
    ties = sum(1 for h, n in zip(all_hyde_p, all_nohyde_p) if h == n)

    print(f"\n  HyDE wins: {wins}  |  HyDE losses: {losses}  |  Ties: {ties}")

    print(f"\n  Logit Identity Checks: {identity_checks}")
    print(f"  Logit Identity Fails:  {identity_failures}")

    if identity_failures == 0:
        print(f"  ✅ Logit isolation PASSED — reranker scores identical for overlapping chunks.")
    else:
        print(f"  ❌ Logit isolation FAILED — {identity_failures}/{identity_checks} chunks had score drift!")

    # ── Per-Query Breakdown Table ──
    print(f"\n{'='*70}")
    print(f"  PER-QUERY BREAKDOWN")
    print(f"{'='*70}")
    print(f"  {'#':>2} | {'NoHyDE':>7} | {'HyDE':>7} | {'Δ':>5} | Query (truncated)")
    print(f"  {'─'*65}")
    for i, r in enumerate(per_query_results):
        delta = r["hyde_precision"] - r["nohyde_precision"]
        print(f"  {i+1:>2} | {r['nohyde_precision']:>6.0%} | {r['hyde_precision']:>6.0%} | {delta:>+4.0%} | {r['query'][:50]}")

    # Save results
    out_path = Path(__file__).parent / "deductive_hyde_results.json"
    with open(out_path, "w") as f:
        json.dump({
            "identity_checks": identity_checks,
            "identity_failures": identity_failures,
            "mean_nohyde_precision": round(mean_nohyde, 4),
            "mean_hyde_precision": round(mean_hyde, 4),
            "wins": wins,
            "losses": losses,
            "ties": ties,
            "per_query": per_query_results,
        }, f, indent=2)

    print(f"\n✅ Full results saved to {out_path}")


if __name__ == "__main__":
    asyncio.run(main())
