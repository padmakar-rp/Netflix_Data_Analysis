"""Missing value handling and column-shift repair for Netflix catalog data."""

from __future__ import annotations

import re
from typing import Any

import numpy as np
import pandas as pd

_DURATION_IN_RATING_PATTERN = re.compile(r"^\d+\s*min$", re.IGNORECASE)

TEXT_IMPUTE_DEFAULTS: dict[str, str] = {
    "director": "Unknown",
    "cast": "Unknown",
    "country": "Unknown",
    "rating": "Unknown",
}


def fix_shifted_rating_duration(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Repair rows where movie duration was mistakenly placed in the rating column.

    In the raw Netflix catalog, three stand-up specials store runtime strings
    (e.g., '74 min') inside `rating` while `duration` is null. This function
    moves those values to `duration` and sets `rating` to NaN for standard
    imputation downstream.

    Args:
        df: Input DataFrame containing `rating` and `duration` columns.

    Returns:
        Tuple of (repaired DataFrame, audit dictionary with repaired show_ids).
    """
    result = df.copy()
    rating_str = result["rating"].astype("string").str.strip()
    shifted_mask = result["duration"].isna() & rating_str.str.match(
        _DURATION_IN_RATING_PATTERN, na=False
    )

    repaired_ids = result.loc[shifted_mask, "show_id"].tolist()
    if shifted_mask.any():
        result.loc[shifted_mask, "duration"] = rating_str.loc[shifted_mask]
        result.loc[shifted_mask, "rating"] = np.nan

    audit = {
        "shifted_rows_repaired": int(shifted_mask.sum()),
        "repaired_show_ids": repaired_ids,
    }
    return result, audit


def handle_missing_values(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Resolve missing values across catalog attributes cleanly and transparently.

    - Repairs shifted rating/duration values first.
    - Imputes categorical metadata columns (`director`, `cast`, `country`, `rating`)
      with `'Unknown'` so missing records remain distinguishable from explicit `'NR'`.
    - Fills any remaining missing `duration` using type-aware fallbacks.
    - Preserves `date_added` nulls as `NaT` (logged explicitly) rather than inventing dates.

    Args:
        df: Raw or deduplicated Netflix catalog DataFrame.

    Returns:
        Tuple of (cleaned DataFrame, missing-value audit dictionary).
    """
    missing_before = {col: int(cnt) for col, cnt in df.isna().sum().items() if cnt > 0}

    result, shift_audit = fix_shifted_rating_duration(df)

    for col, fill_val in TEXT_IMPUTE_DEFAULTS.items():
        if col in result.columns:
            result[col] = result[col].fillna(fill_val)

    # Defensive fallback in case external CSV updates contain missing duration rows
    if result["duration"].isna().any():
        movie_mask = result["duration"].isna() & (result["type"] == "Movie")
        tv_mask = result["duration"].isna() & (result["type"] == "TV Show")
        result.loc[movie_mask, "duration"] = "0 min"
        result.loc[tv_mask, "duration"] = "1 Season"

    missing_after = {col: int(cnt) for col, cnt in result.isna().sum().items() if cnt > 0}

    audit = {
        "missing_before": missing_before,
        "missing_after": missing_after,
        **shift_audit,
    }
    return result, audit
