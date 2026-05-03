import pandas as pd

def zscore_anomalies(series: pd.Series, lookback: int, zthr: float):
    if len(series) < lookback + 1:
        return None

    window = series.iloc[-lookback:]
    mean = window.mean()
    std = window.std(ddof=0)

    if std == 0:
        return None

    latest = series.iloc[-1]
    z = (latest - mean) / std

    if abs(z) >= zthr:
        return float(z)
    return None