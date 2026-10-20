import pandas as pd


def profile_dataset(df: pd.DataFrame) -> dict:
    """
    Generate a basic but useful profile of a dataset.
    """

    if df is None or df.empty:
        return {
            "rows": 0,
            "columns": 0,
            "column_names": [],
            "missing_values": 0,
            "duplicate_rows": 0,
        }

    missing_values = int(
        df.isna().sum().sum()
    )

    duplicate_rows = int(
        df.duplicated().sum()
    )

    column_names = [
        str(column)
        for column in df.columns
    ]

    return {
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "column_names": column_names,
        "missing_values": missing_values,
        "duplicate_rows": duplicate_rows,
    }