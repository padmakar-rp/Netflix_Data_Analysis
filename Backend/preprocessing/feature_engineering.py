"""Feature engineering module for temporal, duration, geographic, genre, and cast/director attributes."""

from __future__ import annotations

import pandas as pd

RATING_TO_SEGMENT: dict[str, str] = {
    "TV-Y": "Kids",
    "TV-Y7": "Kids",
    "TV-Y7-FV": "Kids",
    "G": "Kids",
    "TV-G": "Kids",
    "PG": "Teens & Family",
    "TV-PG": "Teens & Family",
    "PG-13": "Teens & Family",
    "TV-14": "Teens & Family",
    "R": "Adults & Mature",
    "TV-MA": "Adults & Mature",
    "NC-17": "Adults & Mature",
    "NR": "Unrated / Unknown",
    "UR": "Unrated / Unknown",
    "Unknown": "Unrated / Unknown",
}


def _require_columns(df: pd.DataFrame, required: tuple[str, ...]) -> None:
    """Validate that required columns exist on the DataFrame."""
    missing = [col for col in required if col not in df.columns]
    if missing:
        raise KeyError(f"Missing required column(s): {missing}")


def _normalize_delimited_text(series: pd.Series, unknown_label: str = "Unknown") -> pd.Series:
    """Normalize spacing around comma-separated items (e.g., 'India,  Canada' -> 'India, Canada')."""
    def _join_clean(val: object) -> str:
        if pd.isna(val):
            return unknown_label
        text = str(val).strip()
        if not text or text == unknown_label:
            return unknown_label
        parts = [part.strip() for part in text.split(",") if part.strip()]
        return ", ".join(parts) if parts else unknown_label

    return series.apply(_join_clean).astype("string")


def _count_csv_items(series: pd.Series, unknown_label: str = "Unknown") -> pd.Series:
    """Count comma-separated entries in a string column, returning 0 for unknown."""
    is_unknown = series.isna() | (series.str.strip() == unknown_label) | (series.str.strip() == "")
    counts = series.fillna("").str.split(",").apply(
        lambda items: sum(1 for item in items if item.strip())
    )
    return counts.where(~is_unknown, 0).astype("Int64")


def _extract_first_csv_item(series: pd.Series, unknown_label: str = "Unknown") -> pd.Series:
    """Extract the leading comma-separated value with whitespace trimmed."""
    extracted = series.fillna(unknown_label).str.split(",").str[0].str.strip()
    return extracted.replace("", unknown_label).astype("string")


def convert_date_columns(df: pd.DataFrame, date_col: str = "date_added") -> pd.DataFrame:
    """Convert raw string date column into standardized pandas datetime format.

    Args:
        df: Input DataFrame containing `date_col`.
        date_col: Name of the raw date column to parse.

    Returns:
        DataFrame with `date_added_parsed` (`datetime64[ns]`) column added.
    """
    _require_columns(df, (date_col,))
    result = df.copy()
    # Strip stray leading/trailing whitespace before parsing mixed month-day-year strings
    cleaned_dates = result[date_col].astype("string").str.strip()
    result["date_added_parsed"] = pd.to_datetime(cleaned_dates, errors="coerce")
    return result


def extract_year_and_month(df: pd.DataFrame) -> pd.DataFrame:
    """Extract addition year, month, quarter, release decade, and acquisition lag.

    Requires `date_added_parsed` (automatically calls `convert_date_columns` if absent)
    and `release_year`.

    Args:
        df: Input DataFrame.

    Returns:
        DataFrame enriched with temporal features.
    """
    _require_columns(df, ("release_year",))
    result = df.copy()
    if "date_added_parsed" not in result.columns:
        result = convert_date_columns(result)

    parsed_date = result["date_added_parsed"]
    result["year_added"] = parsed_date.dt.year.astype("Int64")
    result["month_added_num"] = parsed_date.dt.month.astype("Int64")
    result["month_added"] = parsed_date.dt.month_name().astype("string")
    result["added_quarter"] = parsed_date.dt.quarter.apply(
        lambda q: f"Q{int(q)}" if pd.notna(q) else pd.NA
    ).astype("string")

    # Clip at 0 so renewed multi-season series re-dated before latest season do not yield negative ages
    raw_lag = result["year_added"] - result["release_year"]
    result["content_age_at_addition"] = raw_lag.clip(lower=0).astype("Int64")
    result["is_recent_release"] = (raw_lag <= 1).fillna(False).astype(bool)
    result["release_decade"] = (((result["release_year"] // 10) * 10).astype(str) + "s").astype("string")
    return result


def separate_movie_duration_and_seasons(df: pd.DataFrame) -> pd.DataFrame:
    """Separate mixed `duration` strings into numeric movie minutes and TV show seasons.

    Args:
        df: Input DataFrame containing `duration` and `type`.

    Returns:
        DataFrame with `duration_value`, `duration_unit`, `movie_duration_min`,
        `tv_seasons`, and `duration_category` columns.
    """
    _require_columns(df, ("duration", "type"))
    result = df.copy()
    parts = result["duration"].astype("string").str.strip().str.extract(r"^(\d+)\s+(.+)$")

    result["duration_value"] = pd.to_numeric(parts[0], errors="coerce").astype("Int64")
    result["duration_unit"] = (
        parts[1]
        .str.strip()
        .replace({"Seasons": "Season", "seasons": "Season", "season": "Season"})
        .astype("string")
    )

    is_movie = result["type"] == "Movie"
    is_tv = result["type"] == "TV Show"

    result["movie_duration_min"] = result["duration_value"].where(is_movie).astype("Int64")
    result["tv_seasons"] = result["duration_value"].where(is_tv).astype("Int64")

    def _categorize_duration(row: pd.Series) -> str:
        val = row["duration_value"]
        if pd.isna(val):
            return "Unknown"
        if row["type"] == "Movie":
            if val < 60:
                return "Short (<60 min)"
            if val <= 120:
                return "Standard (60-120 min)"
            return "Long (>120 min)"
        if val == 1:
            return "1 Season"
        if val <= 3:
            return "2-3 Seasons"
        return "4+ Seasons"

    result["duration_category"] = result.apply(_categorize_duration, axis=1).astype("string")
    return result


def split_multiple_countries(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize comma-separated countries and extract primary market & co-production flags.

    Args:
        df: Input DataFrame containing `country`.

    Returns:
        DataFrame with cleaned `country`, `primary_country`, `country_count`,
        and `is_international_coproduction`.
    """
    _require_columns(df, ("country",))
    result = df.copy()
    result["country"] = _normalize_delimited_text(result["country"])
    result["primary_country"] = _extract_first_csv_item(result["country"])
    result["country_count"] = _count_csv_items(result["country"])
    result["is_international_coproduction"] = (result["country_count"] > 1).fillna(False).astype(bool)
    return result


def split_multiple_genres(df: pd.DataFrame) -> pd.DataFrame:
    """Standardize comma-separated genre tags and extract primary genre & tag count.

    Args:
        df: Input DataFrame containing `listed_in`.

    Returns:
        DataFrame with cleaned `listed_in`, `primary_genre`, and `genre_count`.
    """
    _require_columns(df, ("listed_in",))
    result = df.copy()
    result["listed_in"] = _normalize_delimited_text(result["listed_in"], unknown_label="Uncategorized")
    result["primary_genre"] = _extract_first_csv_item(result["listed_in"], unknown_label="Uncategorized")
    result["genre_count"] = _count_csv_items(result["listed_in"], unknown_label="Uncategorized")
    return result


def process_cast_and_directors(df: pd.DataFrame) -> pd.DataFrame:
    """Clean cast and director lists and derive cast size, director flag, and audience segment.

    Args:
        df: Input DataFrame containing `cast`, `director`, and `rating`.

    Returns:
        DataFrame with cleaned `cast` & `director`, plus `cast_count`,
        `has_director`, and `audience_segment`.
    """
    _require_columns(df, ("cast", "director", "rating"))
    result = df.copy()
    result["cast"] = _normalize_delimited_text(result["cast"])
    result["director"] = _normalize_delimited_text(result["director"])
    result["cast_count"] = _count_csv_items(result["cast"])
    result["has_director"] = (result["director"].str.strip() != "Unknown").astype(bool)
    result["audience_segment"] = (
        result["rating"].map(RATING_TO_SEGMENT).fillna("Unrated / Unknown").astype("string")
    )
    return result


def engineer_features(df: pd.DataFrame) -> pd.DataFrame:
    """Apply all temporal, duration, country, genre, and cast/director transformations."""
    enriched = convert_date_columns(df)
    enriched = extract_year_and_month(enriched)
    enriched = separate_movie_duration_and_seasons(enriched)
    enriched = split_multiple_countries(enriched)
    enriched = split_multiple_genres(enriched)
    enriched = process_cast_and_directors(enriched)
    return enriched
