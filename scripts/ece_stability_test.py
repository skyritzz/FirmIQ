#!/usr/bin/env python3
"""
ECE Stability Test: Run OOF calibration 5 times with different random seeds
and report variance. If ECE swings >30% run-to-run, the 20-query dataset
is too small to trust.
"""

import json
import numpy as np
from pathlib import Path
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold

DATASET_PATH = Path(__file__).parent / "labeled_dataset.json"


def calc_ece(preds, trues, n_bins=10):
    ece = 0.0
    bins = np.linspace(0, 1, n_bins + 1)
    bucket_indices = np.digitize(preds, bins) - 1
    for i in range(n_bins):
        mask = bucket_indices == i
        if np.sum(mask) > 0:
            bin_pred = np.mean(preds[mask])
            bin_acc = np.mean(trues[mask])
            ece += (np.sum(mask) / len(preds)) * abs(bin_pred - bin_acc)
    return ece


def run_oof_calibration(logits, labels, random_state=42):
    """Run 5-fold OOF calibration with a given random seed. Returns Platt & Isotonic ECE."""
    kf = KFold(n_splits=5, shuffle=True, random_state=random_state)

    oof_platt_probs = np.zeros_like(logits, dtype=float)
    oof_iso_probs = np.zeros_like(logits, dtype=float)

    for train_idx, val_idx in kf.split(logits):
        X_train = logits[train_idx].reshape(-1, 1)
        y_train = labels[train_idx]

        # Platt
        clf = LogisticRegression(C=1.0, solver='lbfgs')
        clf.fit(X_train, y_train)
        w = clf.coef_[0][0]
        b_lr = clf.intercept_[0]
        temp = 1.0 / w if w > 0 else 1.0
        bias = -b_lr / w if w > 0 else 0.0
        oof_platt_probs[val_idx] = 1 / (1 + np.exp(-(logits[val_idx] - bias) / temp))

        # Isotonic
        iso_reg = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip')
        iso_reg.fit(logits[train_idx], y_train)
        oof_iso_probs[val_idx] = iso_reg.predict(logits[val_idx])

    platt_ece = calc_ece(oof_platt_probs, labels)
    iso_ece = calc_ece(oof_iso_probs, labels)

    return platt_ece, iso_ece


def main():
    if not DATASET_PATH.exists():
        print("ERROR: labeled_dataset.json not found!")
        return

    with open(DATASET_PATH, "r") as f:
        dataset = json.load(f)
        
    synth = [d for d in dataset if d.get("source", "synthetic-llm") == "synthetic-llm"]

    logits = np.array([d["logit"] for d in synth])
    labels = np.array([d["label"] for d in synth])

    print(f"Dataset (Synth-Only): {len(synth)} samples ({sum(labels)} positive, {len(labels) - sum(labels)} negative)")

    seeds = [42, 123, 7, 2025, 99]
    platt_eces = []
    iso_eces = []

    print(f"\n{'='*65}")
    print(f"{'Seed':>6} | {'Platt OOF ECE':>15} | {'Isotonic OOF ECE':>18}")
    print(f"{'-'*65}")

    for seed in seeds:
        p_ece, i_ece = run_oof_calibration(logits, labels, random_state=seed)
        platt_eces.append(p_ece)
        iso_eces.append(i_ece)
        print(f"{seed:>6} | {p_ece:>15.4f} | {i_ece:>18.4f}")

    platt_eces = np.array(platt_eces)
    iso_eces = np.array(iso_eces)

    print(f"{'-'*65}")
    print(f"{'Mean':>6} | {platt_eces.mean():>15.4f} | {iso_eces.mean():>18.4f}")
    print(f"{'Std':>6} | {platt_eces.std():>15.4f} | {iso_eces.std():>18.4f}")
    print(f"{'Min':>6} | {platt_eces.min():>15.4f} | {iso_eces.min():>18.4f}")
    print(f"{'Max':>6} | {platt_eces.max():>15.4f} | {iso_eces.max():>18.4f}")

    # Coefficient of Variation (CV) = std / mean
    platt_cv = platt_eces.std() / platt_eces.mean() * 100 if platt_eces.mean() > 0 else float('inf')
    iso_cv = iso_eces.std() / iso_eces.mean() * 100 if iso_eces.mean() > 0 else float('inf')

    print(f"\n{'='*65}")
    print(f"Stability Analysis")
    print(f"{'='*65}")

    # Relative swing: (max - min) / mean
    platt_swing = (platt_eces.max() - platt_eces.min()) / platt_eces.mean() * 100
    iso_swing = (iso_eces.max() - iso_eces.min()) / iso_eces.mean() * 100

    print(f"  Platt ECE swing:     {platt_swing:.1f}% (max-min)/mean")
    print(f"  Isotonic ECE swing:  {iso_swing:.1f}% (max-min)/mean")
    print(f"  Platt ECE CoV:       {platt_cv:.1f}%")
    print(f"  Isotonic ECE CoV:    {iso_cv:.1f}%")

    SWING_THRESHOLD = 30.0
    print()
    if platt_swing > SWING_THRESHOLD:
        print(f"  ⚠️  Platt ECE swing ({platt_swing:.1f}%) EXCEEDS 30% — "
              f"evidence that the {len(dataset)}-sample dataset is too small to trust.")
    else:
        print(f"  ✅ Platt ECE swing ({platt_swing:.1f}%) is within 30% tolerance.")

    if iso_swing > SWING_THRESHOLD:
        print(f"  ⚠️  Isotonic ECE swing ({iso_swing:.1f}%) EXCEEDS 30% — "
              f"evidence that the {len(dataset)}-sample dataset is too small to trust.")
    else:
        print(f"  ✅ Isotonic ECE swing ({iso_swing:.1f}%) is within 30% tolerance.")


if __name__ == "__main__":
    main()
