import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any

from causalml_prod.identification.engine import IdentificationEngine
from causalml_prod.estimation.estimators import CausalForestEstimator

app = FastAPI(title="CausalML Prod Service")

global_estimator = None
global_adjustment_set = []

class IdentifyRequest(BaseModel):
    graph_gml: str

class EstimateRequest(BaseModel):
    data_path: str
    treatment: str
    outcome: str
    adjustment_set: List[str]

class PredictCateRequest(BaseModel):
    covariates: Dict[str, float]

@app.on_event("startup")
def startup_event():
    global global_estimator, global_adjustment_set
    try:
        df = pd.read_csv("data/synthetic/dataset_robust.csv")
        global_estimator = CausalForestEstimator()
        global_adjustment_set = ["Z"]
        global_estimator.fit(df, "T", "Y", global_adjustment_set)
    except Exception as e:
        print(f"Warning: Could not train startup estimator: {e}")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/identify")
def identify(req: IdentifyRequest):
    engine = IdentificationEngine()
    try:
        import tempfile
        import os
        fd, path = tempfile.mkstemp(suffix=".gml")
        with os.fdopen(fd, 'w') as f:
            f.write(req.graph_gml)
            
        res = engine.identify(path, "T", "Y")
        os.remove(path)
        
        if not res.identifiable:
            raise HTTPException(status_code=400, detail=res.blocking_reason)
            
        return {
            "treatment": "T",
            "outcome": "Y",
            "backdoor_variables": res.adjustment_set
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/estimate")
def estimate(req: EstimateRequest):
    from causalml_prod.estimation.estimators import LinearAdjustmentEstimator
    try:
        df = pd.read_csv(req.data_path)
        est = LinearAdjustmentEstimator()
        res = est.fit(df, req.treatment, req.outcome, req.adjustment_set)
        return {
            "ate": res.point_estimate,
            "ci_low": res.ci_low,
            "ci_high": res.ci_high,
            "method": res.method
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/predict_cate")
def predict_cate(req: PredictCateRequest):
    if global_estimator is None or not hasattr(global_estimator, "model"):
        raise HTTPException(status_code=503, detail="Model not loaded")
    try:
        df = pd.DataFrame([req.covariates])
        X_pred = df[global_adjustment_set]
        cate = global_estimator.model.effect(X_pred)[0]
        return {"cate": float(cate)}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
