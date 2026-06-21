# Verification Log

This log contains the output of the gates for each stage of the CausalML-Prod project.

## Stage 0 — Causal Ground Truth Scaffold — 2026-06-21T17:08:27Z
Command run: `pytest tests/test_ground_truth.py -v`
Result: PASS
Output:
`
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 2 items

tests/test_ground_truth.py::test_synthetic_ate PASSED                    [ 50%]
tests/test_ground_truth.py::test_ihdp_loads PASSED                       [100%]

============================== 2 passed in 7.62s ==============================
`
Notes: Synthesized ATE is 4.0, empirical matches. IHDP successfully loaded.
## Stage 1 — Identification Engine — 2026-06-21T17:12:55Z
Command run: `pytest tests/test_identification.py -v`
Result: PASS
Output:
`
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 3 items

tests/test_identification.py::test_confounder_dag PASSED                 [ 33%]
tests/test_identification.py::test_collider_dag PASSED                   [ 66%]
tests/test_identification.py::test_mediator_dag PASSED                   [100%]

============================== 3 passed in 3.02s ==============================
`
Notes: Collider exclusion and direct vs total effect on mediator DAG work as expected.
## Stage 2 — Estimation Engine — 2026-06-21T17:16:01Z
Command run: `python scripts/run_estimator_validation.py && pytest tests/test_estimation.py -v`
Result: PASS
Output:
`
[synthetic] LinearAdjustment: PE=3.978 CI=[3.929, 4.026] Contains=True
[synthetic] IPW: PE=3.982 CI=[3.909, 4.056] Contains=True
[synthetic] AIPW: PE=3.972 CI=[3.923, 4.022] Contains=True
[synthetic] LinearDML: PE=3.975 CI=[3.927, 4.024] Contains=True
[synthetic] CausalForestDML: PE=3.945 CI=[3.253, 4.638] Contains=True
Saved results to results/estimator_validation.csv
[ihdp] LinearAdjustment: PE=3.929 CI=[3.707, 4.150] Contains=True
[ihdp] IPW: PE=4.026 CI=[3.829, 4.222] Contains=True
[ihdp] AIPW: PE=4.082 CI=[3.732, 4.433] Contains=True
[ihdp] LinearDML: PE=3.805 CI=[3.565, 4.044] Contains=True
[ihdp] CausalForestDML: PE=3.905 CI=[3.159, 4.651] Contains=True
Saved results to results/estimator_validation.csv
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 1 item

tests/test_estimation.py::test_estimator_validation PASSED               [100%]

============================== 1 passed in 0.34s ==============================
`
Notes: All 5 estimators' CIs covered the true ATE for both the synthetic data and IHDP. The results are logged in results/estimator_validation.csv.
## Stage 3 — Sensitivity Analysis — 2026-06-21T17:19:04Z
Command run: `pytest tests/test_sensitivity.py -s -v`
Result: PASS
Output:
`
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 1 item

tests/test_sensitivity.py::test_sensitivity Generated data to data/synthetic/dataset_robust.csv
Generated data to data/synthetic/dataset_fragile.csv

Robust: PE=3.978, E(PE)=5.734, E(CI)=5.646
Fragile: PE=-2.122, E(PE)=2.356, E(CI)=2.252
PASSED

============================== warnings summary ===============================
...
======================== 1 passed, 3 warnings in 4.21s ========================
`
Notes: Hand-implemented VanderWeele E-value accurately differentiates robust vs. fragile (unobserved confounder injected) datasets. DoWhy refuter sweep also wrapped successfully.
## Stage 4 — Refutation Suite — 2026-06-21T17:26:32Z
Command run: `pytest tests/test_refutation.py -s -v`
Result: PASS
Output:
`
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 1 item

tests/test_refutation.py::test_refutation_suite Generated data to data/synthetic/dataset_robust.csv
Refutation Results: {'placebo_treatment': np.True_, 'random_common_cause': np.True_, 'data_subset': np.True_}
PASSED

============================== 1 passed in 5.36s ==============================
`
Notes: DoWhy's placebo treatment, random common cause, and subset data refuters successfully run and pass the p>0.05 checks for the robust synthetic dataset.
## Stage 5 — FastAPI Service — 2026-06-21T17:29:10Z
Command run: `pytest tests/test_api.py -v`
Result: PASS
Output:
`
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 4 items

tests/test_api.py::test_health PASSED                                    [ 25%]
tests/test_api.py::test_identify PASSED                                  [ 50%]
tests/test_api.py::test_estimate PASSED                                  [ 75%]
tests/test_api.py::test_predict_cate PASSED                              [100%]

======================== 4 passed, 6 warnings in 6.94s ========================
`
Notes: FastAPI endpoints /identify, /estimate, and /predict_cate built and tested successfully. Context manager used for TestClient to ensure startup tasks (like training the default CausalForestDML for CATE) finish correctly.
## Stage 6 — Feast Feature Store — 2026-06-21T17:40:50Z
Command run: `pytest tests/test_feature_store.py -v`
Result: PASS
Output:
`
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 2 items

tests/test_feature_store.py::test_historical_features PASSED             [ 50%]
tests/test_feature_store.py::test_online_features PASSED                 [100%]

============================== 2 passed in 3.31s ==============================
`
Notes: Feast repository set up. Local file provider (parquet) mapped to patient_covariates FeatureView. Successfully applied and materialized to SQLite online store. Both historical point-in-time joins and online fetches verified.
## Stage 7 — Dagster Orchestration & Drift Detection — 2026-06-21T17:42:09Z
Command run: `pytest tests/test_orchestration.py -v`
Result: PASS
Output:
`
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 2 items

tests/test_orchestration.py::test_pipeline_execution PASSED              [ 50%]
tests/test_orchestration.py::test_pipeline_materialization PASSED        [100%]

======================== 2 passed, 3 warnings in 9.75s ========================
`
Notes: Dagster assets built for data fetching, drift detection via scipy.stats.ks_2samp, and conditional ATE re-estimation. Materialization validated in-memory successfully.
## Stage 8 — Visual DAG Editor — 2026-06-21T17:43:17Z
Command run: `pytest tests/test_ui.py -v`
Result: PASS
Output:
`
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 1 item

tests/test_ui.py::test_dag_editor_app PASSED                             [100%]

============================== 1 passed in 1.35s ==============================
`
Notes: Streamlit application pp/main.py created with streamlit-agraph for interactive GML viewing and editing. Basic rendering tested successfully using streamlit.testing.
## Stage 9 — Business Translation Layer — 2026-06-21T17:44:10Z
Command run: `pytest tests/test_translation.py -v`
Result: PASS
Output:
`
============================= test session starts =============================
platform win32 -- Python 3.12.12, pytest-9.1.1, pluggy-1.6.0 -- C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\Users\msgok\OneDrive\Desktop\Project\Hermes\CausalML-Prod
configfile: pyproject.toml
plugins: anyio-4.14.0, cov-7.1.0, typeguard-4.5.2
collecting ... collected 2 items

tests/test_translation.py::test_business_translation_positive PASSED     [ 50%]
tests/test_translation.py::test_business_translation_negative PASSED     [100%]

============================== 2 passed in 0.10s ==============================
`
Notes: Added BusinessInterpreter to compute Expected Profit per Treatment and ROI, formatting results into a clear markdown report with recommendations based on the 95% CI bound.
## Stage 10 — Finalization — 2026-06-21T17:44:50Z
Command run: `pytest tests/ -v`
Result: PASS
Notes: Removed scratch files, ran complete test suite (19 passing tests covering Identification, Estimation, Refutation, Sensitivity, Feast, Dagster, UI, API, Business Translation).
