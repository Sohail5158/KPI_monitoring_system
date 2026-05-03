import streamlit as st
from apscheduler.schedulers.background import BackgroundScheduler
from db import init_db, load_sales_csv_to_db, read_kpis, read_alerts
from jobs import run_pipeline_once
from alerts import load_config

st.set_page_config(page_title="KPI Monitoring System", layout="wide")
st.title("📊 KPI Monitoring & Alert System")

init_db()
cfg = load_config()

# Load/Reset data
colA, colB = st.columns(2)
with colA:
    if st.button("Load/Reset Sales Data into DB"):
        load_sales_csv_to_db()
        st.success("✅ Sales data loaded into SQLite DB.")

with colB:
    if st.button("Run Pipeline Now (Manual)"):
        result = run_pipeline_once()
        st.success(f"✅ Pipeline run: {result['status']} (latest={result.get('latest_date')})")

# Scheduler (optional)
if cfg["scheduler"]["enabled"]:
    if "scheduler_started" not in st.session_state:
        sched = BackgroundScheduler()
        interval = int(cfg["scheduler"]["interval_minutes"])
        sched.add_job(run_pipeline_once, "interval", minutes=interval, id="kpi_job", replace_existing=True)
        sched.start()
        st.session_state["scheduler_started"] = True
        st.info(f"🕒 Scheduler ON: pipeline runs every {interval} minutes (while this app is running).")

# Display KPIs
kpi_df = read_kpis()
if kpi_df.empty:
    st.warning("No KPIs yet. Click 'Load/Reset Sales Data' then 'Run Pipeline Now'.")
    st.stop()

latest = kpi_df.iloc[-1]
c1, c2, c3, c4 = st.columns(4)
c1.metric("Latest Date", str(latest["date"]))
c2.metric("Revenue", f"${latest['revenue']:.0f}")
c3.metric("Conversion Rate", f"{latest['conversion_rate']:.2%}")
c4.metric("Failed Tx Rate", f"{latest['failed_transaction_rate']:.2%}")

st.subheader("📈 Trends")
st.line_chart(kpi_df.set_index("date")[["revenue", "conversion_rate", "failed_transaction_rate"]])

st.subheader("🧾 Alert History")
alerts_df = read_alerts(200)
st.dataframe(alerts_df, use_container_width=True)