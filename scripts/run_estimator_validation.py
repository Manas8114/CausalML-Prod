import argparse
import pandas as pd
import os
from causalml_prod.estimation import (
    LinearAdjustmentEstimator,
    IPWEstimator,
    AIPWEstimator,
    DMLEstimator,
    CausalForestEstimator
)

def run_validation(dataset_path: str, true_ate: float):
    df = pd.read_csv(dataset_path)
    
    if "synthetic" in dataset_path:
        treatment = "T"
        outcome = "Y"
        adjustment_set = ["Z"]
        dataset_name = "synthetic"
    else:
        treatment = "treatment"
        outcome = "y_factual"
        adjustment_set = [f"x{i}" for i in range(1, 26)]
        dataset_name = "ihdp"
        
    estimators = [
        LinearAdjustmentEstimator(),
        IPWEstimator(),
        AIPWEstimator(),
        DMLEstimator(),
        CausalForestEstimator()
    ]
    
    results = []
    for est in estimators:
        try:
            res = est.fit(df, treatment, outcome, adjustment_set)
            ci_contains_true = res.ci_low <= true_ate <= res.ci_high
            results.append({
                "dataset": dataset_name,
                "method": res.method,
                "point_estimate": res.point_estimate,
                "ci_low": res.ci_low,
                "ci_high": res.ci_high,
                "true_ate": true_ate,
                "ci_contains_true": ci_contains_true,
                "runtime_seconds": res.runtime_seconds
            })
            print(f"[{dataset_name}] {res.method}: PE={res.point_estimate:.3f} CI=[{res.ci_low:.3f}, {res.ci_high:.3f}] Contains={ci_contains_true}")
        except Exception as e:
            print(f"[{dataset_name}] {est.__class__.__name__} failed: {e}")
            
    out_df = pd.DataFrame(results)
    
    out_path = "results/estimator_validation.csv"
    if os.path.exists(out_path):
        existing_df = pd.read_csv(out_path)
        # Remove old rows for this dataset
        existing_df = existing_df[existing_df["dataset"] != dataset_name]
        out_df = pd.concat([existing_df, out_df], ignore_index=True)
        
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    out_df.to_csv(out_path, index=False)
    print(f"Saved results to {out_path}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=str, required=True)
    parser.add_argument("--true-ate", type=float, required=True)
    args = parser.parse_args()
    
    run_validation(args.dataset, args.true_ate)
