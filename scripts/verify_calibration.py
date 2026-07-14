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

try:
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import KFold
    from sklearn.isotonic import IsotonicRegression
    import matplotlib.pyplot as plt
except ImportError:
    print("Installing matplotlib and scikit-learn...")
    os.system(f"{sys.executable} -m pip install matplotlib scikit-learn numpy")
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import KFold
    from sklearn.isotonic import IsotonicRegression
    import matplotlib.pyplot as plt

DATASET_PATH = Path(__file__).parent / "labeled_dataset.json"

async def build_or_load_dataset():
    if DATASET_PATH.exists():
        print(f"Loading cached dataset from {DATASET_PATH}...")
        with open(DATASET_PATH, "r") as f:
            return json.load(f)
            
    print("Dataset not found. Please run build_labeled_set.py first.")
    return []

def plot_reliability_diagram(logits, labels, bias, temp, save_path="reliability_diagram.png"):
    probs_platt = 1 / (1 + np.exp(-(np.array(logits) - bias) / temp))
    
    iso_reg = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip')
    iso_reg.fit(logits, labels)
    probs_iso = iso_reg.predict(logits)
    
    bins = np.linspace(0, 1, 11)
    
    bucket_indices_p = np.digitize(probs_platt, bins) - 1
    bp_probs, bp_accs = [], []
    for i in range(10):
        mask = bucket_indices_p == i
        if np.sum(mask) > 0:
            bp_probs.append(np.mean(probs_platt[mask]))
            bp_accs.append(np.mean(np.array(labels)[mask]))
            
    bucket_indices_i = np.digitize(probs_iso, bins) - 1
    bi_probs, bi_accs = [], []
    for i in range(10):
        mask = bucket_indices_i == i
        if np.sum(mask) > 0:
            bi_probs.append(np.mean(probs_iso[mask]))
            bi_accs.append(np.mean(np.array(labels)[mask]))
            
    plt.figure(figsize=(10, 8))
    plt.plot([0, 1], [0, 1], 'k--', label="Perfect Calibration")
    plt.plot(bp_probs, bp_accs, 's-', color="#7F1D1D", label="Platt Scaling")
    plt.plot(bi_probs, bi_accs, 'o-', color="#1E3A8A", label="Isotonic Regression")
    plt.xlabel("Predicted Probability")
    plt.ylabel("Empirical Relevance Rate")
    plt.title("Reliability Diagram (Synthetic-LLM Data Only)")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(save_path)
    print(f"\n✅ Saved reliability diagram to {save_path}")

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

async def main():
    dataset = await build_or_load_dataset()
    if not dataset: return
    
    # TAG-AWARE SEPARATION
    synth = [d for d in dataset if d.get("source", "synthetic-llm") == "synthetic-llm"]
    cuad = [d for d in dataset if d.get("source") == "cuad"]
    
    print(f"Dataset summary: {len(synth)} synthetic-llm, {len(cuad)} cuad.")
    
    # Fit ONLY on synthetic data
    logits_synth = np.array([d["logit"] for d in synth])
    labels_synth = np.array([d["label"] for d in synth])
    
    X = logits_synth.reshape(-1, 1)
    clf = LogisticRegression(C=1.0, solver='lbfgs')
    clf.fit(X, labels_synth)
    w = clf.coef_[0][0]
    b_lr = clf.intercept_[0]
    final_temp = 1.0 / w if w > 0 else 1.0
    final_bias = -b_lr / w if w > 0 else 0.0
    
    iso_reg = IsotonicRegression(y_min=0, y_max=1, out_of_bounds='clip')
    iso_reg.fit(logits_synth, labels_synth)
    
    print("\n" + "="*50)
    print("1. Tag-Aware Calibration Comparison (ECE)")
    print("="*50)
    
    # 1. Evaluate synthetic-llm
    platt_probs_synth = 1 / (1 + np.exp(-(logits_synth - final_bias) / final_temp))
    iso_probs_synth = iso_reg.predict(logits_synth)
    
    print("  [Synthetic-LLM Source]")
    print(f"    Platt Scaling ECE:     {calc_ece(platt_probs_synth, labels_synth):.4f}")
    print(f"    Isotonic Reg ECE:      {calc_ece(iso_probs_synth, labels_synth):.4f}")
    
    # 2. Evaluate CUAD
    if len(cuad) > 0:
        logits_cuad = np.array([d["logit"] for d in cuad])
        labels_cuad = np.array([d["label"] for d in cuad])
        platt_probs_cuad = 1 / (1 + np.exp(-(logits_cuad - final_bias) / final_temp))
        iso_probs_cuad = iso_reg.predict(logits_cuad)
        
        print("\n  [CUAD Source (Out-of-Distribution)]")
        print(f"    Platt Scaling ECE:     {calc_ece(platt_probs_cuad, labels_cuad):.4f}")
        print(f"    Isotonic Reg ECE:      {calc_ece(iso_probs_cuad, labels_cuad):.4f}")

    print("\n" + "="*50)
    print("2. Spot-Check Platt [0.70 - 0.80) Bin False Positives (Synth-Only)")
    print("="*50)
    
    bins = np.linspace(0, 1, 11)
    bucket_indices = np.digitize(platt_probs_synth, bins) - 1
    bin_70_80_mask = bucket_indices == 7
    
    false_positives = []
    true_positives = []
    
    for idx, in_bin in enumerate(bin_70_80_mask):
        if in_bin:
            d = synth[idx]
            d['platt_prob'] = platt_probs_synth[idx]
            d['iso_prob'] = iso_probs_synth[idx]
            if d['label'] == 0:
                false_positives.append(d)
            else:
                true_positives.append(d)
                
    print(f"\n  Found {len(false_positives) + len(true_positives)} chunks in [0.70, 0.80) bin.")
    print(f"  False Positives (Labeled Irrelevant): {len(false_positives)}")
    
    for d in false_positives:
        print(f"\n🔹 Query: {d['query']}")
        print(f"   Logit: {d['logit']:+.2f} | Platt Prob: {d['platt_prob']:.2f} | Iso Prob: {d['iso_prob']:.2f}")
        print(f"   Chunk: {d['text'][:250]}...")
        
    print("\n" + "="*50)
    print("3. Threshold Pass-Rate Analysis")
    print("="*50)
    
    # Load actual current threshold
    calib_path = Path(__file__).parent.parent / "backend" / "core" / "calibration.json"
    with open(calib_path) as f:
        calib_data = json.load(f)
    thresh = calib_data.get("sufficiency_threshold", -1.86)
    
    pass_synth = np.sum(logits_synth >= thresh)
    pass_cuad = np.sum(logits_cuad >= thresh) if len(cuad) > 0 else 0
    
    print(f"  Current Threshold: {thresh}")
    print(f"  Synthetic-LLM Pass Rate: {pass_synth}/{len(synth)} ({(pass_synth/max(len(synth),1)):.1%})")
    if len(cuad) > 0:
        print(f"  CUAD Pass Rate:          {pass_cuad}/{len(cuad)} ({(pass_cuad/len(cuad)):.1%})")
        
    print("\n" + "="*50)
    print("4. Generating Reliability Diagram (Synth-Only)")
    print("="*50)
    save_path = Path(__file__).parent.parent / "docs" / "reliability_diagram.png"
    save_path.parent.mkdir(exist_ok=True)
    plot_reliability_diagram(logits_synth, labels_synth, final_bias, final_temp, save_path=str(save_path))

if __name__ == "__main__":
    asyncio.run(main())
