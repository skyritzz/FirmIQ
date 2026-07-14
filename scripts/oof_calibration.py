import sys
import os
import json
import numpy as np
from pathlib import Path
from sklearn.linear_model import LogisticRegression
from sklearn.isotonic import IsotonicRegression
from sklearn.model_selection import KFold

DATASET_PATH = Path(__file__).parent / "labeled_dataset.json"

def main():
    if not DATASET_PATH.exists():
        print("Dataset not found!")
        return

    with open(DATASET_PATH, "r") as f:
        dataset = json.load(f)

    logits = np.array([d["logit"] for d in dataset])
    labels = np.array([d["label"] for d in dataset])

    # K-Fold Out-of-Fold (OOF) Evaluation
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    oof_platt_probs = np.zeros_like(logits, dtype=float)
    oof_iso_probs = np.zeros_like(logits, dtype=float)
    
    biases = []
    temps = []

    for train_idx, val_idx in kf.split(logits):
        X_train = logits[train_idx].reshape(-1, 1)
        y_train = labels[train_idx]
        X_val = logits[val_idx].reshape(-1, 1)
        
        # 1. Platt Fit
        clf = LogisticRegression(C=1.0, solver='lbfgs')
        clf.fit(X_train, y_train)
        
        w = clf.coef_[0][0]
        b_lr = clf.intercept_[0]
        
        temp = 1.0 / w if w > 0 else 1.0
        bias = -b_lr / w if w > 0 else 0.0
        
        biases.append(bias)
        temps.append(temp)
        
        oof_platt_probs[val_idx] = 1 / (1 + np.exp(-(logits[val_idx] - bias) / temp))
        
        # 2. Isotonic Fit
        iso_reg = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip')
        iso_reg.fit(logits[train_idx], y_train)
        oof_iso_probs[val_idx] = iso_reg.predict(logits[val_idx])

    # ECE Calculation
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

    platt_ece = calc_ece(oof_platt_probs, labels)
    iso_ece = calc_ece(oof_iso_probs, labels)

    print("\n" + "="*50)
    print("1. Out-of-Fold (OOF) Calibration Results")
    print("="*50)
    print(f"  Platt OOF ECE:    {platt_ece:.4f}")
    print(f"  Isotonic OOF ECE: {iso_ece:.4f}")
    
    mean_bias = np.mean(biases)
    mean_temp = np.mean(temps)
    
    print("\n" + "="*50)
    print("2. Conservative Margin Justification")
    print("="*50)
    
    # Let's check empirical precision at various logit thresholds using the actual OOF data
    thresholds_to_test = [-1.86, -1.77, -1.60, -1.50, -1.40]
    
    print(f"  {'Threshold':<10} | {'Count >= Thresh':<15} | {'Empirical Precision'}")
    print("-" * 55)
    
    best_thresh = None
    for t in thresholds_to_test:
        mask = logits >= t
        count = np.sum(mask)
        if count > 0:
            precision = np.mean(labels[mask])
            print(f"  {t:<10.2f} | {count:<15} | {precision:.2%}")
            # If precision is >= 85%, let's pick it as our very safe boundary
            if precision >= 0.85 and best_thresh is None:
                best_thresh = t
                
    # Update calibration.json with the robust OOF means and the safe threshold
    if best_thresh is None:
        best_thresh = -1.50
        
    calib_path = Path(__file__).parent.parent / "backend" / "core" / "calibration.json"
    
    calib_data = {
        "bias": float(mean_bias),
        "temperature": float(mean_temp),
        "sufficiency_threshold": float(best_thresh)
    }
    
    with open(calib_path, "w") as f:
        json.dump(calib_data, f, indent=2)
        
    print("\n✅ Saved robust OOF calibration to calibration.json")
    print(json.dumps(calib_data, indent=2))

if __name__ == "__main__":
    main()
