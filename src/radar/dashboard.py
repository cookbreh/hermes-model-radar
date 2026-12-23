from __future__ import annotations

import pandas as pd
import streamlit as st
from streamlit_autorefresh import st_autorefresh

from radar.alerts import check_discount_alerts
from radar.collect import snapshot_usage
from radar.db import connect
from radar.poll_openrouter import fetch_models, store_models
from radar.recommend import build_recommendations

st.set_page_config(page_title="Hermes Model Radar", layout="wide")

auto = st.sidebar.toggle("Auto-refresh", value=True)
interval_min = st.sidebar.slider("Every (minutes)", 1, 30, 5)
if auto:
    st_autorefresh(interval=interval_min * 60 * 1000, key="radar_ar")
if st.sidebar.button("Refresh now"):
    st.rerun()

st.title("Hermes Model Radar")

# Quiet data refresh on each load / auto-refresh tick
err = None
try:
    snapshot_usage()
    store_models(fetch_models())
    build_recommendations()
    if auto:
        check_discount_alerts(refresh=False)
except Exception as e:
    err = str(e)
if err:
    st.sidebar.error(err)

conn = connect()

latest = conn.execute("SELECT MAX(snapshot_at) FROM usage_by_model").fetchone()[0]
k1, k2, k3, k4 = st.columns(4)
if latest:
    agg = conn.execute(
        """
        SELECT
          SUM(input_tokens) AS tin,
          SUM(output_tokens) AS tout,
          SUM(cache_read_tokens) AS cread,
          SUM(COALESCE(actual_cost_usd, estimated_cost_usd, 0)) AS cost
        FROM usage_by_model WHERE snapshot_at = ?
        """,
        (latest,),
    ).fetchone()
    tin = int(agg["tin"] or 0)
    tout = int(agg["tout"] or 0)
    cread = int(agg["cread"] or 0)
    cost = float(agg["cost"] or 0)
    cache_ratio = cread / max(tin + cread, 1)
    k1.metric("Est. cost", f"${cost:.4f}")
    k2.metric("Input tokens", f"{tin:,}")
    k3.metric("Output tokens", f"{tout:,}")
    k4.metric("Cache-read ratio", f"{cache_ratio:.0%}")
else:
    k1.metric("Est. cost", "—")
    k2.metric("Input tokens", "—")
    k3.metric("Output tokens", "—")
    k4.metric("Cache-read ratio", "—")

st.subheader("Usage by model")
usage = pd.DataFrame()
if latest:
    usage = pd.read_sql_query(
        """
        SELECT model AS "Model",
               SUM(COALESCE(actual_cost_usd, estimated_cost_usd, 0)) AS "Cost (USD)",
               SUM(input_tokens) AS "Fresh input",
               SUM(cache_read_tokens) AS "Cache read",
               SUM(cache_write_tokens) AS "Cache write",
               SUM(output_tokens) AS "Output"
        FROM usage_by_model
        WHERE snapshot_at = ?
        GROUP BY model
        ORDER BY 2 DESC
        """,
        conn,
        params=(latest,),
        index_col="Model",
    )

if usage.empty:
    st.caption("No usage yet")
else:
    # Drop the vendor prefix so that the labels fit: "z-ai/glm-5.3-flash" -> "glm-5.3-flash".
    chart = usage.rename(index=lambda model: model.split("/")[-1])
    options = {"horizontal": True, "sort": False, "x_label": "", "y_label": ""}
    st.caption("Cost in US dollars")
    st.bar_chart(chart["Cost (USD)"], color="#257de0", **options)
    st.caption("Tokens")
    st.bar_chart(
        chart.drop(columns="Cost (USD)"),
        color=["#257de0", "#f47230", "#00b894", "#f2a600"],
        **options,
    )
    with st.expander("Show the figures"):
        st.dataframe(usage)

# Compact one-line signals only
recs = pd.read_sql_query(
    "SELECT severity, title FROM recommendations ORDER BY created_at DESC LIMIT 4",
    conn,
)
if not recs.empty:
    st.caption(" · ".join(f"{r.severity}: {r.title}" for r in recs.itertuples()))

st.subheader("OpenRouter prices")
or_latest = conn.execute("SELECT MAX(fetched_at) FROM openrouter_models").fetchone()[0]
if or_latest:
    board = pd.read_sql_query(
        """
        SELECT model_id AS "Model",
               ROUND(prompt_price * 1000000, 4) AS "Input",
               ROUND(completion_price * 1000000, 4) AS "Output",
               ROUND(input_cache_read_price * 1000000, 4) AS "Cache read",
               context_length AS "Context (tokens)"
        FROM openrouter_models
        WHERE fetched_at = ?
          AND prompt_price IS NOT NULL
          AND (
            prompt_price = 0
            OR prompt_price <= 0.00000025
            OR lower(model_id) LIKE '%flash%'
            OR lower(model_id) LIKE '%glm%'
            OR lower(model_id) LIKE '%deepseek%'
          )
        ORDER BY prompt_price ASC
        LIMIT 50
        """,
        conn,
        params=(or_latest,),
    )
    st.caption(f"US dollars per million tokens. Updated {or_latest[:16].replace('T', ' ')} UTC")
    st.dataframe(board, width="stretch", height=420, hide_index=True)
else:
    st.caption("No price snapshot yet")

conn.close()
