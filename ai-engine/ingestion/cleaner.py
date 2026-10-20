import pandas as pd


def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
    """
    Perform safe, automatic cleaning on an uploaded dataset.
    """

    cleaned_df = df.copy()

    # Remove completely empty rows
    cleaned_df = cleaned_df.dropna(how="all")

    # Remove duplicate rows
    cleaned_df = cleaned_df.drop_duplicates()

    # Clean column names
    cleaned_df.columns = [
        str(column).strip().lower().replace(" ", "_")
        for column in cleaned_df.columns
    ]

    # Handle unnamed columns intelligently
    cleaned_columns = []

    for index, column in enumerate(cleaned_df.columns):
        column_name = str(column)

        if column_name.startswith("unnamed"):
            # If the unnamed column contains no useful data,
            # mark it for removal.
            if cleaned_df[column].isna().all():
                cleaned_columns.append(None)
            else:
                cleaned_columns.append(f"column_{index + 1}")
        else:
            cleaned_columns.append(column_name)

    columns_to_remove = [
        column
        for column, cleaned_name in zip(
            cleaned_df.columns,
            cleaned_columns
        )
        if cleaned_name is None
    ]

    cleaned_df = cleaned_df.drop(
        columns=columns_to_remove,
        errors="ignore"
    )

    # Rename remaining columns
    rename_map = {}

    for column, cleaned_name in zip(
        cleaned_df.columns,
        cleaned_columns
    ):
        if cleaned_name is not None:
            rename_map[column] = cleaned_name

    cleaned_df = cleaned_df.rename(columns=rename_map)

    # Remove leading/trailing whitespace from text cells
    text_columns = cleaned_df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:
        cleaned_df[column] = cleaned_df[column].map(
            lambda value:
            value.strip()
            if isinstance(value, str)
            else value
        )

    return cleaned_df