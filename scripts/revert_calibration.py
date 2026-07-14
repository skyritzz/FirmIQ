#!/usr/bin/env python3
"""
REVERT: Refit calibration using ONLY synthetic-llm-sourced entries.
Excludes all cuad-tagged entries from bias/temperature/threshold fitting.
Derives isotonic threshold at P=0.80 crossing.
"""

import json
import numpy as np
from pathlib import Path
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold

DATASET_PATH = Path(__file__).parent / "labeled_dataset.json"
CALIB_PATH = Path(__file__).parent.parent / "backend" / "core" / "calibration.json"


def calc_ece(preds, trues, n_bins=10):
    ece = 0.0
    bins = np.linspace(0, 1, n_bins + 1)
    bucket_indices = np.digitize(preds, bins) - 1
    for i in range(n_bins):
        mask = bucket_indices == i
        if np.sum(mask) > 0:
            ece += (np.sum(mask) / len(preds)) * abs(np.mean(preds[mask]) - np.mean(trues[mask]))
    return ece


def main():
    with open(DATASET_PATH) as f:
        dataset = json.load(f)

    # Load current (broken) calibration
    with open(CALIB_PATH) as f:
        old_calib = json.load(f)

    # Filter to synthetic-llm ONLY
    synth = [d for d in dataset if d.get("source", "synthetic-llm") == "synthetic-llm"]
    cuad = [d for d in dataset if d.get("source") == "cuad"]

    logits = np.array([d["logit"] for d in synth])
    labels = np.array([d["label"] for d in synth])

    print(f"{'='*60}")
    print(f"  CALIBRATION REVERT — Synthetic-LLM Only")
    print(f"{'='*60}")
    print(f"  Fitting on: {len(synth)} synthetic-llm entries (excluding {len(cuad)} cuad)")
    print(f"  Positives: {labels.sum()}, Negatives: {len(labels) - labels.sum()}")
    print(f"\n  BEFORE (broken CUAD-contaminated):")
    print(f"    bias:       {old_calib['bias']:.4f}")
    print(f"    temperature:{old_calib['temperature']:.4f}")
    print(f"    threshold:  {old_calib['sufficiency_threshold']}")

    # 5-Fold OOF to get robust bias/temp
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    biases, temps = [], []
    oof_platt = np.zeros_like(logits, dtype=float)
    oof_iso = np.zeros_like(logits, dtype=float)

    for train_idx, val_idx in kf.split(logits):
        clf = LogisticRegression(C=1.0, solver='lbfgs')
        clf.fit(logits[train_idx].reshape(-1, 1), labels[train_idx])
        w = clf.coef_[0][0]
        b_lr = clf.intercept_[0]
        temp = 1.0 / w if w > 0 else 1.0
        bias = -b_lr / w if w > 0 else 0.0
        biases.append(bias)
        temps.append(temp)
        oof_platt[val_idx] = 1 / (1 + np.exp(-(logits[val_idx] - bias) / temp))

        iso = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip')
        iso.fit(logits[train_idx], labels[train_idx])
        oof_iso[val_idx] = iso.predict(logits[val_idx])

    mean_bias = float(np.mean(biases))
    mean_temp = float(np.mean(temps))

    # Isotonic threshold: fit on full synth set, find P=0.80 crossing
    iso_full = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip')
    iso_full.fit(logits, labels)
    grid = np.linspace(logits.min(), logits.max(), 10000)
    prob_grid = iso_full.predict(grid)
    crossing = np.where(prob_grid >= 0.80)[0]
    iso_threshold = float(grid[crossing[0]]) if len(crossing) > 0 else float(logits.max())

    # Save
    new_calib = {
        "bias": mean_bias,
        "temperature": mean_temp,
        "sufficiency_threshold": round(iso_threshold, 4),
    }
    with open(CALIB_PATH, "w") as f:
        json.dump(new_calib, f, indent=2)

    platt_ece = calc_ece(oof_platt, labels)
    iso_ece = calc_ece(oof_iso, labels)

    # Precision at threshold
    above = logits >= iso_threshold
    prec = np.mean(labels[above]) if above.sum() > 0 else 0.0

    print(f"\n  AFTER (synthetic-llm only refit):")
    print(f"    bias:       {mean_bias:.4f}")
    print(f"    temperature:{mean_temp:.4f}")
    print(f"    threshold:  {iso_threshold:.4f}")
    print(f"\n  OOF ECE (synthetic-llm only):")
    print(f"    Platt:    {platt_ece:.4f}")
    print(f"    Isotonic: {iso_ece:.4f}")
    print(f"\n  Threshold sanity:")
    print(f"    Samples above threshold: {above.sum()}/{len(logits)}")
    print(f"    Empirical precision:     {prec:.2%}")
    print(f"\n✅ Saved reverted calibration.json")
    print(json.dumps(new_calib, indent=2))


if __name__ == "__main__":
    main()
