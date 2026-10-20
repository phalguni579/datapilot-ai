import pandas as pd


def _clean_value(value):
    if pd.isna(value):
        return "Unknown"

    text = str(value).strip()

    if not text:
        return "Unknown"

    return text


def _top_categories(
    df: pd.DataFrame,
    column: str,
    limit: int = 10
):
    """
    Return the most common values of a categorical column.
    """

    if column not in df.columns:
        return []

    series = (
        df[column]
        .map(_clean_value)
    )

    counts = (
        series
        .value_counts()
        .head(limit)
    )

    return [
        {
            "name": str(name),
            "value": int(value),
        }
        for name, value in counts.items()
    ]


def _numeric_summary(
    df: pd.DataFrame
):
    """
    Generate useful summaries for numerical columns.
    """

    result = {}

    numeric_columns = (
        df
        .select_dtypes(
            include="number"
        )
        .columns
    )

    for column in numeric_columns:

        series = df[column].dropna()

        if series.empty:
            continue

        result[str(column)] = {
            "count": int(series.count()),
            "minimum": float(series.min()),
            "maximum": float(series.max()),
            "average": float(series.mean()),
            "median": float(series.median()),
        }

    return result


def _progress_summary(
    df: pd.DataFrame,
    progress_columns: list
):
    """
    Calculate completion/pending percentages
    for progress-style columns.
    """

    result = {}

    completed_values = {
        "yes",
        "y",
        "true",
        "1",
        "done",
        "completed",
        "complete",
        "✓",
        "✔",
    }

    pending_values = {
        "no",
        "n",
        "false",
        "0",
        "pending",
        "not done",
        "incomplete",
        "not started",
        "☐",
    }

    for column in progress_columns:

        if column not in df.columns:
            continue

        series = (
            df[column]
            .dropna()
            .astype(str)
            .str.strip()
            .str.lower()
        )

        if series.empty:
            continue

        completed = int(
            series.isin(
                completed_values
            ).sum()
        )

        pending = int(
            series.isin(
                pending_values
            ).sum()
        )

        total = completed + pending

        if total == 0:
            continue

        completion_percentage = (
            completed / total
        ) * 100

        result[str(column)] = {
            "completed": completed,
            "pending": pending,
            "total": total,
            "completion_percentage": round(
                completion_percentage,
                2
            ),
        }

    return result


def _date_summary(
    df: pd.DataFrame,
    date_columns: list
):
    """
    Generate basic date information.
    """

    result = {}

    for column in date_columns:

        if column not in df.columns:
            continue

        dates = pd.to_datetime(
            df[column],
            errors="coerce"
        ).dropna()

        if dates.empty:
            continue

        result[str(column)] = {
            "earliest": dates.min().strftime(
                "%Y-%m-%d"
            ),
            "latest": dates.max().strftime(
                "%Y-%m-%d"
            ),
            "count": int(
                dates.count()
            ),
        }

    return result


def generate_dashboard_data(
    df: pd.DataFrame,
    column_types: dict
):
    """
    Generate dynamic dashboard-ready data.

    The function does not assume a particular
    dataset or business domain.
    """

    categorical_columns = (
        column_types.get(
            "categorical_columns",
            []
        )
    )

    progress_columns = (
        column_types.get(
            "progress_columns",
            []
        )
    )

    date_columns = (
        column_types.get(
            "date_columns",
            []
        )
    )

    numeric_columns = (
        column_types.get(
            "numeric_columns",
            []
        )
    )

    # ---------------------------------
    # Category distributions
    # ---------------------------------

    category_distributions = {}

    for column in categorical_columns:

        if column not in df.columns:
            continue

        # Avoid generating huge distributions.
        if df[column].nunique(
            dropna=True
        ) > 50:

            continue

        category_distributions[
            str(column)
        ] = _top_categories(
            df,
            column
        )

    # ---------------------------------
    # Progress
    # ---------------------------------

    progress = _progress_summary(
        df,
        progress_columns
    )

    # ---------------------------------
    # Numeric
    # ---------------------------------

    numeric_summary = _numeric_summary(
        df
    )

    # ---------------------------------
    # Dates
    # ---------------------------------

    date_summary = _date_summary(
        df,
        date_columns
    )

    # ---------------------------------
    # Basic dataset information
    # ---------------------------------

    total_rows = len(df)

    total_columns = len(
        df.columns
    )

    missing_values = int(
        df.isna()
        .sum()
        .sum()
    )

    duplicate_rows = int(
        df.duplicated()
        .sum()
    )

    return {
        "total_rows": total_rows,

        "total_columns": total_columns,

        "missing_values": missing_values,

        "duplicate_rows": duplicate_rows,

        "category_distributions":
            category_distributions,

        "progress":
            progress,

        "numeric_summary":
            numeric_summary,

        "date_summary":
            date_summary,
    }