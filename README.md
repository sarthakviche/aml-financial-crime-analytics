# AML Financial Crime Analytics

[![CI/CD](https://github.com/sarthakviche/aml-financial-crime-analytics/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/sarthakviche/aml-financial-crime-analytics/actions/workflows/ci-cd.yml)
[![Release](https://img.shields.io/github/v/release/sarthakviche/aml-financial-crime-analytics)](https://github.com/sarthakviche/aml-financial-crime-analytics/releases)
![Python](https://img.shields.io/badge/python-3.12-3776AB)
[![Licence](https://img.shields.io/badge/licence-Apache%202.0-blue)](LICENSE)

Anti-money-laundering analytics on synthetic bank transactions: a data science
study (five notebooks) and a Streamlit monitoring dashboard, built on the
[IBM AMLSim](https://github.com/IBM/AMLSim) simulator.

> All data is synthetic. Alerts and SAR flags are simulation outputs, not proof
> of real-world financial crime.

![Overview page of the version 2 dashboard](assets/screenshots/v2-overview.png)

## Live deployment

- **Vercel:** https://aml-financial-crime-analytics.vercel.app
- **Render:** [deploy from this repository](https://render.com/deploy?repo=https://github.com/sarthakviche/aml-financial-crime-analytics) using [render.yaml](render.yaml)

Both build the same `Dockerfile`. Vercel redeploys on every push to `main`;
the Render blueprint deploys only after the CI checks pass.

## Features

| Page | What it answers |
|---|---|
| **Overview** | How much activity is there, and how rare are flagged transfers? |
| **Alerts** | Which laundering patterns exist, and how did the money move? |
| **Accounts** | Which accounts have the widest networks and flagged activity? |
| **Explorer** | Which transfers involve an account? Export them as CSV. |
| **About** | Where the data comes from and what it cannot tell you |

![Alert review with money-flow graph](assets/screenshots/v2-alerts.png)

## Versions

| Version | Highlights |
|---|---|
| [v2.0.0](https://github.com/sarthakviche/aml-financial-crime-analytics/releases/tag/v2.0.0) | Redesigned multi-page interface, Inter typography, alert network graph, account view |
| [v1.0.0](https://github.com/sarthakviche/aml-financial-crime-analytics/releases/tag/v1.0.0) | Original single-page dashboard, Docker image, CI/CD |

| Version 1 | Version 2 |
|---|---|
| ![Version 1](assets/screenshots/v1-dashboard.png) | ![Version 2](assets/screenshots/v2-accounts.png) |

Run any version:

```bash
git checkout v1.0.0
docker compose up --build
```

Return to the latest with `git checkout main`. See the [changelog](CHANGELOG.md)
for details.

## Quick start

With Docker:

```bash
docker compose up --build
```

Without Docker (Python 3.12):

```bash
pip install -r requirements-dashboard.txt
streamlit run AMLSim-master/dashboard.py
```

Then open http://localhost:8501.

## SAS Viya Workbench

Open a workbench, open its terminal and run (the repository is private, so Git
needs your GitHub SSH key or token the first time):

```bash
git clone https://github.com/sarthakviche/aml-financial-crime-analytics.git
cd aml-financial-crime-analytics
bash workbench/run.sh
```

To update later: `git pull && bash workbench/run.sh`.

The workbench is a development environment: the dashboard runs only while the
workbench is running, and this is not public production hosting. Closing the
browser does not stop a workbench, so stop it from the Workbench home page.

## Repository layout

| Path | Contents |
|---|---|
| `01_…05_*.ipynb` | Business understanding, cleaning, EDA, modelling, dashboard guide |
| `AMLSim-master/dashboard.py`, `dashboard_app/` | Streamlit dashboard |
| `.streamlit/config.toml` | Theme and typography |
| `assets/` | Screenshots |
| `AMLSim-master/` | Simulator source (Java and Python) and sample data |
| `outputs_notebook/` | Tables and figures produced by the notebooks |
| `ml/` | MLflow feature engineering, training, tracking, and scoring |
| `tests/` | Dashboard, data-integrity, and MLflow pipeline tests |
| `Dockerfile` | Production image for the dashboard |
| `.github/workflows/ci-cd.yml` | CI/CD pipeline |

## Results

On 1,446 accounts and 121,457 transfers (73 labelled accounts), a random forest
reached ROC-AUC 0.865 in five-fold cross-validation. Reviewing the top 20% of
ranked accounts covered 74% of labelled accounts. These are retrospective results
on synthetic labels; see [the validation report](AMLSim_Project_Validation_Report.md).

## MLflow model tracking & versioning

Model experiments and registered versions are tracked with MLflow (`ml/train.py` and `ml/score.py`):

```bash
pip install -r requirements-ml.txt
python -m ml.train                 # Logs CV/queue metrics & registers model versions
python -m ml.score --top-k 15      # Scores accounts using the @champion model version
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

By default, tracking and the model registry use local `sqlite:///mlflow.db` and `mlartifacts/`. Set `MLFLOW_TRACKING_URI` (and optional `MLFLOW_TRACKING_USERNAME` / `MLFLOW_TRACKING_PASSWORD` secrets in GitHub) to point to a remote MLflow server (such as DagsHub).

## CI/CD pipeline

**Continuous integration (CI)** automatically builds and tests every change.
**Continuous delivery/deployment (CD)** automatically packages the tested code
and releases it.

```
push / pull request
  ├─ dashboard, data & MLflow tests
  ├─ MLflow train & model registry
  ├─ simulator tests (Java)          ─┐
  └─ simulator tests (Python)         ├─ all pass
                                      ▼
                 build Docker image → health-check it
                                      ▼  (main branch only)
                 publish to ghcr.io → trigger deployment
```

If any step fails, nothing after it runs, so a broken change is not released.

The image is published as `ghcr.io/sarthakviche/aml-financial-crime-analytics:latest`.
Deployment runs when the repository secret `DEPLOY_HOOK_URL` is set to the
deploy-hook URL of the hosting platform.

## Licence and attribution

The simulator is IBM AMLSim, licensed under
[Apache 2.0](LICENSE). The dashboard, container setup, pipeline and
analysis notebooks are additions in this repository.
