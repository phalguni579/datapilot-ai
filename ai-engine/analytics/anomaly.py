import pandas as pd
from sklearn.ensemble import IsolationForest


def detect_anomalies(df: pd.DataFrame, contamination: float = 0.02) -> dict:
    numerical_df = df.select_dtypes(include="number").copy()

    if numerical_df.empty:
        return {"anomalies_found": 0, "anomaly_indices": [], "message": "No numerical columns available."}

    numerical_df = numerical_df.replace([float("inf"), float("-inf")], pd.NA)
    numerical_df = numerical_df.fillna(numerical_df.median()).fillna(0)

    # Isolation Forest needs enough observations and at least one feature.
    if len(numerical_df) < 5:
        return {"anomalies_found": 0, "anomaly_indices": [], "message": "At least 5 rows are needed for anomaly detection."}

    if numerical_df.nunique(dropna=False).max() <= 1:
        return {"anomalies_found": 0, "anomaly_indices": [], "message": "No variation in numerical columns."}

    model = IsolationForest(
        contamination=contamination,
        random_state=42,
        n_estimators=100,
    )
    predictions = model.fit_predict(numerical_df)
    anomaly_indices = numerical_df.index[predictions == -1].tolist()

    return {
        "anomalies_found": len(anomaly_indices),
        "anomaly_indices": [int(index) if hasattr(index, "__int__") else str(index) for index in anomaly_indices],
    }
