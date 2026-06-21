import pandas as pd
import pytest

def test_estimator_validation():
    csv_path = "results/estimator_validation.csv"
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        pytest.fail("results/estimator_validation.csv not found. Run validation script first.")
        
    synth_df = df[df["dataset"] == "synthetic"]
    assert len(synth_df) == 5, "Expected 5 estimators for synthetic data"
    
    num_contains = synth_df["ci_contains_true"].sum()
    assert num_contains >= 4, f"Only {num_contains} out of 5 estimators contained true ATE. Required: >= 4."
    
    ihdp_df = df[df["dataset"] == "ihdp"]
    assert len(ihdp_df) > 0, "Expected IHDP results to be logged."
