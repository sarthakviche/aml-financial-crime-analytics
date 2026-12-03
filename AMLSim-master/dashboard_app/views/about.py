import streamlit as st

from dashboard_app import __version__, ui


def render():
    dataset = st.session_state["dataset"]
    ui.page_header("Reference", "About this dashboard", f"Version {__version__}")
    members = dataset.alert_accounts["acct_id"].nunique()
    reported = dataset.sar_accounts["ACCOUNT_ID"].nunique()
    with ui.card("data", "Data"):
        st.markdown(
            "- Synthetic transactions from the "
            "[IBM AMLSim](https://github.com/IBM/AMLSim) simulator; no real customers.\n"
            f"- {len(dataset.transactions):,} transfers across {len(dataset.accounts):,} accounts.\n"
            f"- Known gap: the alert file names {members} accounts, the SAR account file {reported}.")
    with ui.card("terms", "Terms"):
        st.markdown(
            "- **SAR**: suspicious activity report.\n"
            "- **Fan-in**: many accounts send to one.\n"
            "- **Fan-out**: one account sends to many.\n"
            "- **Cycle**: money returns to where it started.")
    st.warning("For education only. Alerts and SAR flags are simulation outputs, "
               "not evidence of real wrongdoing.", icon=":material/gavel:")
