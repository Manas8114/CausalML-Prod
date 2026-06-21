import pytest
from dagster import materialize
from causalml_prod.orchestration.pipeline import (
    fetch_data_from_feast,
    detect_covariate_drift,
    re_estimate_ate_if_no_drift
)

def test_pipeline_execution():
    # Execute pipeline assets directly using python function calls
    df = fetch_data_from_feast()
    assert len(df) > 0
    
    drift_output = detect_covariate_drift(df)
    drift_res = drift_output.value
    
    # Since it's split from the same stationary generator, there should be no drift
    assert not drift_res["drift_detected"]
    
    est_res = re_estimate_ate_if_no_drift(df, drift_res)
    assert est_res["status"] == "success"
    assert "ate" in est_res

def test_pipeline_materialization():
    # Test via dagster materialize to ensure asset definitions are correct
    result = materialize([fetch_data_from_feast, detect_covariate_drift, re_estimate_ate_if_no_drift])
    assert result.success
