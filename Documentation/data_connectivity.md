 # Data Connectivity Documentation

## 1. End-to-End Integration Architecture
This project connects raw CSV data, Pandas preprocessing, Python analytical modules, a **Flask REST API**, and a **Chart.js / JavaScript Fetch API** frontend into one cohesive full-stack analytics application.

---

## 2. Stage-by-Stage Connectivity Breakdown

### Stage 1: CSV Dataset Loading
- `Backend/preprocessing/clean_data.py` -> `load_dataset()` loads `Backend/data/netflix_movies.csv` (`8,807` rows × `12` columns).
- Validates file existence, non-empty content, and all 12 required columns before downstream processing.
y- Raw CSV remains strictly read-only; `export_cleaned_dataset()` explicitly blocks overwritiyyyyyyyyyyyyyyng `Backend/data/netflix_movies.csv`.

### Stage 2: Pandas Preprocessing
- `clean_text_columns()`, `remove_duplicates()`, `handle_missing_values()`, `engineer_features()`, and `correct_data_types()` clean whitespace/encoding (`\u00a0`), remove 7 semantic duplicates, repair 3 shifted `rating`/`duration` records (`s5542`, `s5795`, `s5814`), impute missing categorical metadata as `'Unknown'`, and derive 21 analytical features.
- Outputs the validated master file `Backend/outputs/cleaned_netflix_data.csv` (`8,800` rows × `33` columns).

### Stage 3: Analytical Processing
- `Backend/analysis/` executes five single-responsibility modules (`exploratory_data_analysis.py`, `content_analysis.py`, `country_analysis.py`, `genre_analysis.py`, `yearly_analysis.py`).
- Multi-value fields (`country`, `listed_in`, `director`, `cast`) are tokenized via `explode_csv_column()` before computing group aggregations, NumPy percentiles, and cross-tabulations.

### Stage 4: Flask API Connectivity (`Backend/app.py`)
- `create_app()` loads `Backend/outputs/cleaned_netflix_data.csv` once on startup via `load_cleaned_catalog()` and serves `Frontend/index.html` at `/`.
- Each `/api/*` endpoint applies `apply_catalog_filters(df, request.args)` to slice the DataFrame dynamically based on active user filters (`type`, `segment`, `country`, `genre`, `year_added`, `search`) and runs the corresponding Python analysis function live.
- `@app.after_request` attaches `Access-Control-Allow-Origin: *` on `/api/*` routes, while `@app.errorhandler` returns structured JSON for `400`, `404`, and `500` errors.

| Endpoint | Analytical Source | Purpose |
|---|---|---|
| `GET /api/health` | `cleaned_netflix_data.csv` | Server health & loaded row/column counts |
| `GET /api/filters` | `_split_count_options()` | Dropdown options for Segment, Country, Genre, Year Added |
| `GET /api/overview` | `run_exploratory_analysis()` | Total Content, Movies, TV Shows, Countries, Genres KPIs |
| `GET /api/content-types` | `run_content_analysis()` | Movies vs. TV Shows counts & shares |
| `GET /api/countries` | `run_country_analysis()` | Top 10 producing countries, format ratios, co-productions |
| `GET /api/genres` | `run_genre_analysis()` | Top genres overall and Movie vs. TV comparisons |
| `GET /api/yearly-trends` | `run_yearly_analysis()` | Release trends (`2000–2021`), addition trends, seasonality, lag |
| `GET /api/ratings` | `run_content_analysis()` | Maturity rating & audience segment distributions |
| `GET /api/durations` | `run_content_analysis()` | Movie duration histogram/stats & TV season distribution |
| `GET /api/directors` | `run_exploratory_analysis()` | Top 10 directors & credit coverage |
| `GET /api/titles` | Pandas `sort_values()` + slice | Paginated, sortable Catalog Explorer rows |
| `GET /api/export` | `io.StringIO` CSV stream | Downloads active filtered slice as CSV |
| `GET /api/charts` | `Frontend/assets/charts/` | Lists the 12 synchronized Matplotlib/Seaborn PNGs |

### Stage 5: JSON Data Transfer
- Flask serializes Python dictionaries/lists directly to `application/json` using `flask.jsonify()`.
- Missing integer values are normalized (`None` -> JSON `null`) so JavaScript never receives `NaN` tokens.

### Stage 6: JavaScript Fetch API (`Frontend/js/dashboard.js`)
- `ApiClient` encapsulates all HTTP transport logic (`baseUrl`, `buildQueryString()`, `fetchJson()`, and typed endpoint methods), cleanly separated from UI presentation.
- On initialization, `initDashboard()` fetches `/api/filters` and `/api/charts`, then `refreshDashboard()` executes `Promise.all([...])` across `/api/overview`, `/api/content-types`, `/api/countries`, `/api/genres`, `/api/yearly-trends`, `/api/ratings`, `/api/durations`, `/api/directors`, and `/api/titles`.
- Any network failure or non-2xx JSON error payload is caught by `ApiClient.fetchJson()` and displayed in `#statusBanner`.

### Stage 7: Frontend Chart Rendering
- Presentation functions (`updateKPIs`, `renderContentCharts`, `renderCountryCharts`, `renderGenreCharts`, `renderTrendCharts`, `renderRatingChart`, `renderDurationCharts`, `renderDirectorChart`, `renderInsights`, `renderTitlesTable`) destroy stale Chart.js instances and render fresh responsive `Chart.js 4.4.3` canvases inside fixed-height `.chart-box` wrappers (`maintainAspectRatio: false`).
- Clicking bars/lines in interactive charts updates the active filter dropdowns and triggers a live Flask API refresh.

---

## 3. Startup Commands
```bash
# Run full ETL + Charts + Flask Server
python main.py --serve

# Or start Flask directly (when cleaned_netflix_data.csv already exists)
python Backend/app.py
```
Open `http://127.0.0.1:5000` in a web browser.
