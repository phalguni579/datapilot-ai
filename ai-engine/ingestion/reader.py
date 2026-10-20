from pathlib import Path

import pandas as pd


SUPPORTED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls",
}


def _make_unique_columns(columns):
    """
    Make column names clean and unique.
    """

    cleaned_columns = []
    used = {}

    for column in columns:

        name = str(column).strip()

        if not name or name.lower() == "nan":
            name = "column"

        if name in used:
            used[name] += 1
            name = f"{name}_{used[name]}"
        else:
            used[name] = 1

        cleaned_columns.append(name)

    return cleaned_columns


def _looks_like_header(row):
    """
    Estimate whether a row is likely to be a table header.
    """

    values = []

    for value in row:
        if pd.notna(value):
            text = str(value).strip()

            if text:
                values.append(text)

    if len(values) < 2:
        return False

    # Common words that often indicate a real table header.
    header_keywords = {
        "chapter",
        "name",
        "date",
        "status",
        "remarks",
        "reading",
        "notes",
        "pyqs",
        "revision",
        "id",
        "category",
        "type",
        "amount",
        "value",
        "description",
        "subject",
        "topic",
        "score",
        "progress",
    }

    normalized = {
        value.lower().replace(" ", "_")
        for value in values
    }

    keyword_matches = len(
        normalized.intersection(header_keywords)
    )

    # A row containing several text labels is
    # more likely to be a header than a data row.
    if keyword_matches >= 2:
        return True

    if len(values) >= 3:
        return True

    return False


def _find_header_row(raw_df):
    """
    Find the most likely header row in a worksheet.
    """

    max_rows_to_scan = min(
        len(raw_df),
        30
    )

    best_row = None
    best_score = -1

    for index in range(max_rows_to_scan):

        row = raw_df.iloc[index]

        non_empty = [
            str(value).strip()
            for value in row
            if pd.notna(value)
            and str(value).strip()
        ]

        if len(non_empty) < 2:
            continue

        normalized = {
            value.lower().replace(" ", "_")
            for value in non_empty
        }

        keywords = {
            "chapter",
            "name",
            "date",
            "status",
            "remarks",
            "reading",
            "notes",
            "pyqs",
            "revision",
            "id",
            "category",
            "type",
            "amount",
            "value",
            "description",
            "subject",
            "topic",
            "score",
            "progress",
        }

        keyword_matches = len(
            normalized.intersection(keywords)
        )

        score = (
            len(non_empty)
            + keyword_matches * 5
        )

        if score > best_score:
            best_score = score
            best_row = index

    return best_row


def _clean_table(df):
    """
    Clean an extracted table.
    """

    df = df.copy()

    df.columns = _make_unique_columns(
        df.columns
    )

    # Remove completely empty rows.
    df = df.dropna(
        how="all"
    )

    # Remove completely empty columns.
    df = df.dropna(
        axis=1,
        how="all"
    )

    # Strip whitespace from text cells.
    for column in df.columns:

        if (
            df[column].dtype == "object"
            or pd.api.types.is_string_dtype(
                df[column]
            )
        ):

            df[column] = df[column].map(
                lambda value:
                value.strip()
                if isinstance(value, str)
                else value
            )

    return df.reset_index(
        drop=True
    )


def _read_excel_sheet(
    excel_file,
    sheet_name
):
    """
    Read one Excel sheet and automatically
    detect its real table header.
    """

    raw_df = pd.read_excel(
        excel_file,
        sheet_name=sheet_name,
        header=None
    )

    if raw_df.empty:
        return pd.DataFrame()

    header_row = _find_header_row(
        raw_df
    )

    if header_row is None:
        return pd.DataFrame()

    headers = raw_df.iloc[
        header_row
    ].tolist()

    data = raw_df.iloc[
        header_row + 1:
    ].copy()

    data.columns = headers

    return _clean_table(
        data
    )


def _choose_best_sheet(
    excel_file
):
    """
    Choose the worksheet containing the most
    useful structured data.
    """

    workbook = pd.ExcelFile(
        excel_file
    )

    candidates = []

    for sheet_name in workbook.sheet_names:

        try:

            df = _read_excel_sheet(
                excel_file,
                sheet_name
            )

            if df.empty:
                continue

            rows = len(df)
            columns = len(df.columns)

            # Give more weight to actual rows of data.
            score = (
                rows * 10
                + columns
            )

            candidates.append(
                (
                    score,
                    sheet_name,
                    df
                )
            )

        except Exception:
            continue

    if not candidates:
        raise ValueError(
            "No usable table was found in the Excel workbook."
        )

    candidates.sort(
        key=lambda item: item[0],
        reverse=True
    )

    return candidates[0][1], candidates[0][2]


def read_dataset(
    file_path: str
):
    """
    Read CSV or Excel data intelligently.

    For Excel files:
    - Detect actual header row
    - Ignore title/description rows
    - Ignore blank rows
    - Select the most useful structured sheet
    """

    path = Path(
        file_path
    )

    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            "Unsupported file type."
        )

    # CSV
    if extension == ".csv":

        df = pd.read_csv(
            path
        )

        return _clean_table(
            df
        )

    # Excel
    sheet_name, df = _choose_best_sheet(
        path
    )

    if df.empty:
        raise ValueError(
            "The Excel workbook contains no usable data."
        )

    return df