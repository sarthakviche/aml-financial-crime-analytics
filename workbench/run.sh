#!/usr/bin/env bash
# Set up and start the dashboard inside SAS Viya Workbench (or any Linux shell).
# Usage, from the repository root:  bash workbench/run.sh
set -euo pipefail
cd "$(dirname "$0")/.."

PORT="${PORT:-8501}"

[ -x .venv/bin/python ] || python3 -m venv .venv
# Prefer the tested versions; fall back if this Python cannot install them.
.venv/bin/python -m pip install -q -r requirements-dashboard.txt ||
  .venv/bin/python -m pip install -q streamlit plotly pandas

echo "Starting the dashboard on port $PORT (Ctrl+C to stop)."
exec .venv/bin/python -m streamlit run AMLSim-master/dashboard.py \
  --server.port="$PORT" --server.headless=true --browser.gatherUsageStats=false
