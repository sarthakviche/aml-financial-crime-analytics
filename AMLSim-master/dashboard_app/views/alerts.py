import streamlit as st

from dashboard_app import data, ui


def render():
    dataset = st.session_state["dataset"]
    tx = st.session_state["filtered"]
    ui.page_header("Investigation", "Alert review",
                   "Each alert groups the transfers that form one simulated laundering pattern.")
    alert_tx = dataset.alert_transactions
    alert_tx = alert_tx[alert_tx["tran_id"].isin(tx["tran_id"])]
    if alert_tx.empty:
        ui.empty_state()
        return

    summary = data.alert_summary(alert_tx, dataset.alert_accounts)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Alerts", f"{len(summary):,}", border=True)
    k2.metric("Accounts involved", f"{int(summary['accounts'].sum()):,}", border=True,
              help="All members of the listed alerts.")
    k3.metric("Alert transfers", f"{len(alert_tx):,}", border=True)
    k4.metric("Alert value", ui.money(alert_tx["base_amt"].sum()), border=True)

    with ui.card("queue", "Alert queue", "Sorted by value"):
        table = summary.assign(alert_type=ui.label_typology(summary["alert_type"]))
        st.dataframe(table, width="stretch", hide_index=True, column_config={
            "alert_id": st.column_config.NumberColumn("Alert", format="%d"),
            "alert_type": "Typology",
            "transactions": "Transfers",
            "value": st.column_config.ProgressColumn(
                "Value", format="$%.0f", min_value=0, max_value=float(table["value"].max())),
            "first_seen": st.column_config.DateColumn("First seen", format="DD MMM YYYY"),
            "last_seen": st.column_config.DateColumn("Last seen", format="DD MMM YYYY"),
            "accounts": "Accounts",
        })

    names = {row.alert_id: f"Alert {row.alert_id} · {ui.TYPOLOGY_LABELS.get(row.alert_type, row.alert_type)}"
             for row in summary.itertuples()}
    chosen = st.selectbox("Investigate an alert", list(names), format_func=names.get)
    selected = alert_tx[alert_tx["alert_id"] == chosen].sort_values("tran_timestamp")

    left, right = st.columns([3, 2])
    with left, ui.card("network", "Money flow", "Arrows point from sender to receiver"):
        ui.network(selected)
    with right, ui.card("transfers", "Transfers in this alert"):
        st.dataframe(
            selected[["tran_timestamp", "orig_acct", "bene_acct", "base_amt"]],
            width="stretch", hide_index=True, height=380, column_config={
                "tran_timestamp": st.column_config.DateColumn("Date", format="DD MMM YY"),
                "orig_acct": "From", "bene_acct": "To",
                "base_amt": st.column_config.NumberColumn("Amount", format="$%.2f"),
            })
