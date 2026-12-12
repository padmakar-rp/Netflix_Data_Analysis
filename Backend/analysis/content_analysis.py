"""Content composition, rating, audience segment, and duration analytics."""

from __future__ import annotations

from typing import Any

import pandas as pd


def run_content_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze content format split, maturity ratings, audience segments, and durations.

    Args:
        df: Cleaned Netflix DataFrame.

    Returns:
        Dictionary of content composition metrics and distributions.
    """
    type_counts = df["type"].value_counts()
    type_distribution = [
        {
            "type": content_type,
            "count": int(cnt),
            "share_pct": round((cnt / len(df)) * 100, 2),
        }
        for content_type, cnt in type_counts.items()
    ]

    rating_counts = df["rating"].value_counts()
    rating_by_type = pd.crosstab(df["rating"], df["type"])
    rating_distribution = []
    for rating, total in rating_counts.items():
        rating_distribution.append(
            {
                "rating": rating,
                "total": int(total),
                "share_pct": round((total / len(df)) * 100, 2),
                "movies": int(rating_by_type.loc[rating].get("Movie", 0)),
                "tv_shows": int(rating_by_type.loc[rating].get("TV Show", 0)),
            }
        )

    segment_counts = df["audience_segment"].value_counts()
    segment_by_type = pd.crosstab(df["audience_segment"], df["type"])
    audience_segments = [
        {
            "segment": seg,
            "total": int(cnt),
            "share_pct": round((cnt / len(df)) * 100, 2),
            "movies": int(segment_by_type.loc[seg].get("Movie", 0)),
            "tv_shows": int(segment_by_type.loc[seg].get("TV Show", 0)),
        }
        for seg, cnt in segment_counts.items()
    ]

    movies_df = df[df["type"] == "Movie"].copy()
    movie_dur = movies_df["movie_duration_min"].dropna().astype(float)
    if not movie_dur.empty:
        movie_stats = {
            "count": int(len(movie_dur)),
            "mean_min": round(float(movie_dur.mean()), 2),
            "median_min": float(movie_dur.median()),
            "std_min": round(float(movie_dur.std(ddof=0)), 2),
            "min_min": int(movie_dur.min()),
            "q1_min": float(movie_dur.quantile(0.25)),
            "q3_min": float(movie_dur.quantile(0.75)),
            "max_min": int(movie_dur.max()),
        }
    else:
        movie_stats = {
            "count": 0,
            "mean_min": 0.0,
            "median_min": 0.0,
            "std_min": 0.0,
            "min_min": 0,
            "q1_min": 0.0,
            "q3_min": 0.0,
            "max_min": 0,
        }

    movie_bucket_order = ["Short (<60 min)", "Standard (60-120 min)", "Long (>120 min)"]
    movie_bucket_counts = movies_df["duration_category"].value_counts()
    movie_duration_buckets = [
        {
            "bucket": bucket,
            "count": int(movie_bucket_counts.get(bucket, 0)),
            "share_pct": round((movie_bucket_counts.get(bucket, 0) / len(movies_df)) * 100, 2)
            if len(movies_df)
            else 0.0,
        }
        for bucket in movie_bucket_order
    ]

    # Fine-grained runtime histogram bins matching frontend chart
    hist_bins = [
        ("<60m", int((movie_dur < 60).sum())),
        ("60-89m", int(((movie_dur >= 60) & (movie_dur < 90)).sum())),
        ("90-119m", int(((movie_dur >= 90) & (movie_dur < 120)).sum())),
        ("120-149m", int(((movie_dur >= 120) & (movie_dur < 150)).sum())),
        ("150m+", int((movie_dur >= 150).sum())),
    ]
    movie_duration_histogram = [{"label": lbl, "count": cnt} for lbl, cnt in hist_bins]

    movie_decade_dur = (
        movies_df.groupby("release_decade")["movie_duration_min"]
        .agg(["count", "mean", "median"])
        .reset_index()
        .sort_values("release_decade")
    )
    movie_duration_by_decade = [
        {
            "decade": row["release_decade"],
            "count": int(row["count"]),
            "mean_min": round(float(row["mean"]), 1),
            "median_min": float(row["median"]),
        }
        for _, row in movie_decade_dur.iterrows()
    ]

    tv_df = df[df["type"] == "TV Show"].copy()
    season_counts = tv_df["tv_seasons"].dropna().astype(int).value_counts().sort_index()
    tv_season_distribution = [
        {
            "seasons": int(seasons),
            "label": f"{int(seasons)} Season" if int(seasons) == 1 else f"{int(seasons)} Seasons",
            "count": int(cnt),
            "share_pct": round((cnt / len(tv_df)) * 100, 2),
        }
        for seasons, cnt in season_counts.items()
    ]

    return {
        "type_distribution": type_distribution,
        "rating_distribution": rating_distribution,
        "audience_segments": audience_segments,
        "movie_duration_stats": movie_stats,
        "movie_duration_buckets": movie_duration_buckets,
        "movie_duration_histogram": movie_duration_histogram,
        "movie_duration_by_decade": movie_duration_by_decade,
        "tv_season_distribution": tv_season_distribution,
    }
