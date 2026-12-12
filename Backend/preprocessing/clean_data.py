"""Main preprocessing orchestrator for the Netflix catalog dataset."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from Backend.preprocessing.feature_engineering import engineer_features
from Backend.preprocessing.handle_missing_values import handle_missing_values
from Backend.preprocessing.remove_duplicates import normalize_text_series, remove_duplicates

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RAW_PATH = PROJECT_ROOT / "Backend" / "data" / "netflix_movies.csv"
DEFAULT_CLEANED_PATH = PROJECT_ROOT / "Backend" / "outputs" / "cleaned_netflix_data.csv"

REQUIRED_RAW_COLUMNS: tuple[str, ...] = (
    "show_id",
    "type",
    "title",
    "director",
    "cast",
    "country",
    "date_added",
    "release_year",
    "rating",
    "duration",
    "listed_in",
    "description",
)


def load_dataset(csv_path: str | Path = DEFAULT_RAW_PATH) -> pd.DataFrame:
    """Load the raw Netflix CSV dataset with existence and schema validation.

    Args:
        csv_path: Path to the raw CSV file.

    Returns:
        Loaded raw DataFrame.

    Raises:
        FileNotFoundError: If `csv_path` does not exist.
        ValueError: If the CSV is empty or missing required columns.
    """
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found at: {path}")

    df = pd.read_csv(path)
    if df.empty:
        raise ValueError(f"Loaded dataset is empty: {path}")

    missing_cols = [col for col in REQUIRED_RAW_COLUMNS if col not in df.columns]
    if missing_cols:
        raise ValueError(f"Dataset missing required columns: {missing_cols}")

    return df


# Backward-compatible alias
load_raw_data = load_dataset


def inspect_dataset_info(df: pd.DataFrame) -> dict[str, Any]:
    """Inspect structural dataset metadata: shape, column types, nulls, and duplicates.

    Args:
        df: DataFrame to inspect.

    Returns:
        Dictionary summarizing row/column counts, dtypes, memory usage, and missing values.
    """
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": df.columns.tolist(),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "missing_counts": {col: int(cnt) for col, cnt in df.isna().sum().items()},
        "exact_duplicates": int(df.duplicated().sum()),
        "memory_bytes": int(df.memory_usage(deep=True).sum()),
    }


def clean_text_columns(df: pd.DataFrame) -> pd.DataFrame:
    """Normalize text columns by replacing non-breaking spaces and stripping whitespace.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame with cleaned string columns and empty strings restored to `pd.NA`.
    """
    result = df.copy()
    text_cols = result.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        result[col] = (
            result[col]
            .astype("string")
            .str.replace("\u00a0", " ", regex=False)
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )
        # Preserve true missingness rather than keeping blank strings
        result.loc[result[col] == "", col] = pd.NA
    return result


# Backward-compatible alias
normalize_string_columns = clean_text_columns


def correct_data_types(df: pd.DataFrame) -> pd.DataFrame:
    """Enforce consistent column data types across numeric, datetime, boolean, and string fields.

    Args:
        df: Preprocessed DataFrame.

    Returns:
        DataFrame with standardized column dtypes.
    """
    result = df.copy()

    int_cols = [
        "duration_value",
        "movie_duration_min",
        "tv_seasons",
        "year_added",
        "month_added_num",
        "content_age_at_addition",
        "country_count",
        "genre_count",
        "cast_count",
    ]
    for col in int_cols:
        if col in result.columns:
            result[col] = pd.to_numeric(result[col], errors="coerce").astype("Int64")

    if "release_year" in result.columns:
        result["release_year"] = pd.to_numeric(result["release_year"], errors="raise").astype("int64")

    bool_cols = ["is_recent_release", "is_international_coproduction", "has_director"]
    for col in bool_cols:
        if col in result.columns:
            result[col] = result[col].astype(bool)

    if "date_added_parsed" in result.columns:
        result["date_added_parsed"] = pd.to_datetime(result["date_added_parsed"], errors="coerce")

    return result


def validate_cleaned_dataset(df: pd.DataFrame) -> dict[str, Any]:
    """Validate data integrity, schema completeness, and domain constraints on cleaned output.

    Args:
        df: Cleaned and feature-engineered DataFrame.

    Returns:
        Validation audit dictionary if all assertions pass.

    Raises:
        ValueError: If any data quality invariant fails.
    """
    if df.empty:
        raise ValueError("Cleaned DataFrame is empty.")

    non_null_required = (
        "show_id",
        "type",
        "title",
        "director",
        "cast",
        "country",
        "release_year",
        "rating",
        "duration",
        "listed_in",
        "duration_value",
    )
    for col in non_null_required:
        if col not in df.columns or df[col].isna().any():
            null_cnt = int(df[col].isna().sum()) if col in df.columns else -1
            raise ValueError(f"Validation failed: column '{col}' missing or has {null_cnt} nulls.")

    invalid_types = set(df["type"].unique()) - {"Movie", "TV Show"}
    if invalid_types:
        raise ValueError(f"Validation failed: unexpected content types {invalid_types}")

    if (df["duration_value"] <= 0).any():
        raise ValueError("Validation failed: non-positive duration_value detected.")

    norm_titles = normalize_text_series(df["title"])
    dupe_count = int(
        df.assign(_t=norm_titles).duplicated(subset=["_t", "type", "release_year"]).sum()
    )
    if dupe_count > 0:
        raise ValueError(f"Validation failed: {dupe_count} semantic duplicates remain.")

    return {
        "status": "passed",
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "semantic_duplicates_remaining": dupe_count,
        "invalid_types": [],
    }


def export_cleaned_dataset(
    df: pd.DataFrame,
    output_path: str | Path = DEFAULT_CLEANED_PATH,
    raw_path: str | Path = DEFAULT_RAW_PATH,
) -> Path:
    """Safely export the cleaned dataset to CSV without ever overwriting the raw source file.

    Args:
        df: Validated cleaned DataFrame.
        output_path: Target CSV destination path.
        raw_path: Original raw dataset path (protected from overwrite).

    Returns:
        Resolved Path to the exported CSV file.

    Raises:
        ValueError: If `output_path` points to the same file as `raw_path`.
    """
    out_file = Path(output_path).resolve()
    raw_file = Path(raw_path).resolve()
    if out_file == raw_file:
        raise ValueError(f"Refusing to overwrite original raw dataset: {raw_file}")

    out_file.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_file, index=False, encoding="utf-8")
    return out_file


def clean_netflix_data(
    raw_path: str | Path = DEFAULT_RAW_PATH,
    output_path: str | Path = DEFAULT_CLEANED_PATH,
    save_output: bool = True,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Run the full preprocessing pipeline: load, inspect, clean, deduplicate, impute, enrich, validate, export.

    Args:
        raw_path: Source CSV file path.
        output_path: Destination CSV path for cleaned dataset.
        save_output: Whether to persist the cleaned CSV to disk.

    Returns:
        Tuple of (cleaned DataFrame, structured pipeline audit report).
    """
    raw_df = load_dataset(raw_path)
    initial_info = inspect_dataset_info(raw_df)
    text_cleaned_df = clean_text_columns(raw_df)
    deduped_df, dedup_audit = remove_duplicates(text_cleaned_df)
    imputed_df, missing_audit = handle_missing_values(deduped_df)
    enriched_df = engineer_features(imputed_df)
    cleaned_df = correct_data_types(enriched_df)
    validation_report = validate_cleaned_dataset(cleaned_df)

    exported_path = None
    if save_output:
        exported_path = str(export_cleaned_dataset(cleaned_df, output_path=output_path, raw_path=raw_path))

    summary = {
        "raw_shape": list(raw_df.shape),
        "cleaned_shape": list(cleaned_df.shape),
        "initial_inspection": initial_info,
        "deduplication": dedup_audit,
        "missing_values": missing_audit,
        "validation": validation_report,
        "engineered_columns": [
            col for col in cleaned_df.columns if col not in raw_df.columns
        ],
        "output_path": exported_path,
    }
    return cleaned_df, summary


if __name__ == "__main__":
    cleaned, report = clean_netflix_data()
    print(f"Validation: {report['validation']['status'].upper()}")
    print(f"Cleaned dataset saved: {report['cleaned_shape'][0]} rows x {report['cleaned_shape'][1]} cols")
    print(f"Duplicates removed: {report['deduplication']['semantic_duplicates_removed']}")
    print(f"Shifted duration rows repaired: {report['missing_values']['shifted_rows_repaired']}")
