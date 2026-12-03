import plotly.graph_objects as go
import streamlit as st

from dashboard_app import data, ui


def render():
    dataset = st.session_state["dataset"]
    tx = st.session_state["filtered"]
    ui.page_header("Entities", "Account activity",
                   "Money flow and network reach per account. No personal details are loaded.")
    if tx.empty:
        ui.empty_state()
        return

    table = data.account_activity(tx, dataset.accounts, dataset.alert_accounts)
    table["type"] = table["type"].map({"I": "Individual", "O": "Organization"}).fillna(table["type"])
    only_alerted = st.toggle("Only accounts named in an alert")
    if only_alerted:
        table = table[table["in_alert"]]
    table = table.sort_values(["flagged", "counterparties"], ascending=False)

    with ui.card("reach", "Widest networks", "Top 15 accounts by counterparties; red marks alert members"):
        top = table.nlargest(15, "counterparties")
        figure = go.Figure(go.Bar(
            x=top["account"].astype(str), y=top["counterparties"],
            marker_color=[ui.ROSE if flag else ui.INDIGO for flag in top["in_alert"]],
            hovertemplate="Account %{x}<br>%{y} counterparties<extra></extra>"))
        figure.update_xaxes(type="category", title="Account")
        ui.chart(figure, height=280, key="reach")

    with ui.card("accounts", "All accounts", "Click a column heading to sort"):
        money = {name: st.column_config.NumberColumn(label, format="$%.0f")
                 for name, label in (("inflow", "Inflow"), ("outflow", "Outflow"))}
        st.dataframe(
            table[["account", "type", "in_alert", "flagged", "counterparties",
                   "received", "inflow", "sent", "outflow"]],
            width="stretch", hide_index=True, height=440, column_config={
                "account": st.column_config.NumberColumn("Account", format="%d"),
                "type": "Type", "in_alert": st.column_config.CheckboxColumn("In alert"),
                "flagged": "Flagged transfers", "counterparties": "Counterparties",
                "received": "Received", "sent": "Sent", **money,
            })
