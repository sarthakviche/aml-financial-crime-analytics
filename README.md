# AML Financial Crime Analytics

[![CI/CD](https://github.com/sarthakviche/aml-financial-crime-analytics/actions/workflows/ci-cd.yml/badge.svg)](https://github.com/sarthakviche/aml-financial-crime-analytics/actions/workflows/ci-cd.yml)

Anti-money-laundering analytics on synthetic bank transactions: a data science
study (five notebooks) and a Streamlit monitoring dashboard, built on the
[IBM AMLSim](https://github.com/IBM/AMLSim) simulator.

> All data is synthetic. Alerts and SAR flags are simulation outputs, not proof
> of real-world financial crime.

![AML overview dashboard](assets/dashboard/01_aml_overview.jpeg)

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
| `AMLSim-master/dashboard.py` | Streamlit dashboard |
| `AMLSim-master/` | Simulator source (Java and Python) and sample data |
| `outputs_notebook/` | Tables and figures produced by the notebooks |
| `tests/` | Dashboard and data-integrity tests |
| `Dockerfile` | Production image for the dashboard |
| `.github/workflows/ci-cd.yml` | CI/CD pipeline |

## Results

On 1,446 accounts and 121,457 transfers (73 labelled accounts), a random forest
reached ROC-AUC 0.865 in five-fold cross-validation. Reviewing the top 20% of
ranked accounts covered 74% of labelled accounts. These are retrospective results
on synthetic labels; see [the validation report](AMLSim_Project_Validation_Report.md).

## CI/CD pipeline

**Continuous integration (CI)** automatically builds and tests every change.
**Continuous delivery/deployment (CD)** automatically packages the tested code
and releases it.

```
push / pull request
  ├─ dashboard and data tests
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
[Apache 2.0](AMLSim-master/LICENSE). The dashboard, container setup, pipeline and
analysis notebooks are additions in this repository.
