# Data Flow Documentation

## 1. Complete End-to-End Data Flow

```text
[1. Original CSV Dataset]
  Backend/data/netflix_movies.csv (8,807 rows x 12 columns, read-only)
         |
         v
[2. Python Data Loading & Inspection] (clean_data.py)
  - load_dataset() verifies file existence & 12-column schema
  - inspect_dataset_info() profiles initial shape, dtypes, nulls & duplicates
         |
         v
[3. Data Preprocessing & Data Cleaning] (Backend/preprocessing/)
  - clean_text_columns() replaces \u00a0, trims whitespace, restores pd.NA
  - remove_duplicates() drops 7 semantic duplicates -> 8,800 unique titles
  - handle_missing_values() repairs 3 shifted rating/duration rows & imputes 'Unknown'
  - engineer_features() + correct_data_types() derive 21 typed features
  - validate_cleaned_dataset() enforces invariants -> exports cleaned_netflix_data.csv (8,800 x 33)
         |
         +-------------------------------------------+
         |                                           |
         v                                           v
[4. Exploratory Data Analysis]            [5. Static Visualization & Aggregation]
  Backend/analysis/*.py                     Backend/visualizations/
  - exploratory_data_analysis.py            - generate_charts.py (12 PNGs @ 200 DPI)
  - content_analysis.py                     - save_charts.py syncs PNGs to:
  - country_analysis.py                       * Backend/outputs/charts/
  - genre_analysis.py                         * Frontend/assets/charts/
  - yearly_analysis.py                        * Report/charts/
  - Outputs analysis_summary.json           - main.py exports dashboard_data.json
         |
         v
[6. Flask API Layer] (Backend/app.py)
  - Loads cleaned_netflix_data.csv into memory
  - Applies dynamic query filters via apply_catalog_filters(df, request.args)
  - Calls Backend/analysis/*.py on filtered slice
  - Exposes /api/overview, /api/content-types, /api/countries, /api/genres,
    /api/yearly-trends, /api/ratings, /api/durations, /api/directors, /api/titles, /api/export
         |
         v
[7. JSON Response] (HTTP 200 / 400 / 404 / 500)
  - Validated application/json payloads + CORS headers
         |
         v
[8. HTML / CSS / JavaScript Dashboard] (Frontend/)
  - ApiClient (Fetch API) retrieves live JSON via Promise.all()
  - Presentation layer updates 5 KPI cards, 11 Chart.js canvases,
    6 dynamic insight cards, 12-chart PNG gallery & sortable Catalog Explorer
```

---

## 2. Visual Data Flow Diagram (Mermaid)

```mermaid
flowchart TD
    A["Original CSV Dataset<br/>Backend/data/netflix_movies.csv (8,807 x 12)"] --> B["Python Data Loading & Inspection<br/>load_dataset() / inspect_dataset_info()"]
    B --> C["Data Cleaning & Deduplication<br/>clean_text_columns() -> remove_duplicates() -> handle_missing_values()"]
    C --> D["Feature Engineering & Validation<br/>engineer_features() -> validate_cleaned_dataset()"]
    D --> E["Cleaned Dataset<br/>Backend/outputs/cleaned_netflix_data.csv (8,800 x 33)"]
    E --> F["Exploratory Data Analysis<br/>5 Analysis Modules (Pandas & NumPy)"]
    E --> G["Data Visualization & Aggregation<br/>12 Matplotlib/Seaborn PNGs + analysis_summary.json"]
    F --> H["Flask REST API<br/>Backend/app.py (/api/*)"]
    H --> I["JSON Response<br/>HTTP 200 / 400 / 404 / 500"]
    I --> J["JavaScript Fetch API<br/>ApiClient in Frontend/js/dashboard.js"]
    J --> K["HTML / CSS / Chart.js Dashboard<br/>KPIs, 11 Interactive Charts, Insights & Explorer"]
    G --> K
```

---

## 3. Schema Transformation Summary
- **Input Columns (12):** `show_id`, `type`, `title`, `director`, `cast`, `country`, `date_added`, `release_year`, `rating`, `duration`, `listed_in`, `description`.
- **Engineered Columns (+21):** `duration_value`, `duration_unit`, `movie_duration_min`, `tv_seasons`, `duration_category`, `date_added_parsed`, `year_added`, `month_added_num`, `month_added`, `added_quarter`, `content_age_at_addition`, `is_recent_release`, `release_decade`, `primary_country`, `country_count`, `is_international_coproduction`, `primary_genre`, `genre_count`, `cast_count`, `has_director`, `audience_segment`.
- **Row Count Evolution:** `8,807` raw rows → `7` semantic duplicates removed → `8,800` validated rows (`8,790` with parsed `date_added`, `10` preserved with `NaT`).
