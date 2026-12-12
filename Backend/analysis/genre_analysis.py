"""Genre distribution, format specialization, and co-occurrence analytics."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import Any

import pandas as pd

from Backend.analysis import explode_csv_column


def run_genre_analysis(df: pd.DataFrame, top_n: int = 15) -> dict[str, Any]:
    """Analyze overall genres, format-specific top genres, multi-genre depth, and pairs.

    Args:
        df: Cleaned Netflix DataFrame.
        top_n: Number of top genres to return.

    Returns:
        Dictionary of genre metrics and rankings.
    """
    exploded = explode_csv_column(df, "listed_in")
    overall_counts = exploded["listed_in"].value_counts()
    by_type = pd.crosstab(exploded["listed_in"], exploded["type"])

    top_genres = []
    for genre, total in overall_counts.head(top_n).items():
        top_genres.append(
            {
                "genre": genre,
                "total": int(total),
                "movies": int(by_type.loc[genre].get("Movie", 0)),
                "tv_shows": int(by_type.loc[genre].get("TV Show", 0)),
                "title_coverage_pct": round((total / len(df)) * 100, 2),
            }
        )

    movie_genres = [
        {"genre": g, "count": int(c)}
        for g, c in exploded[exploded["type"] == "Movie"]["listed_in"]
        .value_counts()
        .head(10)
        .items()
    ]
    tv_genres = [
        {"genre": g, "count": int(c)}
        for g, c in exploded[exploded["type"] == "TV Show"]["listed_in"]
        .value_counts()
        .head(10)
        .items()
    ]

    genre_count_dist = [
        {
            "genre_count": int(cnt),
            "titles": int(num),
            "share_pct": round((num / len(df)) * 100, 2),
        }
        for cnt, num in df["genre_count"].value_counts().sort_index().items()
    ]

    pair_counter: Counter[tuple[str, str]] = Counter()
    for listed in df["listed_in"].dropna():
        items = sorted({item.strip() for item in str(listed).split(",") if item.strip()})
        if len(items) >= 2:
            for pair in combinations(items, 2):
                pair_counter[pair] += 1

    top_genre_pairs = [
        {"pair": f"{a} + {b}", "count": int(cnt)}
        for (a, b), cnt in pair_counter.most_common(10)
    ]

    return {
        "total_unique_genres": int(overall_counts.shape[0]),
        "top_genres": top_genres,
        "top_movie_genres": movie_genres,
        "top_tv_genres": tv_genres,
        "genre_count_distribution": genre_count_dist,
        "top_genre_pairs": top_genre_pairs,
    }
