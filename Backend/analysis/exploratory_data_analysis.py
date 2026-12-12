"""General Exploratory Data Analysis (EDA) for the cleaned Netflix catalog."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from Backend.analysis import explode_csv_column


def _top_people(df: pd.DataFrame, column: str, top_n: int = 10) -> list[dict[str, Any]]:
    """Compute top recurring directors or cast members."""
    exploded = explode_csv_column(df, column)
    counts = exploded[column].value_counts().head(top_n)
    return [{"name": name, "title_count": int(cnt)} for name, cnt in counts.items()]


def run_exploratory_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Compute high-level KPIs, catalog coverage, and top contributors.

    Args:
        df: Cleaned and feature-engineered Netflix DataFrame.

    Returns:
        Dictionary of summary metrics and top-level distributions.
    """
    total_titles = int(len(df))
    type_counts = df["type"].value_counts().to_dict()
    movie_count = int(type_counts.get("Movie", 0))
    tv_count = int(type_counts.get("TV Show", 0))

    valid_dates = df["year_added"].dropna()
    date_min = df["date_added_parsed"].min()
    date_max = df["date_added_parsed"].max()

    unique_countries = explode_csv_column(df, "country")["country"].nunique()
    unique_genres = explode_csv_column(df, "listed_in")["listed_in"].nunique()

    movie_durations = df.loc[df["type"] == "Movie", "movie_duration_min"].dropna().to_numpy(dtype=float)
    tv_seasons = df.loc[df["type"] == "TV Show", "tv_seasons"].dropna().to_numpy(dtype=float)
    lag_series = df["content_age_at_addition"].dropna().to_numpy(dtype=float)

    return {
        "kpis": {
            "total_titles": total_titles,
            "movie_count": movie_count,
            "tv_show_count": tv_count,
            "movie_pct": round((movie_count / total_titles) * 100, 2) if total_titles else 0.0,
            "tv_show_pct": round((tv_count / total_titles) * 100, 2) if total_titles else 0.0,
            "unique_countries": int(unique_countries),
            "unique_genres": int(unique_genres),
            "release_year_min": int(df["release_year"].min()) if total_titles else None,
            "release_year_max": int(df["release_year"].max()) if total_titles else None,
            "date_added_min": date_min.strftime("%Y-%m-%d") if pd.notna(date_min) else None,
            "date_added_max": date_max.strftime("%Y-%m-%d") if pd.notna(date_max) else None,
            "titles_with_date_added": int(valid_dates.shape[0]),
            "avg_movie_duration_min": round(float(np.mean(movie_durations)), 1)
            if movie_durations.size
            else 0.0,
            "median_movie_duration_min": float(np.median(movie_durations))
            if movie_durations.size
            else 0.0,
            "p90_movie_duration_min": float(np.percentile(movie_durations, 90))
            if movie_durations.size
            else 0.0,
            "avg_tv_seasons": round(float(np.mean(tv_seasons)), 2)
            if tv_seasons.size
            else 0.0,
            "median_acquisition_lag_years": float(np.median(lag_series))
            if lag_series.size
            else 0.0,
            "avg_acquisition_lag_years": round(float(np.mean(lag_series)), 2)
            if lag_series.size
            else 0.0,
        },
        "top_directors": _top_people(df, "director", top_n=10),
        "top_cast": _top_people(df, "cast", top_n=10),
        "metadata_completeness": {
            "known_director_pct": round(float((df["director"] != "Unknown").mean() * 100), 2),
            "known_cast_pct": round(float((df["cast"] != "Unknown").mean() * 100), 2),
            "known_country_pct": round(float((df["country"] != "Unknown").mean() * 100), 2),
        },
    }


if __name__ == "__main__":
    from pathlib import Path
    cleaned_csv = Path(__file__).resolve().parents[2] / "Backend" / "outputs" / "cleaned_netflix_data.csv"
    catalog_df = pd.read_csv(cleaned_csv)
    catalog_df["date_added_parsed"] = pd.to_datetime(catalog_df["date_added_parsed"], errors="coerce")
    eda_res = run_exploratory_analysis(catalog_df)
    print("EDA KPIs:", eda_res["kpis"])
    print("Top 5 Directors:", eda_res["top_directors"][:5])
    print("Top 5 Cast:", eda_res["top_cast"][:5])
