# Production image for the AMLSim financial-crime analytics dashboard.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PORT=8501

WORKDIR /app

# Dependencies first, so code changes reuse this cached layer.
COPY requirements-dashboard.txt .
RUN pip install -r requirements-dashboard.txt

COPY .streamlit ./.streamlit
COPY AMLSim-master/dashboard.py .
COPY AMLSim-master/dashboard_app ./dashboard_app
COPY AMLSim-master/outputs/sample ./outputs/sample
COPY AMLSim-master/LICENSE .

RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import os, urllib.request; urllib.request.urlopen(f\"http://127.0.0.1:{os.environ['PORT']}/_stcore/health\", timeout=4)"

# Hosting platforms usually inject PORT; 8501 is the local default.
CMD ["sh", "-c", "exec streamlit run dashboard.py --server.port=${PORT} --server.address=0.0.0.0 --server.headless=true --browser.gatherUsageStats=false"]
