"""Duplicate detection and removal for Netflix catalog records."""

from __future__ import annotations

from typing import Any

import pandas as pd


def normalize_text_series(series: pd.Series) -> pd.Series:
    """Normalize whitespace (including non-breaking spaces) and case for comparison."""
    return (
        series.astype("string")
        .str.replace("\u00a0", " ", regex=False)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
        .str.lower()
    )


def remove_duplicates(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Remove exact and semantic catalog duplicates from the Netflix dataset.

    Because `show_id` is unique per row, naive `df.duplicated()` misses duplicate
    titles assigned separate IDs (e.g., case or trailing whitespace variants).
    This function:
      1. Drops any exact full-row duplicates.
      2. Deduplicates on normalized `(title, type, release_year)`, retaining the
         record with the fewest missing metadata fields.

    Args:
        df: Input Netflix catalog DataFrame.

    Returns:
        Tuple of (deduplicated DataFrame, duplicate-removal audit dictionary).
    """
    initial_rows = len(df)
    exact_dupes = int(df.duplicated().sum())
    result = df.drop_duplicates().copy()

    result["_title_norm"] = normalize_text_series(result["title"])
    result["_null_score"] = result.isna().sum(axis=1)

    # Sort so the most complete record appears first before drop_duplicates
    result = result.sort_values(
        by=["_title_norm", "type", "release_year", "_null_score", "show_id"],
        ascending=[True, True, True, True, True],
    )

    semantic_dupe_mask = result.duplicated(
        subset=["_title_norm", "type", "release_year"], keep="first"
    )
    removed_titles = result.loc[semantic_dupe_mask, ["show_id", "title", "type", "release_year"]].to_dict(
        orient="records"
    )

    result = (
        result.loc[~semantic_dupe_mask]
        .drop(columns=["_title_norm", "_null_score"])
        .sort_index()
        .reset_index(drop=True)
    )

    audit = {
        "initial_rows": initial_rows,
        "exact_duplicates_removed": exact_dupes,
        "semantic_duplicates_removed": len(removed_titles),
        "removed_records": removed_titles,
        "final_rows": len(result),
    }
    return result, audit
