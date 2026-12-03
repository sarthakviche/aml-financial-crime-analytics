import streamlit as st

from dashboard_app import ui

ROW_LIMIT = 1000


def render():
    tx = st.session_state["filtered"]
    ui.page_header("Data", "Transaction explorer",
                   "Search transfers by account and export exactly what you see.")
    left, right = st.columns([2, 1], vertical_alignment="bottom")
    account = left.text_input("Account ID", placeholder="e.g. 9")
    flagged_only = right.toggle("SAR-flagged only")

    if account.strip():
        if not account.strip().isdigit():
            st.warning("Account IDs are whole numbers.")
            return
        number = int(account)
        tx = tx[(tx["orig_acct"] == number) | (tx["bene_acct"] == number)]
    if flagged_only:
        tx = tx[tx["is_sar"]]
    if tx.empty:
        ui.empty_state()
        return

    st.caption(f"{len(tx):,} matching transfers · showing up to {ROW_LIMIT:,}")
    shown = tx.head(ROW_LIMIT).assign(alert_id=lambda f: f["alert_id"].where(f["alert_id"] >= 0).astype("Int64"))
    st.dataframe(shown, width="stretch", hide_index=True, height=520, column_config={
        "tran_id": st.column_config.NumberColumn("ID", format="%d"),
        "orig_acct": "From", "bene_acct": "To", "tx_type": "Type",
        "base_amt": st.column_config.NumberColumn("Amount", format="$%.2f"),
        "tran_timestamp": st.column_config.DateColumn("Date", format="DD MMM YYYY"),
        "is_sar": st.column_config.CheckboxColumn("SAR"), "alert_id": "Alert",
    })
    st.download_button("Download CSV", data=lambda: tx.to_csv(index=False).encode("utf-8"),
                       file_name="filtered_transactions.csv", mime="text/csv",
                       type="primary", icon=":material/download:")
