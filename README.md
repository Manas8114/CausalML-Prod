# CausalML-Prod

[30-second summary — what it does, one sentence on why it's not a notebook]

## Architecture
[diagram]

## What's real vs. what's library
Identification, estimation, and refutation algorithms are provided by DoWhy 
(vX.Y) and EconML (vX.Y) — cited, versions pinned in pyproject.toml. 
The E-value sensitivity calculation is hand-implemented (VanderWeele & Ding, 2017).
This project's engineering contribution is: orchestration (Dagster), 
point-in-time-correct feature serving (Feast), drift detection for causal 
assumptions, the API layer, and the business-translation layer connecting 
statistical uncertainty to dollar-denominated risk.

## Validated results
[paste results/estimator_validation.csv as a table]

## Known limitations
[be specific — list what was explicitly NOT load-tested or NOT implemented, 
e.g. front-door identification implemented but not tested under 
high-dimensional mediators; drift sensor uses PSI only, not tested against 
more sophisticated drift metrics]

## Demo
[GIF: DAG editor → API → report]

## Quickstart
docker compose up
