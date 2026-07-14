#!/usr/bin/env python3
"""
Convert CUAD (Contract Understanding Atticus Dataset) into calibration triples
for FirmIQ's hallucination firewall.

For each CUAD clause:
  - Generates a natural-language legal query from the clause category
  - Uses the contract paragraph as the chunk text
  - Labels: 1 if CUAD has a human-annotated answer span, 0 if is_impossible
  - Runs each (query, chunk) pair through our BGE cross-encoder to get the raw logit
  - Tags source as "cuad" (vs "synthetic-llm" for existing data)

Targets: ~150-200 labeled triples across 8+ categories.
"""

import sys
import os
import json
import random
from pathlib import Path
from collections import defaultdict

os.environ["QDRANT_URL"] = "http://localhost:6335"
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root / "backend"))

CUAD_PATH = Path(__file__).parent / "cuad_raw" / "test.json"
EXISTING_DATASET_PATH = Path(__file__).parent / "labeled_dataset.json"
OUTPUT_PATH = Path(__file__).parent / "labeled_dataset.json"

# Map CUAD category suffixes to natural-language legal queries.
# We select 10 diverse categories relevant to Indian law firm practice.
CATEGORY_QUERY_MAP = {
    "Termination For Convenience": [
        "Can either party terminate this contract without cause?",
        "What are the termination for convenience provisions?",
        "Under what conditions can the contract be terminated without breach?",
    ],
    "Anti-Assignment": [
        "Is consent required to assign this contract to a third party?",
        "Can the contract be transferred without the other party's approval?",
        "What are the anti-assignment restrictions in this agreement?",
    ],
    "Cap On Liability": [
        "Is there a cap on liability for breach of obligations?",
        "What is the maximum liability under this contract?",
        "Does the agreement limit the amount recoverable for damages?",
    ],
    "Non-Compete": [
        "Does this contract contain a non-compete clause?",
        "Is either party restricted from competing in a certain geography or sector?",
        "What are the non-competition obligations under this agreement?",
    ],
    "Governing Law": [
        "Which jurisdiction's law governs this contract?",
        "What is the governing law provision in this agreement?",
        "Under which state or country's laws is this contract interpreted?",
    ],
    "Ip Ownership Assignment": [
        "Does intellectual property created by one party become the other's property?",
        "Who owns the IP developed under this contract?",
        "Are there IP assignment provisions in this agreement?",
    ],
    "License Grant": [
        "Does the contract grant a license to intellectual property?",
        "What license rights are granted under this agreement?",
        "Is there a licensing provision in this contract?",
    ],
    "Change Of Control": [
        "What happens to the contract if one party undergoes a change of control?",
        "Is consent required for a merger or acquisition affecting the contract?",
        "Does a change of control trigger termination rights?",
    ],
    "Audit Rights": [
        "Does either party have the right to audit the other's records?",
        "Are there audit or inspection provisions in this agreement?",
        "Can a party examine the counterparty's books for compliance?",
    ],
    "Liquidated Damages": [
        "Does the contract specify liquidated damages for breach?",
        "Is there a termination fee or predetermined damages clause?",
        "What are the financial penalties for contract breach?",
    ],
}

# How many of each type to target
TARGET_POSITIVES_PER_CAT = 10  # with answer
TARGET_NEGATIVES_PER_CAT = 10  # is_impossible
TARGET_TOTAL = 200


def extract_category(question: str) -> str:
    """Extract the category name from a CUAD question string."""
    # CUAD format: 'Highlight the parts ... related to "Category Name" ...'
    if '"' in question:
        parts = question.split('"')
        if len(parts) >= 2:
            return parts[1]
    return ""


def load_cuad_by_category(cuad_path: str) -> dict:
    """Load CUAD and organize by category."""
    with open(cuad_path, "r") as f:
        data = json.load(f)

    by_category = defaultdict(lambda: {"positive": [], "negative": []})

    for doc in data["data"]:
        title = doc["title"]
        for para in doc["paragraphs"]:
            context = para["context"]
            # Skip very short contexts (< 100 chars) — not useful as chunks
            if len(context) < 100:
                continue
            # Truncate very long contexts to ~1500 chars (typical chunk size)
            if len(context) > 1500:
                context = context[:1500]

            for qa in para["qas"]:
                category = extract_category(qa["question"])
                if category not in CATEGORY_QUERY_MAP:
                    continue

                is_impossible = qa.get("is_impossible", True)
                answers = qa.get("answers", [])

                entry = {
                    "category": category,
                    "context": context,
                    "question": qa["question"],
                    "has_answer": not is_impossible and len(answers) > 0,
                    "answer_text": answers[0]["text"] if answers else "",
                    "doc_title": title,
                }

                if entry["has_answer"]:
                    by_category[category]["positive"].append(entry)
                else:
                    by_category[category]["negative"].append(entry)

    return by_category


def main():
    print("=" * 65)
    print("  CUAD → FirmIQ Calibration Pipeline")
    print("=" * 65)

    # 1. Load and organize CUAD
    print("\n1. Loading CUAD dataset...")
    by_category = load_cuad_by_category(str(CUAD_PATH))

    for cat, entries in sorted(by_category.items()):
        print(f"   {cat:30s} | +{len(entries['positive']):3d} / -{len(entries['negative']):3d}")

    # 2. Sample balanced subset
    print(f"\n2. Sampling balanced subset (~{TARGET_TOTAL} entries across {len(CATEGORY_QUERY_MAP)} categories)...")
    random.seed(42)
    sampled = []

    for category, queries in CATEGORY_QUERY_MAP.items():
        pos = by_category[category]["positive"]
        neg = by_category[category]["negative"]

        # Sample positives
        pos_sample = random.sample(pos, min(TARGET_POSITIVES_PER_CAT, len(pos)))
        neg_sample = random.sample(neg, min(TARGET_NEGATIVES_PER_CAT, len(neg)))

        for entry in pos_sample:
            query = random.choice(queries)
            sampled.append({
                "query": query,
                "text": entry["context"],
                "label": 1,
                "source": "cuad",
                "cuad_category": category,
                "cuad_doc": entry["doc_title"],
            })

        for entry in neg_sample:
            query = random.choice(queries)
            sampled.append({
                "query": query,
                "text": entry["context"],
                "label": 0,
                "source": "cuad",
                "cuad_category": category,
                "cuad_doc": entry["doc_title"],
            })

    print(f"   Sampled {len(sampled)} CUAD entries")
    print(f"   Positives: {sum(1 for s in sampled if s['label'] == 1)}")
    print(f"   Negatives: {sum(1 for s in sampled if s['label'] == 0)}")
    cats_repr = set(s["cuad_category"] for s in sampled)
    print(f"   Categories: {len(cats_repr)}")

    # 3. Run through our cross-encoder reranker to get raw logits
    print("\n3. Scoring with BGE cross-encoder reranker...")
    from retrieval.reranker import get_reranker
    reranker = get_reranker()
    if not reranker:
        print("ERROR: Could not load reranker!")
        return

    for i, entry in enumerate(sampled):
        scores = list(reranker.rerank(entry["query"], [entry["text"]]))
        entry["logit"] = float(scores[0])
        if (i + 1) % 50 == 0:
            print(f"   Scored {i+1}/{len(sampled)}")

    print(f"   Scored all {len(sampled)} entries")

    # 4. Load existing dataset and tag source
    print("\n4. Merging with existing labeled_dataset.json...")
    if EXISTING_DATASET_PATH.exists():
        with open(EXISTING_DATASET_PATH, "r") as f:
            existing = json.load(f)
        # Tag existing entries
        for entry in existing:
            if "source" not in entry:
                entry["source"] = "synthetic-llm"
        print(f"   Existing entries: {len(existing)} (tagged as 'synthetic-llm')")
    else:
        existing = []
        print("   No existing dataset found.")

    # Merge
    merged = existing + sampled
    print(f"   Merged total: {len(merged)}")

    # 5. Save
    with open(OUTPUT_PATH, "w") as f:
        json.dump(merged, f, indent=2)
    print(f"\n✅ Saved merged dataset to {OUTPUT_PATH}")

    # 6. Summary statistics
    print(f"\n{'='*65}")
    print(f"  MERGED DATASET SUMMARY")
    print(f"{'='*65}")

    sources = defaultdict(lambda: {"total": 0, "pos": 0, "neg": 0})
    for entry in merged:
        src = entry.get("source", "unknown")
        sources[src]["total"] += 1
        if entry["label"] == 1:
            sources[src]["pos"] += 1
        else:
            sources[src]["neg"] += 1

    for src, stats in sources.items():
        print(f"  {src:15s} | Total: {stats['total']:4d} | Pos: {stats['pos']:3d} | Neg: {stats['neg']:3d}")

    print(f"  {'GRAND TOTAL':15s} | Total: {len(merged):4d}")

    # Logit distribution by source
    import numpy as np
    for src in sources:
        logits = [e["logit"] for e in merged if e.get("source") == src]
        arr = np.array(logits)
        print(f"\n  {src} logit distribution:")
        print(f"    Mean: {arr.mean():.4f}  Std: {arr.std():.4f}  Min: {arr.min():.4f}  Max: {arr.max():.4f}")


if __name__ == "__main__":
    main()
