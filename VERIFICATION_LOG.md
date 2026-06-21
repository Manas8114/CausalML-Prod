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
