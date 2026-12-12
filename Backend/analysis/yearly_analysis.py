"""Temporal growth, seasonality, and content acquisition lag analytics."""

from __future__ import annotations

from typing import Any

import pandas as pd

MONTH_ORDER = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]


def run_yearly_analysis(df: pd.DataFrame) -> dict[str, Any]:
    """Analyze annual additions, monthly/quarterly seasonality, and acquisition lag.

    Args:
        df: Cleaned Netflix DataFrame.

    Returns:
        Dictionary of time-series, seasonality, release-decade, and freshness metrics.
    """
    dated_df = df[df["year_added"].notna()].copy()
    dated_df["year_added_int"] = dated_df["year_added"].astype(int)

    yearly_crosstab = (
        pd.crosstab(dated_df["year_added_int"], dated_df["type"])
        .reindex(columns=["Movie", "TV Show"], fill_value=0)
        .sort_index()
    )
    yearly_crosstab["Total"] = yearly_crosstab["Movie"] + yearly_crosstab["TV Show"]
    yearly_crosstab["yoy_growth_pct"] = (
        yearly_crosstab["Total"].pct_change().mul(100).round(2)
    )

    yearly_additions = []
    for year, row in yearly_crosstab.iterrows():
        total = int(row["Total"])
        movies = int(row["Movie"])
        tv_shows = int(row["TV Show"])
        yoy = row["yoy_growth_pct"]
        yearly_additions.append(
            {
                "year": int(year),
                "total": total,
                "movies": movies,
                "tv_shows": tv_shows,
                "tv_share_pct": round((tv_shows / total) * 100, 2) if total else 0.0,
                "yoy_growth_pct": None if pd.isna(yoy) else float(yoy),
            }
        )

    if not yearly_crosstab.empty:
        peak_row = yearly_crosstab["Total"].idxmax()
        peak_year = {"year": int(peak_row), "total": int(yearly_crosstab.loc[peak_row, "Total"])}
    else:
        peak_year = {"year": None, "total": 0}

    monthly_ct = (
        pd.crosstab(dated_df["month_added"], dated_df["type"])
        .reindex(index=MONTH_ORDER, columns=["Movie", "TV Show"], fill_value=0)
    )
    monthly_seasonality = []
    for month_idx, month_name in enumerate(MONTH_ORDER, start=1):
        movies = int(monthly_ct.loc[month_name, "Movie"])
        tv_shows = int(monthly_ct.loc[month_name, "TV Show"])
        monthly_seasonality.append(
            {
                "month_num": month_idx,
                "month": month_name,
                "total": movies + tv_shows,
                "movies": movies,
                "tv_shows": tv_shows,
            }
        )

    quarterly_counts = dated_df["added_quarter"].value_counts().reindex(["Q1", "Q2", "Q3", "Q4"], fill_value=0)
    quarterly_seasonality = [
        {
            "quarter": q,
            "total": int(cnt),
            "share_pct": round((cnt / len(dated_df)) * 100, 2),
        }
        for q, cnt in quarterly_counts.items()
    ]

    decade_ct = (
        pd.crosstab(df["release_decade"], df["type"])
        .reindex(columns=["Movie", "TV Show"], fill_value=0)
        .sort_index()
    )
    release_decades = [
        {
            "decade": dec,
            "total": int(row["Movie"] + row["TV Show"]),
            "movies": int(row["Movie"]),
            "tv_shows": int(row["TV Show"]),
        }
        for dec, row in decade_ct.iterrows()
    ]

    lag_by_type = {}
    for content_type in ("Movie", "TV Show"):
        series = dated_df.loc[dated_df["type"] == content_type, "content_age_at_addition"].dropna()
        if not series.empty:
            lag_by_type[content_type] = {
                "mean_years": round(float(series.mean()), 2),
                "median_years": float(series.median()),
                "p90_years": float(series.quantile(0.9)),
                "fresh_release_pct": round(
                    float(dated_df.loc[dated_df["type"] == content_type, "is_recent_release"].mean() * 100),
                    2,
                ),
            }
        else:
            lag_by_type[content_type] = {
                "mean_years": 0.0,
                "median_years": 0.0,
                "p90_years": 0.0,
                "fresh_release_pct": 0.0,
            }

    overall_fresh_pct = (
        round(float(dated_df["is_recent_release"].mean() * 100), 2) if not dated_df.empty else 0.0
    )

    release_year_counts = df["release_year"].value_counts()
    if not release_year_counts.empty:
        peak_rel_yr = int(release_year_counts.idxmax())
        peak_release_year = {
            "year": peak_rel_yr,
            "total": int(release_year_counts.loc[peak_rel_yr]),
        }
    else:
        peak_release_year = {"year": None, "total": 0}
    top_release_years = [
        {"year": int(yr), "total": int(cnt)}
        for yr, cnt in release_year_counts.head(10).items()
    ]

    recent_df = df[df["release_year"] >= 2000]
    rel_ct = (
        pd.crosstab(recent_df["release_year"], recent_df["type"])
        .reindex(columns=["Movie", "TV Show"], fill_value=0)
        .sort_index()
    )
    release_trends = [
        {
            "year": int(yr),
            "movies": int(row["Movie"]),
            "tv_shows": int(row["TV Show"]),
            "total": int(row["Movie"] + row["TV Show"]),
        }
        for yr, row in rel_ct.iterrows()
    ]

    return {
        "yearly_additions": yearly_additions,
        "peak_addition_year": peak_year,
        "peak_release_year": peak_release_year,
        "top_release_years": top_release_years,
        "release_trends": release_trends,
        "monthly_seasonality": monthly_seasonality,
        "quarterly_seasonality": quarterly_seasonality,
        "release_decades": release_decades,
        "acquisition_lag": {
            "overall_fresh_release_pct": overall_fresh_pct,
            "by_type": lag_by_type,
        },
    }
