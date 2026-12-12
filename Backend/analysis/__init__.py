"""Analysis package for exploratory, content, country, genre, and yearly Netflix analytics."""

from __future__ import annotations

import pandas as pd


def explode_csv_column(
    df: pd.DataFrame, column: str, ignore_values: tuple[str, ...] = ("Unknown", "")
) -> pd.DataFrame:
    """Split and explode a comma-separated string column into normalized rows.

    Args:
        df: Source DataFrame.
        column: Column containing comma-delimited entries.
        ignore_values: Values to exclude after stripping whitespace.

    Returns:
        DataFrame with one row per non-ignored item in `column`.
    """
    subset = df.copy()
    subset[column] = subset[column].fillna("").astype(str).str.split(",")
    exploded = subset.explode(column)
    exploded[column] = exploded[column].str.strip()
    return exploded[~exploded[column].isin(ignore_values)].copy()
