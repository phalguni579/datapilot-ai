import math
import pandas as pd


def _safe_number(value):
    number = float(value)
    return number if math.isfinite(number) else None


def calculate_statistics(df: pd.DataFrame) -> dict:
    numerical_df = df.select_dtypes(include="number")
    if numerical_df.empty:
        return {"message": "No numerical columns found."}

    statistics = {}
    for column in numerical_df.columns:
        series = numerical_df[column].dropna()
        if series.empty:
            statistics[str(column)] = {
                "sum": None, "mean": None, "median": None,
                "minimum": None, "maximum": None,
                "missing": int(numerical_df[column].isna().sum()),
            }
            continue

        statistics[str(column)] = {
            "sum": _safe_number(series.sum()),
            "mean": _safe_number(series.mean()),
            "median": _safe_number(series.median()),
            "minimum": _safe_number(series.min()),
            "maximum": _safe_number(series.max()),
            "missing": int(numerical_df[column].isna().sum()),
        }
    return statistics
