import yaml
from db import insert_alert
from anomaly import zscore_anomalies
from notifier import send_email, send_slack

def load_config():
    with open("config.yaml", "r") as f:
        return yaml.safe_load(f)

def run_threshold_checks(latest_row, cfg):
    t = cfg["thresholds"]
    alerts = []

    if latest_row["conversion_rate"] < t["conversion_rate"]["min"]:
        msg = "⚠️ Conversion rate below threshold"
        alerts.append(msg)
        insert_alert(str(latest_row["date"]), "threshold", "conversion_rate", latest_row["conversion_rate"],
                     f"min<{t['conversion_rate']['min']}", msg)

    if latest_row["failed_transaction_rate"] > t["failed_transaction_rate"]["max"]:
        msg = "⚠️ Failed transaction rate above threshold"
        alerts.append(msg)
        insert_alert(str(latest_row["date"]), "threshold", "failed_transaction_rate", latest_row["failed_transaction_rate"],
                     f"max>{t['failed_transaction_rate']['max']}", msg)

    if latest_row["revenue"] < t["revenue"]["min"]:
        msg = "⚠️ Revenue below threshold"
        alerts.append(msg)
        insert_alert(str(latest_row["date"]), "threshold", "revenue", latest_row["revenue"],
                     f"min<{t['revenue']['min']}", msg)

    return alerts

def run_anomaly_checks(kpi_df, cfg):
    a = cfg["anomaly"]
    lookback = int(a["lookback_days"])
    zthr = float(a["zscore_threshold"])

    anomalies = []

    for metric in ["revenue", "conversion_rate", "failed_transaction_rate"]:
        z = zscore_anomalies(kpi_df[metric], lookback=lookback, zthr=zthr)
        if z is not None:
            latest = kpi_df.iloc[-1]
            msg = f"🚨 Anomaly detected in {metric} (z={z:.2f})"
            anomalies.append(msg)
            insert_alert(str(latest["date"]), "anomaly", metric, latest[metric],
                         f"|z|>={zthr} over {lookback}d", msg)

    return anomalies

def notify_if_enabled(messages, cfg):
    if not messages:
        return

    full_text = "\n".join(messages)

    if cfg["notifiers"]["email"]["enabled"]:
        send_email(cfg["notifiers"]["email"]["to"], "KPI Alert", full_text)

    if cfg["notifiers"]["slack"]["enabled"]:
        send_slack(cfg["notifiers"]["slack"]["channel"], full_text)