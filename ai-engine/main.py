from pathlib import Path
from uuid import uuid4

import pandas as pd
from fastapi import FastAPI, File, HTTPException, UploadFile

from ingestion.reader import read_dataset
from ingestion.profiler import profile_dataset
from ingestion.cleaner import clean_dataset

from analytics.statistics import calculate_statistics
from analytics.issue_analysis import analyze_issue_columns
from analytics.dashboard import generate_dashboard_data
from analytics.insights import generate_insights


app = FastAPI(
    title="DataPilot AI Engine",
    description="Data processing and AI engine for DataPilot AI",
    version="1.0.0",
)


BASE_DIR = Path(__file__).resolve().parent

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx",
    ".xls",
}


MAX_FILE_SIZE = 20 * 1024 * 1024

# Client-side filtering limit for MVP.
# Larger datasets will later use server-side filtering.
MAX_ROWS_FOR_FRONTEND = 5000


def serialize_value(value):
    """
    Convert pandas/numpy/date values into
    JSON-safe Python values.
    """

    if pd.isna(value):
        return None

    if isinstance(
        value,
        (
            pd.Timestamp,
            pd.DatetimeIndex,
        ),
    ):
        return str(value)

    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            pass

    return value


def prepare_frontend_data(
    df: pd.DataFrame,
):
    """
    Prepare cleaned dataset rows and metadata
    for frontend filtering and table display.

    The first MAX_ROWS_FOR_FRONTEND rows are
    sent to the browser in the MVP.
    """

    frontend_df = df.head(
        MAX_ROWS_FOR_FRONTEND
    ).copy()

    rows = []

    for _, row in frontend_df.iterrows():

        record = {}

        for column in frontend_df.columns:

            record[str(column)] = (
                serialize_value(
                    row[column]
                )
            )

        rows.append(record)

    filter_options = {}

    for column in df.columns:

        series = df[column].dropna()

        if series.empty:
            continue

        # Only expose low-cardinality columns
        # as dropdown filters.
        unique_values = (
            series
            .astype(str)
            .str.strip()
            .unique()
            .tolist()
        )

        if (
            len(unique_values) <= 50
        ):
            filter_options[
                str(column)
            ] = sorted(
                unique_values
            )

    return {
        "rows": rows,
        "total_rows": int(
            len(df)
        ),
        "rows_sent_to_frontend": int(
            len(frontend_df)
        ),
        "filter_options":
            filter_options,
    }


@app.get("/health")
def health_check():

    return {
        "status": "success",
        "message": "DataPilot AI Engine is running.",
    }


@app.post("/upload")
async def upload_dataset(
    file: UploadFile = File(...)
):

    extension = Path(
        file.filename or ""
    ).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:

        raise HTTPException(
            status_code=400,
            detail=(
                "Only CSV and Excel files "
                "are supported."
            ),
        )


    content = await file.read()

    if not content:

        raise HTTPException(
            status_code=400,
            detail="The uploaded file is empty.",
        )


    if len(content) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=413,
            detail=(
                "File exceeds the 20 MB "
                "upload limit."
            ),
        )


    file_path = (
        UPLOAD_DIR
        / f"{uuid4().hex}{extension}"
    )


    try:

        file_path.write_bytes(
            content
        )


        # =========================================
        # READ DATASET
        # =========================================

        df = read_dataset(
            str(file_path)
        )


        if (
            df.empty
            or len(df.columns) == 0
        ):

            raise HTTPException(
                status_code=400,
                detail=(
                    "The dataset has no usable "
                    "rows or columns."
                ),
            )


        # =========================================
        # ORIGINAL PROFILE
        # =========================================

        original_profile = (
            profile_dataset(df)
        )


        # =========================================
        # CLEAN DATA
        # =========================================

        cleaned_df = clean_dataset(
            df
        )


        if (
            cleaned_df.empty
            or len(cleaned_df.columns) == 0
        ):

            raise HTTPException(
                status_code=400,
                detail=(
                    "The dataset became empty "
                    "after cleaning."
                ),
            )


        # =========================================
        # CLEANED PROFILE
        # =========================================

        cleaned_profile = (
            profile_dataset(
                cleaned_df
            )
        )


        # =========================================
        # STATISTICS
        # =========================================

        statistics = (
            calculate_statistics(
                cleaned_df
            )
        )


        # =========================================
        # ISSUE / COLUMN ANALYSIS
        # =========================================

        issue_analysis = (
            analyze_issue_columns(
                cleaned_df
            )
        )


        column_types = (
            issue_analysis.get(
                "column_types",
                {},
            )
        )


        # =========================================
        # DASHBOARD DATA
        # =========================================

        dashboard_data = (
            generate_dashboard_data(
                cleaned_df,
                column_types,
            )
        )


        # =========================================
        # INSIGHTS (KPIs, trends, breakdowns)
        # =========================================

        insights = generate_insights(
            cleaned_df,
            column_types,
        )


        # =========================================
        # FRONTEND DATA
        # =========================================

        frontend_data = (
            prepare_frontend_data(
                cleaned_df
            )
        )


        # =========================================
        # NUMERICAL COLUMNS
        # =========================================

        numerical_columns = (
            cleaned_df
            .select_dtypes(
                include="number"
            )
            .columns
            .tolist()
        )


        # =========================================
        # RESPONSE
        # =========================================

        return {

            "status": "success",


            "filename": Path(
                file.filename
                or "dataset"
            ).name,


            "original_profile":
                original_profile,


            "cleaned_profile":
                cleaned_profile,


            "statistics":
                statistics,


            # Advanced anomaly detection is
            # temporarily disabled because the
            # current Windows environment blocks
            # the sklearn native dependency.

            "anomalies": {
                "available": False,
                "message": (
                    "Advanced anomaly detection "
                    "is temporarily unavailable "
                    "on this environment."
                ),
            },


            "issue_analysis":
                issue_analysis,


            "dashboard":
                dashboard_data,


            "insights":
                insights,


            "data":
                frontend_data,


            "forecast_available_columns":
                numerical_columns,

        }


    except HTTPException:
        raise


    except Exception as exc:

        raise HTTPException(
            status_code=400,
            detail=(
                "Could not read or analyze "
                f"this dataset: {exc}"
            ),
        ) from exc


    finally:

        try:

            file_path.unlink(
                missing_ok=True
            )

        except PermissionError:

            pass