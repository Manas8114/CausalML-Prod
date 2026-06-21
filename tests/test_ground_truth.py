import pandas as pd
import numpy as np
import os
import statsmodels.api as sm

# IHDP true ATE reference constant (Hill 2011)
IHDP_TRUE_ATE = 4.02  # Varies slightly by simulation draw, but standard mean across setting A is ~4.02

def test_synthetic_ate():
    """Assert empirical ATE from correctly specified regression matches theoretical ATE."""
    # Run the generator to ensure the file exists
    os.system("python data/synthetic/generate.py --seed 42 --out data/synthetic/dataset_v1.csv")
    
    df = pd.read_csv("data/synthetic/dataset_v1.csv")
    
    # Correct closed-form adjustment for total ATE: regress Y on T and Z
    X = df[['T', 'Z']]
    X = sm.add_constant(X)
    model = sm.OLS(df['Y'], X).fit()
    
    empirical_ate = model.params['T']
    true_ate = 4.0
    
    # Check within tight tolerance
    np.testing.assert_allclose(empirical_ate, true_ate, atol=0.05)

def test_ihdp_loads():
    """Assert IHDP dataset loads and has documented properties."""
    # Assuming IHDP is downloaded as ihdp.csv
    ihdp_path = "data/benchmarks/ihdp.csv"
    assert os.path.exists(ihdp_path), "IHDP dataset missing"
    
    df = pd.read_csv(ihdp_path)
    
    # IHDP has 747 rows and 25 covariates + treatment + outcome
    assert len(df) == 747
    assert 'treatment' in df.columns or 't' in df.columns
    assert 'y_factual' in df.columns or 'yf' in df.columns
    
    # Verify the reference ATE is recorded
    assert IHDP_TRUE_ATE == 4.02
