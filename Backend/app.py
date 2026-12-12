"""Flask REST API & static frontend server for Netflix Content Data Analytics."""

from __future__ import annotations

import io
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd
from flask import Flask, Response, jsonify, request, send_from_directory

from Backend.analysis.content_analysis import run_content_analysis
from Backend.analysis.country_analysis import run_country_analysis
from Backend.analysis.exploratory_data_analysis import run_exploratory_analysis
from Backend.analysis.genre_analysis import run_genre_analysis
from Backend.analysis.yearly_analysis import run_yearly_analysis
from Backend.preprocessing.clean_data import clean_netflix_data

CLEANED_CSV_PATH = PROJECT_ROOT / "Backend" / "outputs" / "cleaned_netflix_data.csv"
RAW_CSV_PATH = PROJECT_ROOT / "Backend" / "data" / "netflix_movies.csv"
FRONTEND_DIR = PROJECT_ROOT / "Frontend"
CHARTS_DIR = FRONTEND_DIR / "assets" / "charts"


class BadRequestError(ValueError):
    """Raised when an API client supplies invalid query parameters."""


def load_cleaned_catalog(csv_path: Path = CLEANED_CSV_PATH) -> pd.DataFrame:
    """Load the cleaned Netflix catalog CSV, generating it first if missing."""
    if not csv_path.exists():
        df, _ = clean_netflix_data(RAW_CSV_PATH, csv_path, save_output=True)
    else:
        df = pd.read_csv(csv_path)

    df["date_added_parsed"] = pd.to_datetime(df["date_added_parsed"], errors="coerce")
    for col in ("year_added", "month_added_num", "duration_value", "movie_duration_min", "tv_seasons", "content_age_at_addition"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").astype("Int64")

    for col in ("director", "cast", "country", "rating", "listed_in", "title", "type", "audience_segment", "primary_country", "primary_genre", "duration", "description"):
        if col in df.columns:
            df[col] = df[col].fillna("Unknown").astype(str)

    return df


def _split_count_options(series: pd.Series, exclude: tuple[str, ...] = ("Unknown", "")) -> list[dict[str, Any]]:
    """Aggregate sorted value counts for a comma-delimited column."""
    exploded = (
        series.fillna("")
        .astype(str)
        .str.split(",")
        .explode()
        .str.strip()
    )
    exploded = exploded[~exploded.isin(exclude)]
    counts = exploded.value_counts()
    return [{"name": str(name), "count": int(cnt)} for name, cnt in counts.items()]


def apply_catalog_filters(df: pd.DataFrame, args: Any) -> pd.DataFrame:
    """Filter the cleaned catalog DataFrame based on Flask request query arguments."""
    filtered = df

    content_type = (args.get("type") or "All").strip()
    if content_type != "All":
        if content_type not in ("Movie", "TV Show"):
            raise BadRequestError(f"Invalid 'type' parameter: {content_type}. Expected 'Movie', 'TV Show', or 'All'.")
        filtered = filtered[filtered["type"] == content_type]

    segment = (args.get("segment") or "All").strip()
    if segment != "All":
        filtered = filtered[filtered["audience_segment"] == segment]

    year_raw = (args.get("year_added") or "All").strip()
    if year_raw != "All":
        try:
            year_val = int(year_raw)
        except ValueError as exc:
            raise BadRequestError(f"Invalid 'year_added' parameter: {year_raw}. Must be an integer.") from exc
        filtered = filtered[filtered["year_added"] == year_val]

    country = (args.get("country") or "All").strip()
    if country != "All":
        mask = filtered["country"].str.split(",").apply(
            lambda items: any(item.strip() == country for item in items)
        )
        filtered = filtered[mask]

    genre = (args.get("genre") or "All").strip()
    if genre != "All":
        mask = filtered["listed_in"].str.split(",").apply(
            lambda items: any(item.strip() == genre for item in items)
        )
        filtered = filtered[mask]

    search = (args.get("search") or "").strip().lower()
    if search:
        haystack = (
            filtered["title"].str.lower()
            + " "
            + filtered["director"].str.lower()
            + " "
            + filtered["listed_in"].str.lower()
            + " "
            + filtered["country"].str.lower()
        )
        filtered = filtered[haystack.str.contains(search, regex=False, na=False)]

    return filtered


def create_app(catalog_df: pd.DataFrame | None = None) -> Flask:
    """Create and configure the Flask backend application."""
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
    df = catalog_df if catalog_df is not None else load_cleaned_catalog()

    @app.after_request
    def _add_api_headers(response: Response) -> Response:
        if request.path.startswith("/api/"):
            response.headers["Access-Control-Allow-Origin"] = "*"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type"
            response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
        return response

    @app.errorhandler(BadRequestError)
    def _handle_bad_request(err: BadRequestError) -> tuple[Response, int]:
        return jsonify({"error": str(err), "status": 400}), 400

    @app.errorhandler(404)
    def _handle_not_found(err: Exception) -> tuple[Response, int]:
        if request.path.startswith("/api/"):
            return jsonify({"error": f"Endpoint not found: {request.path}", "status": 404}), 404
        return jsonify({"error": "Resource not found", "status": 404}), 404

    @app.errorhandler(500)
    def _handle_server_error(err: Exception) -> tuple[Response, int]:
        return jsonify({"error": f"Internal server error: {err}", "status": 500}), 500

    @app.route("/")
    def serve_index() -> Response:
        """Serve the interactive frontend dashboard."""
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.route("/api/health", methods=["GET"])
    def api_health() -> Response:
        """Return API health and loaded dataset dimensions."""
        return jsonify(
            {
                "status": "ok",
                "total_records": int(len(df)),
                "columns": int(df.shape[1]),
                "dataset_source": str(CLEANED_CSV_PATH.name),
            }
        )

    @app.route("/api/filters", methods=["GET"])
    def api_filters() -> Response:
        """Return distinct filter dropdown metadata from the cleaned catalog."""
        segments = sorted(df["audience_segment"].dropna().unique().tolist())
        countries = _split_count_options(df["country"])[:60]
        genres = _split_count_options(df["listed_in"], exclude=("",))
        years = sorted(
            [int(y) for y in df["year_added"].dropna().unique().tolist()],
            reverse=True,
        )
        return jsonify(
            {
                "segments": segments,
                "countries": countries,
                "genres": genres,
                "years": years,
            }
        )

    @app.route("/api/overview", methods=["GET"])
    def api_overview() -> Response:
        """Return overall dashboard KPIs and metadata completeness."""
        filtered = apply_catalog_filters(df, request.args)
        eda_res = run_exploratory_analysis(filtered)
        return jsonify(
            {
                "catalog_total": int(len(df)),
                "filtered_total": int(len(filtered)),
                "kpis": eda_res["kpis"],
                "metadata_completeness": eda_res["metadata_completeness"],
            }
        )

    @app.route("/api/content-types", methods=["GET"])
    def api_content_types() -> Response:
        """Return Movie vs. TV Show distribution."""
        filtered = apply_catalog_filters(df, request.args)
        content_res = run_content_analysis(filtered)
        return jsonify(
            {
                "total": int(len(filtered)),
                "type_distribution": content_res["type_distribution"],
            }
        )

    @app.route("/api/countries", methods=["GET"])
    def api_countries() -> Response:
        """Return country-wise statistics and co-production analysis."""
        filtered = apply_catalog_filters(df, request.args)
        top_n = request.args.get("top_n", default=10, type=int) or 10
        country_res = run_country_analysis(filtered, top_n=max(1, min(top_n, 50)))
        return jsonify(country_res)

    @app.route("/api/genres", methods=["GET"])
    def api_genres() -> Response:
        """Return overall, Movie-specific, and TV-specific genre distributions."""
        filtered = apply_catalog_filters(df, request.args)
        top_n = request.args.get("top_n", default=10, type=int) or 10
        genre_res = run_genre_analysis(filtered, top_n=max(1, min(top_n, 50)))
        return jsonify(genre_res)

    @app.route("/api/yearly-trends", methods=["GET"])
    def api_yearly_trends() -> Response:
        """Return release-year trends, Netflix addition trends, seasonality, and lag."""
        filtered = apply_catalog_filters(df, request.args)
        yearly_res = run_yearly_analysis(filtered)
        return jsonify(yearly_res)

    @app.route("/api/ratings", methods=["GET"])
    def api_ratings() -> Response:
        """Return content maturity rating and audience segment distributions."""
        filtered = apply_catalog_filters(df, request.args)
        content_res = run_content_analysis(filtered)
        return jsonify(
            {
                "rating_distribution": content_res["rating_distribution"],
                "audience_segments": content_res["audience_segments"],
            }
        )

    @app.route("/api/durations", methods=["GET"])
    def api_durations() -> Response:
        """Return movie runtime statistics/histogram and TV show season distribution."""
        filtered = apply_catalog_filters(df, request.args)
        content_res = run_content_analysis(filtered)
        return jsonify(
            {
                "movie_duration_stats": content_res["movie_duration_stats"],
                "movie_duration_buckets": content_res["movie_duration_buckets"],
                "movie_duration_histogram": content_res["movie_duration_histogram"],
                "movie_duration_by_decade": content_res["movie_duration_by_decade"],
                "tv_season_distribution": content_res["tv_season_distribution"],
            }
        )

    @app.route("/api/directors", methods=["GET"])
    def api_directors() -> Response:
        """Return top directors, top cast members, and director credit coverage."""
        filtered = apply_catalog_filters(df, request.args)
        eda_res = run_exploratory_analysis(filtered)
        return jsonify(
            {
                "top_directors": eda_res["top_directors"],
                "top_cast": eda_res["top_cast"],
                "known_director_pct": eda_res["metadata_completeness"]["known_director_pct"],
            }
        )

    @app.route("/api/titles", methods=["GET"])
    def api_titles() -> Response:
        """Return paginated, sortable catalog records matching active filters."""
        filtered = apply_catalog_filters(df, request.args).copy()

        sort_by = request.args.get("sort_by", default="year_added")
        sort_dir = request.args.get("sort_dir", default="desc").lower()
        allowed_sort = {
            "title",
            "type",
            "primary_country",
            "release_year",
            "year_added",
            "rating",
            "duration",
        }
        if sort_by not in allowed_sort:
            sort_by = "year_added"

        ascending = sort_dir == "asc"
        filtered = filtered.sort_values(
            by=sort_by, ascending=ascending, na_position="last", kind="mergesort"
        )

        page = max(1, request.args.get("page", default=1, type=int) or 1)
        page_size = max(1, min(100, request.args.get("page_size", default=20, type=int) or 20))
        total = int(len(filtered))
        total_pages = max(1, (total + page_size - 1) // page_size)
        page = min(page, total_pages)

        start = (page - 1) * page_size
        slice_df = filtered.iloc[start : start + page_size]

        items = []
        for row in slice_df.itertuples(index=False):
            items.append(
                {
                    "id": row.show_id,
                    "type": row.type,
                    "title": row.title,
                    "director": row.director,
                    "primary_country": row.primary_country,
                    "country": row.country,
                    "release_year": int(row.release_year),
                    "year_added": None if pd.isna(row.year_added) else int(row.year_added),
                    "rating": row.rating,
                    "audience_segment": row.audience_segment,
                    "duration": row.duration,
                    "listed_in": row.listed_in,
                    "description": row.description,
                }
            )

        return jsonify(
            {
                "total": total,
                "page": page,
                "page_size": page_size,
                "total_pages": total_pages,
                "items": items,
            }
        )

    @app.route("/api/export", methods=["GET"])
    def api_export_csv() -> Response:
        """Download the currently filtered catalog slice as CSV."""
        filtered = apply_catalog_filters(df, request.args)
        export_cols = [
            "show_id",
            "type",
            "title",
            "director",
            "country",
            "release_year",
            "year_added",
            "rating",
            "duration",
            "listed_in",
        ]
        csv_buffer = io.StringIO()
        filtered[export_cols].to_csv(csv_buffer, index=False)
        return Response(
            csv_buffer.getvalue(),
            mimetype="text/csv",
            headers={
                "Content-Disposition": "attachment; filename=filtered_netflix_catalog.csv"
            },
        )

    @app.route("/api/charts", methods=["GET"])
    def api_charts() -> Response:
        """Return sorted list of generated PNG visualization filenames."""
        charts = sorted(p.name for p in CHARTS_DIR.glob("*.png")) if CHARTS_DIR.exists() else []
        return jsonify({"charts": charts})

    return app


app = create_app()

if __name__ == "__main__":
    print("Starting Netflix Analytics Flask API & Dashboard at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
