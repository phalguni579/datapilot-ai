import pandas as pd


YES_VALUES = {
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

NO_VALUES = {
    "no",
    "n",
    "false",
    "0",
    "not done",
    "pending",
    "incomplete",
    "☐",
}


def _normalize(value):
    if pd.isna(value):
        return ""

    return (
        str(value)
        .strip()
        .lower()
    )


def detect_column_types(df: pd.DataFrame) -> dict:
    """
    Automatically classify dataset columns.
    """

    result = {
        "date_columns": [],
        "numeric_columns": [],
        "categorical_columns": [],
        "boolean_columns": [],
        "progress_columns": [],
        "identifier_columns": [],
    }

    for column in df.columns:

        series = df[column].dropna()

        if series.empty:
            continue

        column_name = str(column).lower()

        # ---------------------------------
        # Numeric columns
        # ---------------------------------

        if pd.api.types.is_numeric_dtype(series):

            result["numeric_columns"].append(
                str(column)
            )

            continue

        # ---------------------------------
        # Date columns
        # ---------------------------------

        if (
            pd.api.types.is_datetime64_any_dtype(
                series
            )
            or any(
                keyword in column_name
                for keyword in [
                    "date",
                    "time",
                    "deadline",
                    "created",
                    "updated",
                ]
            )
        ):

            result["date_columns"].append(
                str(column)
            )

        # ---------------------------------
        # Normalized values
        # ---------------------------------

        normalized = (
            series
            .map(_normalize)
        )

        unique_values = set(
            normalized.unique()
        )

        # ---------------------------------
        # Boolean / Yes-No columns
        # ---------------------------------

        boolean_values = (
            unique_values
            .intersection(
                YES_VALUES | NO_VALUES
            )
        )

        if (
            boolean_values
            and unique_values.issubset(
                YES_VALUES | NO_VALUES
            )
        ):

            result["boolean_columns"].append(
                str(column)
            )

        # ---------------------------------
        # Progress columns
        # ---------------------------------

        progress_keywords = [
            "reading",
            "note",
            "pyq",
            "revision",
            "progress",
            "completion",
            "completed",
            "done",
        ]

        if any(
            keyword in column_name
            for keyword in progress_keywords
        ):

            result["progress_columns"].append(
                str(column)
            )

        # ---------------------------------
        # Identifier columns
        # ---------------------------------

        identifier_keywords = [
            "id",
            "code",
            "chapter",
            "name",
            "title",
            "subject",
            "topic",
        ]

        if any(
            keyword in column_name
            for keyword in identifier_keywords
        ):

            result["identifier_columns"].append(
                str(column)
            )

        # ---------------------------------
        # Categorical columns
        # ---------------------------------

        if (
            not pd.api.types.is_numeric_dtype(
                series
            )
            and series.nunique() <= max(
                50,
                len(series) * 0.2
            )
        ):

            result["categorical_columns"].append(
                str(column)
            )

    return result


def analyze_issue_columns(df: pd.DataFrame) -> dict:
    """
    Analyze boolean/progress-style columns.

    The function is intentionally broader than
    simple Yes/No detection so that datasets using
    Done/Pending, Completed/Not Started, checkboxes,
    etc. can also be understood.
    """

    column_types = detect_column_types(
        df
    )

    issue_columns = []
    issue_counts = {}

    completed_counts = {}
    pending_counts = {}

    for column in df.columns:

        values = df[column].dropna()

        if values.empty:
            continue

        normalized = (
            values
            .map(_normalize)
        )

        unique_values = set(
            normalized.unique()
        )

        # Only analyze binary/progress-like columns.
        if not (
            unique_values.issubset(
                YES_VALUES | NO_VALUES
            )
        ):
            continue

        positive_mask = normalized.isin(
            YES_VALUES
        )

        negative_mask = normalized.isin(
            NO_VALUES
        )

        positive_count = int(
            positive_mask.sum()
        )

        negative_count = int(
            negative_mask.sum()
        )

        # Treat incomplete/pending values as issues.
        issue_count = negative_count

        if issue_count > 0:

            issue_columns.append(
                str(column)
            )

            issue_counts[
                str(column)
            ] = issue_count

        completed_counts[
            str(column)
        ] = positive_count

        pending_counts[
            str(column)
        ] = negative_count

    issue_counts = dict(
        sorted(
            issue_counts.items(),
            key=lambda item: item[1],
            reverse=True
        )
    )

    total_issue_records = sum(
        issue_counts.values()
    )

    return {
        "issue_columns": issue_columns,

        "total_issue_types": len(
            issue_columns
        ),

        "issue_counts": issue_counts,

        "total_issue_records":
            total_issue_records,

        "completed_counts":
            completed_counts,

        "pending_counts":
            pending_counts,

        "column_types":
            column_types,
    }