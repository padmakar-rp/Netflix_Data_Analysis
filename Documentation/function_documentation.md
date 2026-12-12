# Function-Level Technical Documentation

Every core Python function across orchestration, preprocessing, analysis, visualization, and the Flask REST API is documented below with its purpose, parameters, processing logic, return values, and dependencies.

---

## 1. Orchestration (`main.py`)

### `run_pipeline()`
- **Purpose:** Execute the complete end-to-end batch analytics pipeline from raw CSV ingestion to JSON and chart exports.
- **Input Parameters:** None (uses project-root constants `RAW_CSV_PATH`, `CLEANED_CSV_PATH`, `ANALYSIS_JSON_PATH`, `DASHBOARD_JSON_PATH`).
- **Processing Logic:**
  1. Calls `clean_netflix_data()` to clean, deduplicate, enrich, validate, and save `cleaned_netflix_data.csv`.
  2. Executes all 5 analysis modules (`run_exploratory_analysis`, `run_content_analysis`, `run_country_analysis`, `run_genre_analysis`, `run_yearly_analysis`).
  3. Writes combined metrics to `Backend/outputs/analysis_summary.json`.
  4. Calls `generate_all_charts()` to render and sync 12 PNG charts.
  5. Calls `_build_dashboard_records()` and writes `Frontend/assets/dashboard_data.json`.
- **Return Values:** `dict[str, Any]` containing `preprocessing`, `eda`, `content`, `country`, `genre`, and `yearly` results.
- **Dependencies:** `json`, `pathlib.Path`, `pandas`, `Backend.preprocessing.clean_data`, `Backend.analysis.*`, `Backend.visualizations.generate_charts`.

### `_build_dashboard_records(df)`
- **Purpose:** Convert the cleaned DataFrame into compact, JSON-serializable dictionaries.
- **Input Parameters:** `df: pd.DataFrame` (cleaned catalog DataFrame).
- **Processing Logic:** Selects 17 core columns, iterates rows with `itertuples(index=False)`, converts `pd.NA`/`NaN` integers to `None`, and formats record keys.
- **Return Values:** `list[dict[str, Any]]` (8,800 catalog objects).
- **Dependencies:** `pandas`.

---

## 2. Preprocessing Package (`Backend/preprocessing/`)

### `assess_dataset_quality(csv_path, save_report_path)` (`data_quality_assessment.py`)
- **Purpose:** Perform Milestone 2 data quality profiling on the raw Netflix CSV without modifying it.
- **Input Parameters:** `csv_path: str | Path = DEFAULT_RAW_PATH`, `save_report_path: str | Path | None = DEFAULT_REPORT_PATH`.
- **Processing Logic:** Reads raw CSV; inspects shape, schema, `head(5)`, `tail(5)`, missing counts overall & by `type`, exact vs. semantic duplicates, numeric/categorical `describe()`, `date_added` whitespace, `duration` regex compliance, shifted `rating`/`duration` rows, runtime outliers, and UTF-8 / `\u00a0` encoding checks; optionally writes `data_quality_report.json`.
- **Return Values:** `dict[str, Any]` structured quality report.
- **Dependencies:** `json`, `re`, `pathlib.Path`, `numpy`, `pandas`, `normalize_text_series`.

### `load_dataset(csv_path)` (`clean_data.py`, alias `load_raw_data`)
- **Purpose:** Safely load and validate the raw CSV schema.
- **Input Parameters:** `csv_path: str | Path = DEFAULT_RAW_PATH`.
- **Processing Logic:** Verifies file existence (`FileNotFoundError`), reads CSV with `pd.read_csv`, checks `not df.empty`, and verifies all 12 `REQUIRED_RAW_COLUMNS` exist (`ValueError`).
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pathlib.Path`, `pandas`.

### `inspect_dataset_info(df)` (`clean_data.py`)
- **Purpose:** Summarize dataset dimensions, types, missing counts, exact duplicates, and memory footprint.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Queries `df.shape`, `df.dtypes`, `df.isna().sum()`, `df.duplicated().sum()`, and `df.memory_usage(deep=True).sum()`.
- **Return Values:** `dict[str, Any]`.
- **Dependencies:** `pandas`.

### `clean_text_columns(df)` (`clean_data.py`, alias `normalize_string_columns`)
- **Purpose:** Standardize whitespace and non-breaking spaces across all text columns.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Selects `object`/`string` columns, casts to Pandas `string`, replaces `\u00a0` with `" "`, collapses repeated whitespace via `\s+`, strips ends, and converts empty strings back to `pd.NA`.
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pandas`.

### `remove_duplicates(df)` (`remove_duplicates.py`)
- **Purpose:** Eliminate exact and semantic catalog duplicates assigned separate `show_id` values.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Drops exact duplicates (`df.drop_duplicates()`), computes normalized lowercase title via `normalize_text_series()`, counts null fields per row (`_null_score`), sorts ascending by null count so the richest record ranks first, and deduplicates on `(_title_norm, type, release_year)` keeping `"first"`.
- **Return Values:** `tuple[pd.DataFrame, dict[str, Any]]` (deduplicated DataFrame + removal audit).
- **Dependencies:** `pandas`, `normalize_text_series`.

### `fix_shifted_rating_duration(df)` (`handle_missing_values.py`)
- **Purpose:** Repair column-shifted rows where movie runtime was placed inside `rating` while `duration` was null.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Matches rows where `duration.isna()` and `rating` satisfies `^\d+\s*min$` (`s5542`, `s5795`, `s5814`), copies the runtime string into `duration`, and sets `rating` to `np.nan`.
- **Return Values:** `tuple[pd.DataFrame, dict[str, Any]]`.
- **Dependencies:** `re`, `numpy`, `pandas`.

### `handle_missing_values(df)` (`handle_missing_values.py`)
- **Purpose:** Impute missing categorical metadata cleanly without dropping valid catalog rows.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Runs `fix_shifted_rating_duration()`, fills nulls in `director`, `cast`, `country`, and `rating` with `"Unknown"`, applies type-aware fallback if any `duration` remains null, and preserves missing `date_added` as `NaT`.
- **Return Values:** `tuple[pd.DataFrame, dict[str, Any]]`.
- **Dependencies:** `pandas`, `fix_shifted_rating_duration`.

### `convert_date_columns(df, date_col)` (`feature_engineering.py`)
- **Purpose:** Parse text dates into standardized Pandas datetime objects.
- **Input Parameters:** `df: pd.DataFrame`, `date_col: str = "date_added"`.
- **Processing Logic:** Validates column presence, trims whitespace, and parses via `pd.to_datetime(..., errors="coerce")` into `date_added_parsed`.
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pandas`.

### `extract_year_and_month(df)` (`feature_engineering.py`)
- **Purpose:** Derive temporal addition, decade, and content freshness features.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Extracts `year_added`, `month_added_num`, `month_added`, `added_quarter`; computes `content_age_at_addition` clipped at `0`; flags `is_recent_release` (`lag <= 1`); derives `release_decade`.
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pandas`, `convert_date_columns`.

### `separate_movie_duration_and_seasons(df)` (`feature_engineering.py`)
- **Purpose:** Split mixed `duration` text into numeric movie runtimes and TV show season counts.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Extracts `^(\d+)\s+(.+)$` into `duration_value` (`Int64`) and normalized `duration_unit` (`min` / `Season`), populates `movie_duration_min` and `tv_seasons`, and assigns `duration_category` buckets.
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pandas`.

### `split_multiple_countries(df)` & `split_multiple_genres(df)` (`feature_engineering.py`)
- **Purpose:** Normalize delimited multi-country and multi-genre strings and extract primary labels and counts.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Standardizes comma spacing with `_normalize_delimited_text()`, extracts leading items (`primary_country`, `primary_genre`), counts items (`country_count`, `genre_count`), and sets `is_international_coproduction`.
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pandas`.

### `process_cast_and_directors(df)` (`feature_engineering.py`)
- **Purpose:** Clean cast and director lists, count ensemble size, and map ratings to audience segments.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Normalizes `cast` and `director` comma spacing, computes `cast_count` and `has_director`, and maps `rating` via `RATING_TO_SEGMENT` into `audience_segment`.
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pandas`.

### `correct_data_types(df)` (`clean_data.py`)
- **Purpose:** Enforce consistent Pandas dtypes (`Int64`, `int64`, `bool`, `datetime64`) across engineered columns.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Casts nullable integer columns via `pd.to_numeric(..., errors="coerce").astype("Int64")`, `release_year` to `int64`, flags to `bool`, and `date_added_parsed` to `datetime64`.
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pandas`.

### `validate_cleaned_dataset(df)` (`clean_data.py`)
- **Purpose:** Assert strict schema and data quality invariants before export.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Verifies non-empty DataFrame, zero nulls in 11 required columns, `type` values strictly in `{"Movie", "TV Show"}`, `duration_value > 0`, and zero remaining semantic duplicates; raises `ValueError` on violation.
- **Return Values:** `dict[str, Any]` validation summary.
- **Dependencies:** `pandas`, `normalize_text_series`.

### `export_cleaned_dataset(df, output_path, raw_path)` (`clean_data.py`)
- **Purpose:** Persist cleaned data to CSV while guaranteeing the original raw dataset is never overwritten.
- **Input Parameters:** `df: pd.DataFrame`, `output_path: str | Path = DEFAULT_CLEANED_PATH`, `raw_path: str | Path = DEFAULT_RAW_PATH`.
- **Processing Logic:** Resolves both paths and raises `ValueError` if identical; creates parent directories and writes UTF-8 CSV.
- **Return Values:** `pathlib.Path` to saved CSV.
- **Dependencies:** `pathlib.Path`, `pandas`.

---

## 3. Analysis Package (`Backend/analysis/`)

### `explode_csv_column(df, column, ignore_values)` (`__init__.py`)
- **Purpose:** Tokenize comma-delimited columns into normalized exploded rows for accurate attribution.
- **Input Parameters:** `df: pd.DataFrame`, `column: str`, `ignore_values: tuple[str, ...] = ("Unknown", "")`.
- **Processing Logic:** Splits `column` on `","`, calls `.explode()`, strips whitespace, and filters out `ignore_values`.
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pandas`.

### `run_exploratory_analysis(df)` (`exploratory_data_analysis.py`)
- **Purpose:** Compute overall catalog KPIs, metadata completeness, top 10 directors, and top 10 cast members.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Computes format counts/shares, unique country & genre counts via `explode_csv_column`, NumPy mean/median/90th-percentile movie durations, average TV seasons, acquisition lag stats, and top recurring directors/actors via `_top_people()`.
- **Return Values:** `dict[str, Any]` (`kpis`, `top_directors`, `top_cast`, `metadata_completeness`).
- **Dependencies:** `numpy`, `pandas`, `explode_csv_column`.

### `run_content_analysis(df)` (`content_analysis.py`)
- **Purpose:** Analyze format shares, maturity ratings, audience segments, movie runtimes, and TV show seasons.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Cross-tabulates `rating` and `audience_segment` by `type`; computes descriptive runtime stats, buckets, 5-bin histogram (`movie_duration_histogram`), decade runtime medians (`movie_duration_by_decade`), and TV season distribution.
- **Return Values:** `dict[str, Any]`.
- **Dependencies:** `pandas`.

### `run_country_analysis(df, top_n)` (`country_analysis.py`)
- **Purpose:** Quantify country-level content production, format specialization, and co-productions.
- **Input Parameters:** `df: pd.DataFrame`, `top_n: int = 15`.
- **Processing Logic:** Explodes `country` via `explode_csv_column()`, cross-tabs by `type`, computes top-3 primary market share, `country_count_distribution`, and single-country vs. co-production counts.
- **Return Values:** `dict[str, Any]`.
- **Dependencies:** `pandas`, `explode_csv_column`.

### `run_genre_analysis(df, top_n)` (`genre_analysis.py`)
- **Purpose:** Rank top genres overall and by format, genre tag multiplicity, and co-occurring genre pairs.
- **Input Parameters:** `df: pd.DataFrame`, `top_n: int = 15`.
- **Processing Logic:** Explodes `listed_in`, cross-tabs by `type`, extracts top 10 Movie and TV genres separately, counts `genre_count` frequencies, and aggregates sorted 2-genre combinations via `itertools.combinations` + `collections.Counter`.
- **Return Values:** `dict[str, Any]`.
- **Dependencies:** `collections.Counter`, `itertools.combinations`, `pandas`, `explode_csv_column`.

### `run_yearly_analysis(df)` (`yearly_analysis.py`)
- **Purpose:** Analyze release trends, Netflix annual additions, seasonality, and acquisition lag.
- **Input Parameters:** `df: pd.DataFrame`.
- **Processing Logic:** Filters `year_added.notna()`, computes annual Movie/TV/Total additions and YoY growth (`pct_change`), identifies `peak_addition_year` and `peak_release_year`, builds `release_trends` (2000–2021), monthly/quarterly seasonality, decade totals, and `acquisition_lag` by format.
- **Return Values:** `dict[str, Any]`.
- **Dependencies:** `pandas`.

---

## 4. Visualization Package (`Backend/visualizations/`)

### `save_and_sync_figure(fig, filename, primary_dir, dpi)` & `clear_chart_directories()` (`save_charts.py`)
- **Purpose:** Persist Matplotlib figures cleanly and keep Backend, Frontend, and Report chart folders synchronized.
- **Input Parameters:** `fig: Figure`, `filename: str`, `primary_dir: Path = BACKEND_CHARTS_DIR`, `dpi: int = 200`.
- **Processing Logic:** Clears stale PNGs (`clear_chart_directories()`), writes `primary_dir / filename` with dark facecolor, closes figure to free memory, and copies to `Frontend/assets/charts/` and `Report/charts/` via `shutil.copy2`.
- **Return Values:** `pathlib.Path` to saved primary image.
- **Dependencies:** `shutil`, `pathlib.Path`, `matplotlib.pyplot`.

### `generate_all_charts(df, analysis_results, output_dir)` (`generate_charts.py`)
- **Purpose:** Render all 12 Milestone 5 statistical PNG charts with consistent Netflix dark styling.
- **Input Parameters:** `df: pd.DataFrame`, `analysis_results: dict[str, Any]`, `output_dir: Path = BACKEND_CHARTS_DIR`.
- **Processing Logic:** Applies global Matplotlib `rcParams`, clears stale charts, and invokes 12 plotting functions (`_plot_01_movies_vs_tv_bar` through `_plot_12_numeric_correlation_heatmap`) using `np.polyfit` for scatter trendlines and `sns.heatmap` for correlations.
- **Return Values:** `list[str]` of 12 generated PNG filenames.
- **Dependencies:** `numpy`, `pandas`, `matplotlib`, `seaborn`, `save_charts`.

---

## 5. Flask Backend API (`Backend/app.py`)

### `load_cleaned_catalog(csv_path)`
- **Purpose:** Load the cleaned catalog CSV for API serving, triggering `clean_netflix_data()` automatically if missing.
- **Input Parameters:** `csv_path: Path = CLEANED_CSV_PATH`.
- **Processing Logic:** Reads CSV, parses `date_added_parsed`, restores `Int64` nullable integer columns, and fills text NaNs with `"Unknown"`.
- **Return Values:** `pd.DataFrame`.
- **Dependencies:** `pandas`, `Backend.preprocessing.clean_data`.

### `apply_catalog_filters(df, args)`
- **Purpose:** Dynamically filter the catalog DataFrame from Flask query arguments (`type`, `segment`, `year_added`, `country`, `genre`, `search`).
- **Input Parameters:** `df: pd.DataFrame`, `args: ImmutableMultiDict`.
- **Processing Logic:** Validates `type` (`Movie`/`TV Show`/`All`) and integer `year_added` (raising `BadRequestError` -> HTTP `400` if invalid), filters multi-value `country`/`listed_in` via comma token matching, and applies case-insensitive substring search.
- **Return Values:** Filtered `pd.DataFrame`.
- **Dependencies:** `pandas`.

### `create_app(catalog_df)`
- **Purpose:** Flask application factory registering REST endpoints, error handlers, CORS headers, and static frontend routes.
- **Input Parameters:** `catalog_df: pd.DataFrame | None = None`.
- **Processing Logic:** Instantiates `Flask`, mounts static `Frontend/`, binds `/api/health`, `/api/filters`, `/api/overview`, `/api/content-types`, `/api/countries`, `/api/genres`, `/api/yearly-trends`, `/api/ratings`, `/api/durations`, `/api/directors`, `/api/titles`, `/api/export`, `/api/charts`, and registers JSON handlers for `BadRequestError` (`400`), `404`, and `500`.
- **Return Values:** Configured `flask.Flask` app instance.
- **Dependencies:** `io`, `pathlib.Path`, `flask`, `pandas`, `Backend.analysis.*`.
