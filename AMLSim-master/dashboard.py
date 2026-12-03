"""AMLSim financial-crime monitoring dashboard (entry point)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

from dashboard_app import __version__, data, ui
from dashboard_app.views import about, accounts, alerts, explorer, overview

st.set_page_config(
    page_title="AML Monitor · Financial Crime Analytics",
    page_icon=":material/shield:",
    layout="wide",
    initial_sidebar_state="expanded",
)
ui.inject_styles()

try:
    dataset = data.load_dataset()
except data.DataError as error:
    st.error(str(error))
    st.stop()

page = st.navigation(
    {
        "Monitor": [
            st.Page(overview.render, title="Overview", icon=":material/space_dashboard:",
                    default=True),
            st.Page(alerts.render, title="Alerts", icon=":material/notifications_active:",
                    url_path="alerts"),
            st.Page(accounts.render, title="Accounts", icon=":material/account_balance:",
                    url_path="accounts"),
        ],
        "Data": [
            st.Page(explorer.render, title="Explorer", icon=":material/table_rows:",
                    url_path="explorer"),
            st.Page(about.render, title="About", icon=":material/info:", url_path="about"),
        ],
    }
)

st.session_state["filtered"] = data.sidebar_filters(dataset.transactions)
st.session_state["dataset"] = dataset
st.sidebar.caption(f"Version {__version__} · Synthetic data")

page.run()
