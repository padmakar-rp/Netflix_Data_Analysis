"""Geographic distribution and international co-production analytics."""

from __future__ import annotations

from typing import Any

import pandas as pd

from Backend.analysis import explode_csv_column


def run_country_analysis(df: pd.DataFrame, top_n: int = 15) -> dict[str, Any]:
    """Analyze country production volume, format mix, and co-production trends.

    Args:
        df: Cleaned Netflix DataFrame.
        top_n: Number of top countries to highlight.

    Returns:
        Dictionary of geographic analytics and top-country breakdowns.
    """
    exploded = explode_csv_column(df, "country")
    country_totals = exploded["country"].value_counts()
    country_by_type = pd.crosstab(exploded["country"], exploded["type"])

    top_countries = []
    for country, total in country_totals.head(top_n).items():
        movies = int(country_by_type.loc[country].get("Movie", 0))
        tv_shows = int(country_by_type.loc[country].get("TV Show", 0))
        top_countries.append(
            {
                "country": country,
                "total": int(total),
                "movies": movies,
                "tv_shows": tv_shows,
                "movie_share_pct": round((movies / total) * 100, 2) if total else 0.0,
                "tv_share_pct": round((tv_shows / total) * 100, 2) if total else 0.0,
            }
        )

    known_country_df = df[df["country"] != "Unknown"]
    single_country_count = int((known_country_df["country_count"] == 1).sum())
    coproduction_count = int((known_country_df["country_count"] > 1).sum())
    unknown_country_count = int((df["country"] == "Unknown").sum())

    primary_counts = df[df["primary_country"] != "Unknown"]["primary_country"].value_counts()
    top_3_primary_share = (
        round(float(primary_counts.head(3).sum() / len(known_country_df) * 100), 2)
        if len(known_country_df)
        else 0.0
    )

    country_count_dist = [
        {
            "country_count": int(cnt),
            "titles": int(num),
            "share_pct": round((num / len(known_country_df)) * 100, 2) if len(known_country_df) else 0.0,
        }
        for cnt, num in known_country_df["country_count"].value_counts().sort_index().items()
    ]

    return {
        "total_unique_countries": int(country_totals.shape[0]),
        "top_countries": top_countries,
        "top_3_primary_share_of_known_pct": top_3_primary_share,
        "country_count_distribution": country_count_dist,
        "production_scope": {
            "single_country_titles": single_country_count,
            "coproduction_titles": coproduction_count,
            "unknown_country_titles": unknown_country_count,
            "coproduction_share_of_known_pct": round(
                (coproduction_count / len(known_country_df)) * 100, 2
            )
            if len(known_country_df)
            else 0.0,
        },
    }
