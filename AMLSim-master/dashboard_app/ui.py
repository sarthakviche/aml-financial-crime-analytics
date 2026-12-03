"""Shared visual language: styles, headers, charts and formatting."""
from html import escape

import plotly.graph_objects as go
import streamlit as st

INDIGO = "#4F46E5"
ROSE = "#E11D48"
SLATE = "#94A3B8"
INK = "#111827"
GRID = "#EEF0F4"
FONT = "Inter, -apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', sans-serif"
TYPOLOGY_LABELS = {"fan_in": "Fan-in", "fan_out": "Fan-out", "cycle": "Cycle"}

_STYLES = """
<style>
  .stApp { -webkit-font-smoothing: antialiased; font-feature-settings: "cv11", "ss01"; }
  .block-container { max-width: 1320px; padding-top: 3.5rem; padding-bottom: 3rem; }
  h1, h2, h3 { letter-spacing: -0.022em; }
  .page-eyebrow { color: #4F46E5; font-size: .75rem; font-weight: 600;
                  letter-spacing: .09em; text-transform: uppercase; }
  .page-title { color: #111827; font-size: 1.9rem; font-weight: 700;
                letter-spacing: -0.03em; line-height: 1.2; margin: .15rem 0 .3rem; }
  .page-lead { color: #6B7280; font-size: .98rem; margin-bottom: .6rem; }
  [data-testid="stMetric"] { background: #FFF; box-shadow: 0 1px 2px rgba(16,24,40,.05); }
  [data-testid="stMetricValue"] { font-weight: 650; letter-spacing: -0.025em;
                                  font-variant-numeric: tabular-nums; }
  div[class*="st-key-card"] { background: #FFF; box-shadow: 0 1px 2px rgba(16,24,40,.05); }
</style>
"""


def inject_styles():
    st.html(_STYLES)


def page_header(eyebrow, title, lead):
    st.html(
        f'<div class="page-eyebrow">{escape(eyebrow)}</div>'
        f'<div class="page-title">{escape(title)}</div>'
        f'<div class="page-lead">{escape(lead)}</div>'
    )


def card(key, title, caption=None):
    box = st.container(border=True, key=f"card-{key}")
    box.markdown(f"**{title}**")
    if caption:
        box.caption(caption)
    return box


def money(value):
    for limit, suffix in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if abs(value) >= limit:
            return f"${value / limit:,.2f}{suffix}"
    return f"${value:,.2f}"


def label_typology(series):
    return series.map(TYPOLOGY_LABELS).fillna(series)


def chart(figure, height=300, key=None):
    figure.update_layout(
        height=height, margin=dict(l=48, r=12, t=28, b=32),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color="#4B5563"),
        hoverlabel=dict(bgcolor=INK, font=dict(family=FONT, color="#FFF"), bordercolor=INK),
        legend=dict(orientation="h", y=1.12, x=0, title=None),
        bargap=0.18,
    )
    figure.update_xaxes(showgrid=False, zeroline=False, linecolor=GRID, automargin=True)
    figure.update_yaxes(gridcolor=GRID, zeroline=False, automargin=True)
    st.plotly_chart(figure, width="stretch", theme=None, key=key,
                    config={"displayModeBar": False})


def empty_state():
    st.info("No transactions match these filters. Widen the date or amount range.",
            icon=":material/filter_alt_off:")


def _flow_order(transactions):
    """Order accounts by following the money, so that cycles draw as a clean ring."""
    successors = {}
    for source, target in zip(transactions["orig_acct"], transactions["bene_acct"]):
        successors.setdefault(source, []).append(target)
    order, seen = [], set()
    for start in [*successors, *transactions["bene_acct"]]:
        stack = [start]
        while stack:
            node = stack.pop()
            if node not in seen:
                seen.add(node)
                order.append(node)
                stack.extend(reversed(successors.get(node, [])))
    return order


def network(transactions, height=380):
    """Directed money-flow graph with accounts arranged on a circle."""
    import math

    nodes = _flow_order(transactions)
    spot = {n: (math.cos(2 * math.pi * i / len(nodes)), math.sin(2 * math.pi * i / len(nodes)))
            for i, n in enumerate(nodes)}
    degree = {n: int((transactions["orig_acct"] == n).sum() + (transactions["bene_acct"] == n).sum())
              for n in nodes}
    # Put the busiest account in the middle for hub-and-spoke patterns.
    hub = max(degree, key=degree.get)
    if len(nodes) > 3 and degree[hub] > 0.6 * len(transactions):
        others = [n for n in nodes if n != hub]
        spot = {n: (math.cos(2 * math.pi * i / len(others)), math.sin(2 * math.pi * i / len(others)))
                for i, n in enumerate(others)}
        spot[hub] = (0.0, 0.0)

    figure = go.Figure()
    for (source, target), _ in transactions.groupby(["orig_acct", "bene_acct"]):
        (x0, y0), (x1, y1) = spot[source], spot[target]
        figure.add_annotation(
            x=x1, y=y1, ax=x0, ay=y0, xref="x", yref="y", axref="x", ayref="y", text="",
            showarrow=True, arrowhead=3, arrowsize=1.1, arrowwidth=1.3,
            arrowcolor="#A5B4FC", standoff=14, startstandoff=12)
    figure.add_trace(go.Scatter(
        x=[spot[n][0] for n in nodes], y=[spot[n][1] for n in nodes],
        mode="markers+text", text=[str(n) for n in nodes], textposition="top center",
        marker=dict(size=20, color=INDIGO, line=dict(width=3, color="#E0E7FF")),
        customdata=[degree[n] for n in nodes],
        hovertemplate="Account %{text}<br>%{customdata} alert transfers<extra></extra>",
        showlegend=False))
    figure.update_xaxes(visible=False, range=[-1.25, 1.25])
    figure.update_yaxes(visible=False, range=[-1.25, 1.35], scaleanchor="x")
    chart(figure, height=height)
