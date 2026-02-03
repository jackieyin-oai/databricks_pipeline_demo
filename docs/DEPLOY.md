# Demo deployment (Databricks bundle)

This repo includes a safe demo job DAG that writes synthetic Delta files to a Unity Catalog volume path.

## How the demo works
- Bundle resources live in `targets/demo.yml` under the `demo` target.
- The job DAG has three tasks with explicit dependencies:
  1) `extract` → writes raw synthetic data
  2) `train` → aggregates stats
  3) `score` → computes z-scores
- Notebook code lives under `pipelines/demo/` and is referenced by the job tasks.
- Outputs are Delta files only (no tables are created).

## Prereqs
- Databricks CLI is installed and authenticated.
- You can write to `/Volumes/finance/sandbox/forecast/demo/`.
- Existing cluster id is configured in `databricks.yml` (`demo_cluster_id`).

## One-time auth
```bash
databricks auth login --host "https://dbc-f95a7ad1-8e92.cloud.databricks.com" --profile openai
```

## Build wheel
```bash
python -m pip install build
python -m build --wheel
```

## Validate + deploy
```bash
databricks bundle validate -t demo
databricks bundle deploy -t demo
```

## Run the demo job
```bash
databricks bundle run -t demo demo_dag_job
```

## Outputs
- Raw data: `/Volumes/finance/sandbox/forecast/demo/raw/run_id=...`
- Model stats: `/Volumes/finance/sandbox/forecast/demo/model/run_id=...`
- Scores: `/Volumes/finance/sandbox/forecast/demo/scores/run_id=...`

## Onboarding a new pipeline
Keep each pipeline isolated by using its own `targets/*.yml` file and its own target in `databricks.yml`.

### 1) Add pipeline notebooks
Create your notebooks under a new folder, e.g. `pipelines/revenue/01_extract.py`, `pipelines/revenue/02_train.py`, `pipelines/revenue/03_score.py`.

### 2) Add a new job resource file
Create `targets/revenue.yml`:
```yaml
targets:
  revenue:
    mode: development
    workspace:
      host: https://dbc-f95a7ad1-8e92.cloud.databricks.com
    variables:
      revenue_base_path: "/Volumes/finance/sandbox/revenue/demo"
      revenue_cluster_id: "0127-002406-92ilioeo"
    resources:
      jobs:
        revenue_forecast_job:
          name: revenue-forecast-job
          tasks:
            - task_key: extract
              existing_cluster_id: ${var.revenue_cluster_id}
              notebook_task:
                notebook_path: ../pipelines/revenue/01_extract.py
                base_parameters:
                  base_path: ${var.revenue_base_path}
              libraries:
                - whl: ../dist/*.whl
            - task_key: train
              depends_on:
                - task_key: extract
              existing_cluster_id: ${var.revenue_cluster_id}
              notebook_task:
                notebook_path: ../pipelines/revenue/02_train.py
                base_parameters:
                  base_path: ${var.revenue_base_path}
              libraries:
                - whl: ../dist/*.whl
            - task_key: score
              depends_on:
                - task_key: train
              existing_cluster_id: ${var.revenue_cluster_id}
              notebook_task:
                notebook_path: ../pipelines/revenue/03_score.py
                base_parameters:
                  base_path: ${var.revenue_base_path}
              libraries:
                - whl: ../dist/*.whl
```

### 3) Declare variables (top-level) and add a target
Declare variables once at the top of `databricks.yml` (no defaults), then set values under a target:
```yaml
variables:
  revenue_base_path:
    description: Output path for revenue demo
  revenue_cluster_id:
    description: Cluster id for revenue demo

targets:
  revenue:
    mode: development
    workspace:
      host: https://dbc-f95a7ad1-8e92.cloud.databricks.com
    variables:
      revenue_base_path: "/Volumes/finance/sandbox/revenue/demo"
      revenue_cluster_id: "0127-002406-92ilioeo"
```

### 4) Build, deploy, run
```bash
python -m build --wheel
databricks bundle deploy -t revenue
databricks bundle run -t revenue revenue_forecast_job
```

### Optional: runtime variables instead of target variables
If you want zero config in `databricks.yml`, pass variables at runtime:
```bash
databricks bundle run -t demo demo_dag_job \
  --var demo_base_path=/Volumes/finance/sandbox/forecast/demo \
  --var demo_cluster_id=0127-002406-92ilioeo
```

## Optional cleanup
```python
# Databricks notebook or python REPL
for p in [
    "/Volumes/finance/sandbox/forecast/demo/raw",
    "/Volumes/finance/sandbox/forecast/demo/model",
    "/Volumes/finance/sandbox/forecast/demo/scores",
]:
    dbutils.fs.rm(p, True)
```
