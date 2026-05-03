import pandas as pd
import re

_ALLOWED = re.compile(r"^[0-9a-zA-Z_+\-*/().\s]+$")

def _safe_formula_eval(df: pd.DataFrame, formula: str) -> pd.Series:
    """
    Safe-ish formula evaluation using pandas.eval.
    Only allows basic math and column names.
    """
    if not _ALLOWED.match(formula):
        raise ValueError(f"Formula contains invalid characters: {formula}")

    # pandas.eval evaluates using df columns as variables
    return df.eval(formula)

def calculate_kpis(df: pd.DataFrame, kpi_config: list[dict]) -> pd.DataFrame:
    """
    Adds KPI columns to df based on config.yaml `kpis:` definitions.
    """
    df = df.copy()

    for k in kpi_config:
        name = k["name"]
        ktype = k["type"]

        if ktype == "column":
            col = k.get("column", name)
            if col not in df.columns:
                raise KeyError(f"KPI '{name}' references missing column '{col}'")
            df[name] = df[col]

        elif ktype == "formula":
            formula = k["formula"]
            df[name] = _safe_formula_eval(df, formula)

        else:
            raise ValueError(f"Unknown KPI type: {ktype}")

    return df