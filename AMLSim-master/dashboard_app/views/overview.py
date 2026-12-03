import plotly.graph_objects as go
import streamlit as st

from dashboard_app import data, ui


def render():
    dataset = st.session_state["dataset"]
    tx = st.session_state["filtered"]
    ui.page_header("Monitoring", "Financial crime overview",
                   "Transaction activity and suspicious-activity signals from the AMLSim simulation.")
    if tx.empty:
        ui.empty_state()
        return

    weekly = data.weekly_activity(tx)
    flagged = int(tx["is_sar"].sum())
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Transactions", f"{len(tx):,}", border=True,
              chart_data=weekly["transactions"].tolist(), chart_type="area")
    k2.metric("Transaction value", ui.money(tx["base_amt"].sum()), border=True,
              chart_data=weekly["value"].tolist(), chart_type="area")
    k3.metric("SAR-flagged transfers", f"{flagged:,}", border=True,
              chart_data=weekly["flagged"].tolist(), chart_type="bar")
    k4.metric("Accounts", f"{len(dataset.accounts):,}", border=True,
              help="All accounts in the dataset; not affected by filters.", height="stretch")

    rate = f"about 1 in {len(tx) / flagged:,.0f}" if flagged else "none"
    st.info(f"**Flag rate:** {rate} of the selected transfers carry a SAR label "
            f"({flagged / len(tx):.3%}). Flags are simulation labels, not proof of crime.",
            icon=":material/insights:")

    with ui.card("volume", "Weekly transfer volume", "Number of transfers per week"):
        figure = go.Figure(go.Scatter(
            x=weekly["tran_timestamp"], y=weekly["transactions"], mode="lines",
            line=dict(color=ui.INDIGO, width=2.2), fill="tozeroy",
            fillcolor="rgba(79,70,229,.08)",
            hovertemplate="Week ending %{x|%d %b %Y}<br>%{y:,} transfers<extra></extra>"))
        ui.chart(figure, height=270, key="volume")

    left, right = st.columns([3, 2])
    with left, ui.card("flagged", "Flagged transfers over time", "SAR-labelled transfers per week"):
        figure = go.Figure(go.Bar(
            x=weekly["tran_timestamp"], y=weekly["flagged"], marker_color=ui.ROSE,
            hovertemplate="Week ending %{x|%d %b %Y}<br>%{y} flagged<extra></extra>"))
        ui.chart(figure, key="flagged")

    with right, ui.card("typology", "Flagged value by typology", "Laundering pattern behind each alert"):
        alert_tx = dataset.alert_transactions
        alert_tx = alert_tx[alert_tx["tran_id"].isin(tx["tran_id"])]
        if alert_tx.empty:
            st.caption("No alert transfers in this selection.")
        else:
            totals = alert_tx.groupby("alert_type")["base_amt"].sum().sort_values()
            figure = go.Figure(go.Bar(
                x=totals.values, y=ui.label_typology(totals.index.to_series()), orientation="h",
                marker_color=ui.INDIGO, text=[ui.money(v) for v in totals.values],
                textposition="auto", hovertemplate="%{y}: %{x:$,.2f}<extra></extra>"))
            figure.update_xaxes(visible=False)
            ui.chart(figure, key="typology")

    with ui.card("amounts", "Amount profile: flagged vs. other transfers",
                 "Share of each group by amount, so the rare flagged group stays visible"):
        figure = go.Figure()
        for flag, name, colour in ((False, "Not flagged", ui.SLATE), (True, "SAR-flagged", ui.ROSE)):
            values = tx.loc[tx["is_sar"] == flag, "base_amt"]
            if not values.empty:
                figure.add_trace(go.Histogram(
                    x=values, name=name, marker_color=colour, opacity=0.75,
                    histnorm="percent", xbins=dict(start=0, end=1000, size=50),
                    hovertemplate="$%{x}<br>%{y:.1f}% of group<extra></extra>"))
        figure.update_layout(barmode="overlay")
        figure.update_xaxes(tickprefix="$")
        figure.update_yaxes(ticksuffix="%")
        ui.chart(figure, height=280, key="amounts")
