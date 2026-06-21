from dagster import asset, Definitions, Output
from scipy.stats import ks_2samp
import pandas as pd

from causalml_prod.estimation.estimators import LinearAdjustmentEstimator

@asset
def fetch_data_from_feast() -> pd.DataFrame:
    df = pd.read_csv("data/synthetic/dataset_robust.csv")
    return df

@asset
def detect_covariate_drift(fetch_data_from_feast: pd.DataFrame):
    df = fetch_data_from_feast
    # Split into historical (first 80%) and current (last 20%)
    split_idx = int(len(df) * 0.8)
    hist = df.iloc[:split_idx]
    curr = df.iloc[split_idx:]
    
    drift_detected = False
    drift_metrics = {}
    
    for col in ["Z", "N"]:
        stat, pval = ks_2samp(hist[col], curr[col])
        drift_metrics[col] = {"p_value": float(pval)}
        if pval < 0.05:
            drift_detected = True
            
    return Output(
        value={"drift_detected": drift_detected, "metrics": drift_metrics},
        metadata={
            "drift_detected": str(drift_detected),
            "p_value_Z": float(drift_metrics["Z"]["p_value"])
        }
    )

@asset
def re_estimate_ate_if_no_drift(fetch_data_from_feast: pd.DataFrame, detect_covariate_drift: dict) -> dict:
    if detect_covariate_drift["drift_detected"]:
        return {"status": "skipped", "reason": "covariate drift detected"}
    
    est = LinearAdjustmentEstimator()
    res = est.fit(fetch_data_from_feast, "T", "Y", ["Z"])
    return {
        "status": "success",
        "ate": res.point_estimate
    }

defs = Definitions(
    assets=[fetch_data_from_feast, detect_covariate_drift, re_estimate_ate_if_no_drift]
)
