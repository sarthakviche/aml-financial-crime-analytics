"""Loading, filtering and aggregation of the AMLSim sample tables."""
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parents[1] / "outputs" / "sample"


class DataError(RuntimeError):
    """Raised when a required data file cannot be used."""


@dataclass(frozen=True)
class Dataset:
    transactions: pd.DataFrame
    accounts: pd.DataFrame
    alert_transactions: pd.DataFrame
    alert_accounts: pd.DataFrame
    sar_accounts: pd.DataFrame


def _read(name, columns=None):
    path = DATA_DIR / name
    try:
        frame = pd.read_csv(path, usecols=columns, skip_blank_lines=True)
    except (OSError, ValueError) as error:
        raise DataError(f"Could not read {name}: {error}") from error
    if frame.empty:
        raise DataError(f"{name} is empty.")
    return frame


def _with_types(frame):
    frame["tran_timestamp"] = pd.to_datetime(frame["tran_timestamp"], utc=True).dt.tz_localize(None)
    frame["is_sar"] = frame["is_sar"].astype(str).str.lower().eq("true")
    return frame


@st.cache_data(show_spinner="Loading data…")
def load_dataset():
    return Dataset(
        transactions=_with_types(_read("transactions.csv")),
        # Only non-personal columns: names, addresses and ID numbers are never loaded.
        accounts=_read("accounts.csv", ["acct_id", "type", "acct_stat", "initial_deposit"]),
        alert_transactions=_with_types(_read("alert_transactions.csv")),
        alert_accounts=_read("alert_accounts.csv", ["alert_id", "alert_type", "acct_id", "is_sar"]),
        sar_accounts=_read("sar_accounts.csv"),
    )


def sidebar_filters(transactions):
    """Draw the global filters and return the matching transactions."""
    first = transactions["tran_timestamp"].min().date()
    last = transactions["tran_timestamp"].max().date()
    low = float(transactions["base_amt"].min())
    high = float(transactions["base_amt"].max())

    with st.sidebar:
        st.markdown("**Filters**")
        dates = st.date_input("Date range", value=(first, last), min_value=first, max_value=last)
        amounts = st.slider("Amount", low, high, (low, high), format="%.0f")

    mask = transactions["base_amt"].between(*amounts)
    if len(dates) == 2:
        start, end = pd.Timestamp(dates[0]), pd.Timestamp(dates[1]) + pd.Timedelta(days=1)
        mask &= (transactions["tran_timestamp"] >= start) & (transactions["tran_timestamp"] < end)
    return transactions[mask]


def weekly_activity(transactions):
    return (
        transactions.set_index("tran_timestamp")
        .resample("W")
        .agg({"tran_id": "count", "base_amt": "sum", "is_sar": "sum"})
        .rename(columns={"tran_id": "transactions", "base_amt": "value", "is_sar": "flagged"})
        .reset_index()
    )


def alert_summary(alert_transactions, alert_accounts):
    """One row per alert that has at least one transaction in the given frame."""
    activity = alert_transactions.groupby(["alert_id", "alert_type"], as_index=False).agg(
        transactions=("tran_id", "count"),
        value=("base_amt", "sum"),
        first_seen=("tran_timestamp", "min"),
        last_seen=("tran_timestamp", "max"),
    )
    members = alert_accounts.groupby("alert_id")["acct_id"].nunique().rename("accounts")
    return activity.join(members, on="alert_id").sort_values("value", ascending=False)


def account_activity(transactions, accounts, alert_accounts):
    """Per-account flow and counterparty statistics."""
    sent = transactions.groupby("orig_acct").agg(
        sent=("tran_id", "count"), outflow=("base_amt", "sum"),
        receivers=("bene_acct", "nunique"), flagged_sent=("is_sar", "sum"))
    received = transactions.groupby("bene_acct").agg(
        received=("tran_id", "count"), inflow=("base_amt", "sum"),
        senders=("orig_acct", "nunique"), flagged_received=("is_sar", "sum"))
    table = accounts.set_index("acct_id")[["type"]].join(sent).join(received)
    numbers = table.columns.drop("type")
    table[numbers] = table[numbers].fillna(0)
    table["counterparties"] = table["senders"] + table["receivers"]
    table["flagged"] = table["flagged_sent"] + table["flagged_received"]
    table["in_alert"] = table.index.isin(alert_accounts["acct_id"])
    counts = ["sent", "received", "senders", "receivers", "counterparties", "flagged"]
    table[counts] = table[counts].astype(int)
    return table.drop(columns=["flagged_sent", "flagged_received"]).rename_axis("account").reset_index()
