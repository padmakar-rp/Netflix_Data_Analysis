"""End-to-end orchestration entry point for the Netflix Content Data Analytics pipeline."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import pandas as pd

from Backend.analysis.content_analysis import run_content_analysis
from Backend.analysis.country_analysis import run_country_analysis
from Backend.analysis.exploratory_data_analysis import run_exploratory_analysis
from Backend.analysis.genre_analysis import run_genre_analysis
from Backend.analysis.yearly_analysis import run_yearly_analysis
from Backend.preprocessing.clean_data import clean_netflix_data
from Backend.visualizations.generate_charts import generate_all_charts

PROJECT_ROOT = Path(__file__).resolve().parent
RAW_CSV_PATH = PROJECT_ROOT / "Backend" / "data" / "netflix_movies.csv"
CLEANED_CSV_PATH = PROJECT_ROOT / "Backend" / "outputs" / "cleaned_netflix_data.csv"
ANALYSIS_JSON_PATH = PROJECT_ROOT / "Backend" / "outputs" / "analysis_summary.json"
DASHBOARD_JSON_PATH = PROJECT_ROOT / "Frontend" / "assets" / "dashboard_data.json"


def _build_dashboard_records(df: pd.DataFrame) -> list[dict[str, Any]]:
    """Create a compact, frontend-ready list of title records for interactive filtering."""
    cols = [
        "show_id",
        "type",
        "title",
        "director",
        "primary_country",
        "country",
        "release_year",
        "year_added",
        "month_added",
        "rating",
        "audience_segment",
        "duration",
        "duration_value",
        "primary_genre",
        "listed_in",
        "content_age_at_addition",
        "description",
    ]
    subset = df[cols].copy()
    records = []
    for row in subset.itertuples(index=False):
        records.append(
            {
                "id": row.show_id,
                "type": row.type,
                "title": row.title,
                "director": row.director,
                "primary_country": row.primary_country,
                "country": row.country,
                "release_year": int(row.release_year),
                "year_added": None if pd.isna(row.year_added) else int(row.year_added),
                "month_added": None if pd.isna(row.month_added) else str(row.month_added),
                "rating": row.rating,
                "audience_segment": row.audience_segment,
                "duration": row.duration,
                "duration_value": None if pd.isna(row.duration_value) else int(row.duration_value),
                "primary_genre": row.primary_genre,
                "listed_in": row.listed_in,
                "lag": None if pd.isna(row.content_age_at_addition) else int(row.content_age_at_addition),
                "description": row.description,
            }
        )
    return records


def run_pipeline() -> dict[str, Any]:
    """Execute preprocessing, 5 analytical modules, chart generation, and JSON export."""
    print("=" * 68)
    print("NETFLIX MOVIES & TV SHOWS - DATA ANALYTICS PIPELINE")
    print("=" * 68)

    # 1. Preprocessing
    print("[1/4] Running data cleaning, deduplication, and feature engineering...")
    cleaned_df, prep_summary = clean_netflix_data(RAW_CSV_PATH, CLEANED_CSV_PATH, save_output=True)
    print(
        f"      Raw rows: {prep_summary['raw_shape'][0]:,} -> "
        f"Cleaned rows: {prep_summary['cleaned_shape'][0]:,} "
        f"({prep_summary['cleaned_shape'][1]} columns)"
    )

    # 2. Analysis
    print("[2/4] Running EDA, Content, Country, Genre, and Yearly analyses...")
    analysis_results = {
        "preprocessing": prep_summary,
        "eda": run_exploratory_analysis(cleaned_df),
        "content": run_content_analysis(cleaned_df),
        "country": run_country_analysis(cleaned_df, top_n=15),
        "genre": run_genre_analysis(cleaned_df, top_n=15),
        "yearly": run_yearly_analysis(cleaned_df),
    }

    ANALYSIS_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with ANALYSIS_JSON_PATH.open("w", encoding="utf-8") as fh:
        json.dump(analysis_results, fh, indent=2)

    # 3. Visualizations
    print("[3/4] Generating analytical charts and syncing to Frontend & Report...")
    charts = generate_all_charts(cleaned_df, analysis_results)
    print(f"      Generated {len(charts)} high-resolution charts.")

    # 4. Frontend Dashboard Payload
    print("[4/4] Exporting interactive dashboard JSON payload...")
    dashboard_payload = {
        "summary": analysis_results,
        "charts": charts,
        "records": _build_dashboard_records(cleaned_df),
    }
    DASHBOARD_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with DASHBOARD_JSON_PATH.open("w", encoding="utf-8") as fh:
        json.dump(dashboard_payload, fh, separators=(",", ":"))

    kpis = analysis_results["eda"]["kpis"]
    print("-" * 68)
    print(
        f"DONE | Titles: {kpis['total_titles']:,} | "
        f"Movies: {kpis['movie_count']:,} ({kpis['movie_pct']}%) | "
        f"TV Shows: {kpis['tv_show_count']:,} ({kpis['tv_show_pct']}%)"
    )
    print(
        f"     | Countries: {kpis['unique_countries']} | "
        f"Genres: {kpis['unique_genres']} | "
        f"Peak Year: {analysis_results['yearly']['peak_addition_year']['year']} "
        f"({analysis_results['yearly']['peak_addition_year']['total']:,} additions)"
    )
    print("=" * 68)
    return analysis_results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Netflix Content Data Analytics Pipeline")
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Start the Flask API & interactive dashboard server after running the pipeline.",
    )
    parser.add_argument("--port", type=int, default=5000, help="Port for Flask server (default: 5000)")
    args = parser.parse_args()

    run_pipeline()
    if args.serve:
        from Backend.app import create_app

        flask_app = create_app()
        print(f"Serving Flask dashboard at http://127.0.0.1:{args.port}")
        flask_app.run(host="127.0.0.1", port=args.port, debug=False)
