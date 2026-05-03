import sqlite3
import pandas as pd

DB_NAME = "kpi_monitoring.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS sales_data (
        date TEXT PRIMARY KEY,
        visitors INTEGER,
        orders INTEGER,
        revenue REAL,
        failed_transactions INTEGER
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS kpi_daily (
    date TEXT,
    kpi_name TEXT,
    kpi_value REAL,
    PRIMARY KEY (date, kpi_name)
)
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS alert_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        date TEXT,
        alert_type TEXT,
        metric TEXT,
        metric_value REAL,
        rule TEXT,
        message TEXT,
        created_at TEXT DEFAULT (datetime('now'))
    )
    """)

    conn.commit()
    conn.close()

def load_sales_csv_to_db(csv_path="data/sales_data.csv"):
    df = pd.read_csv(csv_path)
    conn = get_connection()
    df.to_sql("sales_data", conn, if_exists="replace", index=False)
    conn.close()

def read_sales():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM sales_data ORDER BY date", conn)
    conn.close()
    return df

def upsert_kpis(df_kpis, kpi_names):
    conn = get_connection()
    cur = conn.cursor()

    for _, row in df_kpis.iterrows():
        date = str(row["date"])
        for kpi in kpi_names:
            cur.execute("""
            INSERT OR REPLACE INTO kpi_daily (date, kpi_name, kpi_value)
            VALUES (?, ?, ?)
            """, (date, kpi, float(row[kpi])))

    conn.commit()
    conn.close()

def insert_alert(date, alert_type, metric, metric_value, rule, message):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
    INSERT INTO alert_log (date, alert_type, metric, metric_value, rule, message)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (date, alert_type, metric, float(metric_value), rule, message))
    conn.commit()
    conn.close()

def read_alerts(limit=200):
    conn = get_connection()
    df = pd.read_sql_query(
        f"SELECT * FROM alert_log ORDER BY created_at DESC LIMIT {int(limit)}",
        conn
    )
    conn.close()
    return df

def read_kpis():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM kpi_daily ORDER BY date", conn)
    conn.close()

    if df.empty:
        return df

    wide = df.pivot(index="date", columns="kpi_name", values="kpi_value").reset_index()
    return wide