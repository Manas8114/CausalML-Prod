import os
import pytest
import pandas as pd
from causalml_prod.sensitivity.evalue import evalue_continuous, evalue_ci
from causalml_prod.estimation.estimators import LinearAdjustmentEstimator
from causalml_prod.sensitivity.refuter_sweep import run_refuter_sweep

def get_ate_and_evalue(df):
    est = LinearAdjustmentEstimator()
    res = est.fit(df, "T", "Y", ["Z"])
    
    e_val_pe = evalue_continuous(res.point_estimate, df["Y"].std())
    e_val_ci = evalue_ci(res.point_estimate, res.ci_low, res.ci_high, is_rr=False, sd_y=df["Y"].std())
    
    return res.point_estimate, e_val_pe, e_val_ci

def test_sensitivity():
    import sys
    import subprocess
    subprocess.check_call([sys.executable, "data/synthetic/generate.py", "--seed", "42", "--out", "data/synthetic/dataset_robust.csv"])
    subprocess.check_call([sys.executable, "data/synthetic/generate.py", "--seed", "42", "--inject-unobserved-confounder", "--out", "data/synthetic/dataset_fragile.csv"])
    
    df_robust = pd.read_csv("data/synthetic/dataset_robust.csv")
    df_fragile = pd.read_csv("data/synthetic/dataset_fragile.csv")
    
    pe_rob, e_pe_rob, e_ci_rob = get_ate_and_evalue(df_robust)
    pe_frag, e_pe_frag, e_ci_frag = get_ate_and_evalue(df_fragile)
    
    print(f"\nRobust: PE={pe_rob:.3f}, E(PE)={e_pe_rob:.3f}, E(CI)={e_ci_rob:.3f}")
    print(f"Fragile: PE={pe_frag:.3f}, E(PE)={e_pe_frag:.3f}, E(CI)={e_ci_frag:.3f}")
    
    # Assert directional logic:
    # Fragile dataset has an injected confounder that biases the effect towards 0.
    # Therefore, the point estimate should be smaller, and E-value should be lower.
    assert e_pe_frag < e_pe_rob, "Fragile estimate should have a lower E-value than the robust estimate"
    assert e_pe_frag < 3.0, "Fragile E-value should be very low, indicating high fragility"
    assert e_pe_rob > 5.0, "Robust E-value should be high, indicating robustness"
    
    # Test refuter sweep
    graph_path = "tests/fixtures/confounder_dag.gml"
    with open(graph_path, 'r') as f:
        graph_str = f.read()
        
    sweep_df = run_refuter_sweep(df_robust, graph_str, "T", "Y", [0.1, 0.5])
    assert len(sweep_df) == 2
    assert "refuted_estimate" in sweep_df.columns
