"""Comprehensive dataset understanding and data quality assessment module (Milestone 2)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from Backend.preprocessing.remove_duplicates import normalize_text_series

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RAW_PATH = PROJECT_ROOT / "Backend" / "data" / "netflix_movies.csv"
DEFAULT_REPORT_PATH = PROJECT_ROOT / "Backend" / "outputs" / "data_quality_report.json"


def assess_dataset_quality(
    csv_path: str | Path = DEFAULT_RAW_PATH,
    save_report_path: str | Path | None = DEFAULT_REPORT_PATH,
) -> dict[str, Any]:
    """Run a full Pandas/NumPy data quality assessment on the raw Netflix CSV.

    Inspects shape, schema, head/tail records, missing values (overall & by type),
    exact and semantic duplicates, unique values, numeric/categorical summaries,
    format inconsistencies, invalid/unusual values, and text encoding anomalies.

    Args:
        csv_path: Path to the raw CSV file.
        save_report_path: Optional JSON output path for the structured assessment.

    Returns:
        Structured dictionary of all dataset quality metrics and findings.
    """
    path = Path(csv_path)
    df = pd.read_csv(path)

    # 1. Shape, columns, dtypes, head/tail
    schema = [
        {"column": col, "dtype": str(dtype)} for col, dtype in df.dtypes.items()
    ]
    head_5 = df.head(5).fillna("NaN").to_dict(orient="records")
    tail_5 = df.tail(5).fillna("NaN").to_dict(orient="records")

    # 2. Missing values & unique values
    missing_summary = []
    for col in df.columns:
        miss_cnt = int(df[col].isna().sum())
        missing_summary.append(
            {
                "column": col,
                "missing_count": miss_cnt,
                "missing_pct": round(float(miss_cnt / len(df) * 100), 3),
                "non_null_count": int(df[col].notna().sum()),
                "unique_values": int(df[col].nunique(dropna=True)),
            }
        )

    missing_by_type = {}
    for ctype, grp in df.groupby("type"):
        missing_by_type[ctype] = {
            col: int(grp[col].isna().sum())
            for col in ["director", "cast", "country", "date_added", "rating", "duration"]
        }

    # 3. Duplicate detection
    exact_dupes = int(df.duplicated().sum())
    norm_title = normalize_text_series(df["title"])
    semantic_mask = df.assign(_t=norm_title).duplicated(
        subset=["_t", "type", "release_year"], keep=False
    )
    semantic_pairs = (
        df.loc[semantic_mask, ["show_id", "type", "title", "release_year", "director", "country"]]
        .fillna("NaN")
        .sort_values(["title", "show_id"])
        .to_dict(orient="records")
    )

    # 4. Numerical & categorical column summaries
    num_desc = df.describe(include=[np.number]).round(2).to_dict()
    cat_desc = df.describe(include=["object", "string"]).to_dict()

    # 5. Format checks: date_added & duration
    raw_dates = df["date_added"].dropna().astype(str)
    date_ws_count = int((raw_dates != raw_dates.str.strip()).sum())
    parsed_dates = pd.to_datetime(raw_dates.str.strip(), errors="coerce")
    unparsed_dates = int(parsed_dates.isna().sum())

    dur_series = df["duration"].dropna().astype(str).str.strip()
    valid_dur_pattern = re.compile(r"^\d+\s+(min|Seasons?)$")
    valid_dur_count = int(dur_series.str.match(valid_dur_pattern).sum())

    movie_units = (
        df.loc[df["type"] == "Movie", "duration"]
        .dropna()
        .astype(str)
        .str.extract(r"\d+\s+(.+)")[0]
        .value_counts()
        .to_dict()
    )
    tv_units = (
        df.loc[df["type"] == "TV Show", "duration"]
        .dropna()
        .astype(str)
        .str.extract(r"\d+\s+(.+)")[0]
        .value_counts()
        .to_dict()
    )

    # 6. Invalid & unusual values
    shifted_mask = df["duration"].isna() & df["rating"].astype("string").str.contains(
        r"\d+\s*min", case=False, na=False
    )
    shifted_records = (
        df.loc[shifted_mask, ["show_id", "type", "title", "rating", "duration"]]
        .fillna("NaN")
        .to_dict(orient="records")
    )

    null_rating_records = (
        df.loc[df["rating"].isna(), ["show_id", "type", "title", "release_year", "duration"]]
        .fillna("NaN")
        .to_dict(orient="records")
    )

    null_date_records = (
        df.loc[df["date_added"].isna(), ["show_id", "type", "title", "release_year"]]
        .fillna("NaN")
        .to_dict(orient="records")
    )

    full_parsed_dates = pd.to_datetime(df["date_added"].astype("string").str.strip(), errors="coerce")
    neg_lag_mask = (full_parsed_dates.dt.year - df["release_year"]) < 0
    neg_lag_count = int(neg_lag_mask.sum())

    movie_mins = pd.to_numeric(
        df.loc[df["type"] == "Movie", "duration"].astype("string").str.extract(r"^(\d+)\s+min$")[0],
        errors="coerce",
    )
    short_outliers = int((movie_mins < 15).sum())
    long_outliers = int((movie_mins > 240).sum())

    # 7. Encoding & whitespace anomalies across string columns
    encoding_checks = []
    for col in df.select_dtypes(include=["object", "string"]).columns:
        s = df[col].dropna().astype(str)
        encoding_checks.append(
            {
                "column": col,
                "leading_or_trailing_whitespace": int((s != s.str.strip()).sum()),
                "non_breaking_spaces_u00a0": int(s.str.contains("\u00a0", regex=False).sum()),
                "replacement_chars_ufffd": int(s.str.contains("\ufffd", regex=False).sum()),
                "non_ascii_records": int(s.str.contains(r"[^\x00-\x7f]", regex=True).sum()),
            }
        )

    report = {
        "dataset_path": str(path),
        "shape": {"rows": int(df.shape[0]), "columns": int(df.shape[1])},
        "columns": df.columns.tolist(),
        "schema": schema,
        "head_5": head_5,
        "tail_5": tail_5,
        "missing_and_unique_summary": missing_summary,
        "missing_by_type": missing_by_type,
        "duplicates": {
            "exact_row_duplicates": exact_dupes,
            "semantic_duplicate_rows_involved": int(semantic_mask.sum()),
            "semantic_duplicate_pairs_count": int(
                df.assign(_t=norm_title).duplicated(subset=["_t", "type", "release_year"]).sum()
            ),
            "semantic_duplicate_records": semantic_pairs,
        },
        "numeric_summary": num_desc,
        "categorical_summary": {
            col: {k: str(v) for k, v in stats.items()} for col, stats in cat_desc.items()
        },
        "format_checks": {
            "date_added_with_whitespace": date_ws_count,
            "date_added_unparseable_after_strip": unparsed_dates,
            "date_added_min": parsed_dates.min().strftime("%Y-%m-%d"),
            "date_added_max": parsed_dates.max().strftime("%Y-%m-%d"),
            "duration_matching_expected_regex": valid_dur_count,
            "duration_non_null_total": int(len(dur_series)),
            "movie_duration_units": movie_units,
            "tv_duration_units": tv_units,
        },
        "anomalies_and_unusual_values": {
            "shifted_rating_duration_records": shifted_records,
            "null_rating_records": null_rating_records,
            "null_date_added_records": null_date_records,
            "negative_acquisition_lag_count": neg_lag_count,
            "movie_runtime_under_15m": short_outliers,
            "movie_runtime_over_240m": long_outliers,
        },
        "encoding_and_whitespace_checks": encoding_checks,
    }

    if save_report_path is not None:
        out_path = Path(save_report_path)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with out_path.open("w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, default=str)

    return report


def print_assessment_summary(report: dict[str, Any]) -> None:
    """Print a structured console summary of the data quality assessment."""
    print("=" * 72)
    print("NETFLIX DATASET QUALITY ASSESSMENT (MILESTONE 2)")
    print("=" * 72)
    print(f"Shape: {report['shape']['rows']:,} rows x {report['shape']['columns']} columns")
    print(f"Columns: {report['columns']}")
    print("\n--- Missing & Unique Summary ---")
    for row in report["missing_and_unique_summary"]:
        print(
            f"  {row['column']:14s} | missing={row['missing_count']:4d} ({row['missing_pct']:5.2f}%) "
            f"| unique={row['unique_values']:5d}"
        )
    print("\n--- Missing Counts by Format ---")
    for ctype, counts in report["missing_by_type"].items():
        print(f"  {ctype:8s}: {counts}")
    print("\n--- Duplicates & Anomalies ---")
    print(f"  Exact row duplicates        : {report['duplicates']['exact_row_duplicates']}")
    print(f"  Semantic duplicate pairs    : {report['duplicates']['semantic_duplicate_pairs_count']}")
    print(f"  Shifted rating/duration rows: {len(report['anomalies_and_unusual_values']['shifted_rating_duration_records'])}")
    print(f"  date_added whitespace rows  : {report['format_checks']['date_added_with_whitespace']}")
    print(f"  Negative acquisition lags   : {report['anomalies_and_unusual_values']['negative_acquisition_lag_count']}")
    print(f"  Movie runtimes <15m / >240m : {report['anomalies_and_unusual_values']['movie_runtime_under_15m']} / {report['anomalies_and_unusual_values']['movie_runtime_over_240m']}")


if __name__ == "__main__":
    assessment = assess_dataset_quality()
    print_assessment_summary(assessment)
