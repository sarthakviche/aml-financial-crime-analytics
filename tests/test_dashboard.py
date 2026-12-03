"""Smoke tests for the dashboard and the sample data it ships with."""
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

PROJECT = Path(__file__).resolve().parents[1] / "AMLSim-master"
SAMPLE = PROJECT / "outputs" / "sample"


def read(name):
    return pd.read_csv(SAMPLE / name)


def test_dashboard_renders_without_errors():
    app = AppTest.from_file(str(PROJECT / "dashboard.py"), default_timeout=120).run()
    assert not app.exception
    assert not app.error
    metrics = {m.label: m.value for m in app.metric}
    assert metrics["📊 Total Transactions"] == "121,457"
    assert metrics["🏦 Total Accounts"] == "1,446"
    assert metrics["🚨 SAR-Flagged Transactions"] == "65"


def test_transaction_ids_are_unique():
    assert read("transactions.csv")["tran_id"].is_unique


def test_transactions_reference_known_accounts():
    accounts = set(read("accounts.csv")["acct_id"])
    tx = read("transactions.csv")
    assert set(tx["orig_acct"]) <= accounts
    assert set(tx["bene_acct"]) <= accounts


def test_amounts_are_non_negative():
    assert (read("transactions.csv")["base_amt"] >= 0).all()
