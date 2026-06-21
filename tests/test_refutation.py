import os
import pytest
import pandas as pd
from dowhy import CausalModel
from causalml_prod.refutation.suite import RefutationSuite

def test_refutation_suite():
    # Generate robust synthetic dataset
    import sys
    import subprocess
    subprocess.check_call([sys.executable, "data/synthetic/generate.py", "--seed", "42", "--out", "data/synthetic/dataset_robust.csv"])
    
    df = pd.read_csv("data/synthetic/dataset_robust.csv")
    
    with open("tests/fixtures/confounder_dag.gml", "r") as f:
        graph_str = f.read()
        
    model = CausalModel(
        data=df,
        treatment="T",
        outcome="Y",
        graph=graph_str
    )
    
    identified_estimand = model.identify_effect(proceed_when_unidentifiable=True)
    estimate = model.estimate_effect(identified_estimand, method_name="backdoor.linear_regression")
    
    suite = RefutationSuite(model, identified_estimand, estimate)
    # We use fewer simulations if possible to speed up tests, but the suite defaults
    results = suite.run_all(random_seed=42)
    
    print("Refutation Results:", results)
    
    # All refuters should pass for a robust dataset
    assert results.get("placebo_treatment", False), "Placebo treatment refuter failed!"
    assert results.get("random_common_cause", False), "Random common cause refuter failed!"
    assert results.get("data_subset", False), "Data subset refuter failed!"
