# KPI Monitoring & Alert System

A production-style KPI monitoring system that calculates daily KPIs, detects threshold breaches and anomalies, logs alert history, and displays a Streamlit dashboard.

## Features
- SQLite database (sales, KPI history, alert history)
- KPI engine (conversion rate, AOV, failed transaction rate)
- Config-driven thresholds (YAML)
- Anomaly detection (Z-score)
- Scheduler (APScheduler)
- Alert notifications (Email/Slack simulation)
- Streamlit dashboard (KPIs, trends, alerts)

## Tech Stack
Python, Pandas, SQLite, Streamlit, APScheduler, PyYAML

## Run Locally
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python data/generate_data.py
streamlit run app.py