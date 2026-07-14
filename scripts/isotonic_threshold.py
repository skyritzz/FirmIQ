#!/usr/bin/env python3
"""
Isotonic-derived sufficiency threshold for FirmIQ.

Instead of computing the threshold algebraically from Platt scaling
(bias + temperature * ln(4)), this script:
  1. Fits IsotonicRegression on OOF (out-of-fold) data via 5-fold CV.
  2. Finds the raw logit where the isotonic-predicted P(relevant) crosses 0.80.
  3. Updates calibration.json with this empirically-derived threshold.
  4. Reports before/after values and ECE comparison.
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
            bin_pred = np.mean(preds[mask])
            bin_acc = np.mean(trues[mask])
            ece += (np.sum(mask) / len(preds)) * abs(bin_pred - bin_acc)
    return ece


def find_isotonic_threshold(logits, labels, target_prob=0.80):
    """
    Use 5-fold OOF isotonic predictions to find the logit
    where isotonic P(relevant) = target_prob.
    
    Returns the threshold logit value and the OOF predictions.
    """
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    oof_iso_probs = np.zeros_like(logits, dtype=float)
    oof_platt_probs = np.zeros_like(logits, dtype=float)

    for train_idx, val_idx in kf.split(logits):
        # Isotonic
        iso_reg = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip')
        iso_reg.fit(logits[train_idx], labels[train_idx])
        oof_iso_probs[val_idx] = iso_reg.predict(logits[val_idx])

        # Platt (for comparison)
        clf = LogisticRegression(C=1.0, solver='lbfgs')
        clf.fit(logits[train_idx].reshape(-1, 1), labels[train_idx])
        w = clf.coef_[0][0]
        b_lr = clf.intercept_[0]
        temp = 1.0 / w if w > 0 else 1.0
        bias = -b_lr / w if w > 0 else 0.0
        oof_platt_probs[val_idx] = 1 / (1 + np.exp(-(logits[val_idx] - bias) / temp))

    # Now fit a FULL isotonic model on all data to get a smooth logit→prob mapping
    iso_full = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip')
    iso_full.fit(logits, labels)

    # Find the logit where isotonic probability crosses target_prob
    # Sample a dense grid of logits and find the crossing point
    logit_grid = np.linspace(logits.min(), logits.max(), 10000)
    prob_grid = iso_full.predict(logit_grid)

    # Find first logit where prob >= target_prob
    crossing_indices = np.where(prob_grid >= target_prob)[0]
    if len(crossing_indices) > 0:
        iso_threshold = float(logit_grid[crossing_indices[0]])
    else:
        # Fallback: use the highest logit (all probs below target)
        print(f"  WARNING: Isotonic never reaches {target_prob}. Using max logit.")
        iso_threshold = float(logits.max())

    return iso_threshold, oof_iso_probs, oof_platt_probs, iso_full


def main():
    # Load dataset
    if not DATASET_PATH.exists():
        print("ERROR: labeled_dataset.json not found!")
        return

    with open(DATASET_PATH, "r") as f:
        dataset = json.load(f)

    logits = np.array([d["logit"] for d in dataset])
    labels = np.array([d["label"] for d in dataset])

    print(f"Dataset: {len(dataset)} samples ({sum(labels)} positive, {len(labels) - sum(labels)} negative)")

    # Load current calibration
    with open(CALIB_PATH, "r") as f:
        old_calib = json.load(f)

    old_threshold = old_calib["sufficiency_threshold"]
    print(f"\n{'='*60}")
    print(f"BEFORE: sufficiency_threshold = {old_threshold}")
    print(f"  (Derived via Platt algebraic formula: bias + temp * ln(4))")
    print(f"{'='*60}")

    # Derive isotonic threshold
    iso_threshold, oof_iso_probs, oof_platt_probs, iso_model = find_isotonic_threshold(
        logits, labels, target_prob=0.80
    )

    # Compute OOF ECEs
    platt_ece = calc_ece(oof_platt_probs, labels)
    iso_ece = calc_ece(oof_iso_probs, labels)

    print(f"\n{'='*60}")
    print(f"OOF Calibration Comparison")
    print(f"{'='*60}")
    print(f"  Platt OOF ECE:     {platt_ece:.4f}")
    print(f"  Isotonic OOF ECE:  {iso_ece:.4f}")

    # Empirical precision at the isotonic threshold
    mask_above = logits >= iso_threshold
    count_above = np.sum(mask_above)
    precision_above = np.mean(labels[mask_above]) if count_above > 0 else 0.0

    print(f"\n{'='*60}")
    print(f"Isotonic Threshold Analysis")
    print(f"{'='*60}")
    print(f"  Isotonic 80% threshold:  {iso_threshold:+.4f} (raw logit)")
    print(f"  Samples above threshold: {count_above}")
    print(f"  Empirical precision:     {precision_above:.2%}")

    # Compare with old Platt threshold precision
    mask_old = logits >= old_threshold
    count_old = np.sum(mask_old)
    precision_old = np.mean(labels[mask_old]) if count_old > 0 else 0.0

    print(f"\n  Old Platt threshold:     {old_threshold:+.4f}")
    print(f"  Samples above old:       {count_old}")
    print(f"  Precision at old:        {precision_old:.2%}")

    # Spot-check: what isotonic probability does each threshold map to?
    iso_prob_at_old = iso_model.predict(np.array([old_threshold]))[0]
    iso_prob_at_new = iso_model.predict(np.array([iso_threshold]))[0]
    print(f"\n  Isotonic P(relevant) at old threshold: {iso_prob_at_old:.4f}")
    print(f"  Isotonic P(relevant) at new threshold: {iso_prob_at_new:.4f}")

    # Update calibration.json
    new_calib = old_calib.copy()
    new_calib["sufficiency_threshold"] = round(float(iso_threshold), 4)

    with open(CALIB_PATH, "w") as f:
        json.dump(new_calib, f, indent=2)

    print(f"\n{'='*60}")
    print(f"AFTER: sufficiency_threshold = {new_calib['sufficiency_threshold']}")
    print(f"  (Derived via isotonic regression crossing at P=0.80)")
    print(f"{'='*60}")
    print(f"\n✅ Updated {CALIB_PATH}")
    print(json.dumps(new_calib, indent=2))


if __name__ == "__main__":
    main()
