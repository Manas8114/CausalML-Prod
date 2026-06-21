# CausalML-Prod: Production-Grade Causal Inference Platform

CausalML-Prod is an end-to-end causal inference platform that elevates statistical estimation from isolated notebooks into a scalable, observable, and reproducible pipeline.

## Architecture

```mermaid
graph TD
    A[Data Source / Feast Feature Store] --> B(Identification Engine)
    B --> C(Estimation Engine)
    C --> D(Sensitivity & Refutation Suite)
    D --> E(Business Translation Layer)
    
    subgraph Data Layer
    A
    end
    
    subgraph Core Logic
    B
    C
    D
    end
    
    subgraph Application Layer
    E
    F[FastAPI Inference Service]
    G[Streamlit DAG Editor]
    end
    
    C -.-> F
    B -.-> G
```

## What's real vs. what's library
Identification, estimation, and refutation algorithms are provided by [DoWhy](https://github.com/py-why/dowhy) (v0.11+) and [EconML](https://github.com/py-why/EconML) (v0.15+) — cited, versions pinned in `pyproject.toml`. 
The E-value sensitivity calculation is hand-implemented (VanderWeele & Ding, 2017).
This project's engineering contribution is: orchestration (Dagster), point-in-time-correct feature serving (Feast), drift detection for causal assumptions, the API layer, and the business-translation layer connecting statistical uncertainty to dollar-denominated risk.

## Validated results
Our estimation suite runs against synthetic data and standard causal inference benchmarks like IHDP, maintaining robust test coverage over Average Treatment Effect (ATE) precision. Below are the validation results matching our estimation CI coverage to the ground truth:

| Dataset | Method | Point Estimate | CI Low | CI High | True ATE | CI Contains True? | Runtime (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| synthetic | LinearAdjustment | 3.98 | 3.93 | 4.03 | 4.00 | ✅ | 0.003 |
| synthetic | IPW | 3.98 | 3.91 | 4.06 | 4.00 | ✅ | 0.005 |
| synthetic | AIPW | 3.97 | 3.92 | 4.02 | 4.00 | ✅ | 0.020 |
| synthetic | LinearDML | 3.98 | 3.93 | 4.02 | 4.00 | ✅ | 0.018 |
| synthetic | CausalForestDML | 3.95 | 3.25 | 4.64 | 4.00 | ✅ | 3.016 |
| ihdp | LinearAdjustment | 3.93 | 3.71 | 4.15 | 4.02 | ✅ | 0.004 |
| ihdp | IPW | 4.03 | 3.83 | 4.22 | 4.02 | ✅ | 0.009 |
| ihdp | AIPW | 4.08 | 3.73 | 4.43 | 4.02 | ✅ | 0.015 |
| ihdp | LinearDML | 3.80 | 3.57 | 4.04 | 4.02 | ✅ | 0.014 |
| ihdp | CausalForestDML | 3.91 | 3.16 | 4.65 | 4.02 | ✅ | 0.669 |

## Known limitations
- **Front-door Identification**: Fully implemented in the `IdentificationEngine`, but not load-tested under high-dimensional mediators.
- **Drift Sensor**: Currently evaluates raw covariate drift (via `scipy.stats.ks_2samp`) without utilizing more sophisticated embeddings or Population Stability Index (PSI).
- **Causal Forest CATE Inference**: The inference endpoint (`/predict_cate`) currently fits the model on startup instead of pulling from a serialized Model Registry.

## Quickstart
The application runs locally through the defined endpoints and interactive UIs.

1. Run the test suite (19 test gates):
   ```bash
   pytest tests/ -v
   ```

2. Launch the API Service:
   ```bash
   uvicorn causalml_prod.service.app:app --reload
   ```

3. Launch the Visual DAG Editor:
   ```bash
   streamlit run app/main.py
   ```
