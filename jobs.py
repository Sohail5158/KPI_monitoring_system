from db import init_db, read_sales, upsert_kpis
from kpi_engine import calculate_kpis
from alerts import load_config, run_threshold_checks, run_anomaly_checks, notify_if_enabled

def run_pipeline_once():
    init_db()
    cfg = load_config()

    df_sales = read_sales()
    if df_sales.empty:
        return {"status": "no_data"}

    # ✅ config-driven KPI calculation
    df_kpis = calculate_kpis(df_sales, cfg["kpis"])
    kpi_names = [k["name"] for k in cfg["kpis"]]
    upsert_kpis(df_kpis, kpi_names)

    latest = df_kpis.iloc[-1]
    threshold_msgs = run_threshold_checks(latest, cfg)
    anomaly_msgs = run_anomaly_checks(df_kpis, cfg)

    notify_if_enabled(threshold_msgs + anomaly_msgs, cfg)

    return {
        "status": "ok",
        "latest_date": str(latest["date"]),
        "threshold_alerts": threshold_msgs,
        "anomaly_alerts": anomaly_msgs,
    }