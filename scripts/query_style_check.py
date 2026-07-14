import json
import random
from pathlib import Path

DATASET_PATH = Path(__file__).parent / "labeled_dataset.json"

def main():
    with open(DATASET_PATH) as f:
        dataset = json.load(f)
        
    synth = [d for d in dataset if d.get("source", "synthetic-llm") == "synthetic-llm"]
    cuad = [d for d in dataset if d.get("source") == "cuad"]
    
    print("="*80)
    print("  QUERY STYLE COMPARISON")
    print("="*80)
    print("Comparing fact-seeking (synthetic) vs. generic-category (CUAD) queries.")
    print("This mismatch causes the reranker to under-score CUAD positives.")
    print("-" * 80)
    
    random.seed(42)
    sample_synth = random.sample(synth, 3)
    sample_cuad = random.sample(cuad, 3)
    
    print(f"\nSYNTHETIC-LLM STYLE (Targeted, Fact-Seeking)")
    print("-" * 80)
    for i, d in enumerate(sample_synth):
        print(f"{i+1}. {d['query']}")
        
    print(f"\nCUAD STYLE (Generic, Category-Level)")
    print("-" * 80)
    for i, d in enumerate(sample_cuad):
        print(f"{i+1}. {d['query']}")
        
    print("\n" + "="*80)
    print("WARNING FOR INDIAN KANOON LABELING:")
    print("Annotators must write specific, fact-seeking questions like the synthetic examples.")
    print("If they write generic questions like 'Is there an arbitration clause?',")
    print("the cross-encoder will fail to score the positive chunks highly.")
    print("="*80)

if __name__ == "__main__":
    main()
