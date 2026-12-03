"""Smoke tests for the dashboard and the sample data it ships with."""
import sys
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

PROJECT = Path(__file__).resolve().parents[1] / "AMLSim-master"
SAMPLE = PROJECT / "outputs" / "sample"
sys.path.insert(0, str(PROJECT))

from dashboard_app import data  # noqa: E402


def read(name):
    return pd.read_csv(SAMPLE / name)


def run_app():
    return AppTest.from_file(str(PROJECT / "dashboard.py"), default_timeout=120).run()


def test_overview_renders_with_expected_totals():
    app = run_app()
    assert not app.exception
    assert not app.error
    metrics = {m.label: m.value for m in app.metric}
    assert metrics["Transactions"] == "121,457"
    assert metrics["Accounts"] == "1,446"
    assert metrics["SAR-flagged transfers"] == "65"


@pytest.mark.parametrize("view", ["overview", "alerts", "accounts", "explorer", "about"])
def test_every_view_renders(view):
    script = f"""
import sys
sys.path.insert(0, {str(PROJECT)!r})
import streamlit as st
from dashboard_app import data
from dashboard_app.views import {view}
st.session_state["dataset"] = data.load_dataset()
st.session_state["filtered"] = st.session_state["dataset"].transactions
{view}.render()
"""
    app = AppTest.from_string(script, default_timeout=120).run()
    assert not app.exception
    assert not app.error


def test_personal_details_are_not_loaded():
    columns = set(data.load_dataset().accounts.columns)
    assert not columns & {"ssn", "first_name", "last_name", "street_addr", "birth_date"}


def test_account_activity_balances():
    dataset = data.load_dataset()
    table = data.account_activity(dataset.transactions, dataset.accounts, dataset.alert_accounts)
    assert table["sent"].sum() == table["received"].sum() == len(dataset.transactions)
    assert table["inflow"].sum() == pytest.approx(table["outflow"].sum())


def test_transaction_ids_are_unique():
    assert read("transactions.csv")["tran_id"].is_unique


def test_transactions_reference_known_accounts():
    accounts = set(read("accounts.csv")["acct_id"])
    tx = read("transactions.csv")
    assert set(tx["orig_acct"]) <= accounts
    assert set(tx["bene_acct"]) <= accounts


def test_amounts_are_non_negative():
    assert (read("transactions.csv")["base_amt"] >= 0).all()
