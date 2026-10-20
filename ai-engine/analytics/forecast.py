import pandas as pd
from sklearn.linear_model import LinearRegression


def forecast_values(df: pd.DataFrame, target_column: str, periods: int = 3) -> dict:
    if target_column not in df.columns:
        raise ValueError(f"Column '{target_column}' not found.")
    if periods < 1 or periods > 36:
        raise ValueError("periods must be between 1 and 36.")

    series = pd.to_numeric(df[target_column], errors="coerce").dropna()
    if len(series) < 5:
        return {"message": "Not enough data for forecasting."}

    X = pd.DataFrame({"time": range(len(series))})
    model = LinearRegression().fit(X, series.values)
    future_X = pd.DataFrame({"time": range(len(series), len(series) + periods)})

    return {
        "target": target_column,
        "periods": periods,
        "forecast": [round(float(value), 2) for value in model.predict(future_X)],
        "note": "Baseline linear trend only; this is not a seasonality-aware forecast.",
    }
