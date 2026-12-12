# System Architecture

## 1. Architectural Overview
The Netflix Content Data Analytics platform uses a **Decoupled Full-Stack Modular Architecture** connecting five core subsystems:
1. **Data Layer (`Backend/data/` & `Backend/outputs/`):** Stores the immutable raw dataset (`netflix_movies.csv`) and the validated, feature-enriched dataset (`cleaned_netflix_data.csv`) alongside JSON summaries and PNG artifacts.
2. **Backend Processing & Analytics Layer (`Backend/preprocessing/`, `Backend/analysis/`, `Backend/visualizations/`):** Modular Python/Pandas/NumPy/Matplotlib/Seaborn scripts orchestrated by `main.py`.
3. **Flask API Layer (`Backend/app.py`):** Serves live REST endpoints (`/api/*`) over HTTP, dynamically filtering the cleaned dataset and invoking analytical modules per request, while also hosting the static `Frontend/` files.
4. **Frontend Presentation Layer (`Frontend/`):** Responsive HTML5 + CSS3 + Vanilla JS dashboard separating the `ApiClient` (Fetch API) from Chart.js 4.4.3 rendering and DOM state management.
5. **Business & Documentation Layer (`Business/`, `Documentation/`, `Report/`):** Captures business requirements, data quality audits, architecture specs, and executive reports linked directly to synchronized charts.

---

## 2. Layered System Architecture Diagram

```text
+-----------------------------------------------------------------------+
|                        PRESENTATION LAYER                             |
|  Frontend/index.html + css/style.css + js/dashboard.js (Chart.js 4.4) |
|  - ApiClient (Fetch API) decoupled from Chart.js & DOM UI logic       |
|  - 5 Live KPI Cards | 11 Interactive Chart.js Charts | 6 Insights     |
|  - 12-Chart Python Gallery | Sortable Catalog Explorer | CSV Export   |
+----------------------------------+------------------------------------+
                                   ^
                                   | HTTP GET JSON (/api/*) & Static PNGs
                                   |
+----------------------------------+------------------------------------+
|                      FLASK REST API LAYER                             |
|  Backend/app.py (Flask 3.1.3)                                         |
|  - Query Filter Engine: apply_catalog_filters(df, request.args)       |
|  - Endpoints: /api/overview, /api/content-types, /api/countries,      |
|    /api/genres, /api/yearly-trends, /api/ratings, /api/durations,     |
|    /api/directors, /api/titles, /api/export, /api/charts, /api/filters|
|  - JSON Error Handlers (400 / 404 / 500) + CORS Headers               |
+----------------------------------+------------------------------------+
                                   ^
                                   | Filtered DataFrame & Analysis Calls
                                   |
+----------------------------------+------------------------------------+
|                        ANALYTICS & VISUAL LAYER                       |
|  Backend/analysis/:                                                   |
|    exploratory_data_analysis | content | country | genre | yearly     |
|  Backend/visualizations/:                                             |
|    generate_charts.py (12 PNGs) | save_charts.py (Multi-Dir Sync)     |
+----------------------------------+------------------------------------+
                                   ^
                                   | Cleaned DataFrame (8,800 x 33)
                                   |
+----------------------------------+------------------------------------+
|                      PREPROCESSING & ETL LAYER                        |
|  Backend/preprocessing/:                                              |
|    data_quality_assessment.py                                         |
|    clean_data.py -> remove_duplicates.py -> handle_missing_values.py  |
|                  -> feature_engineering.py                            |
+----------------------------------+------------------------------------+
                                   ^
                                   | Raw CSV (8,807 x 12, Read-Only)
                                   |
+----------------------------------+------------------------------------+
|                          RAW DATA SOURCE                              |
|  Backend/data/netflix_movies.csv                                      |
+-----------------------------------------------------------------------+
```

---

## 3. Component Connectivity Diagram (Mermaid)

```mermaid
flowchart LR
    subgraph Business_And_Docs["Business & Documentation"]
        BIZ["Business/*.md"]
        DOC["Documentation/*.md"]
        REP["Report/*.md + Report/charts/"]
    end

    subgraph Data_Storage["Data Storage"]
        RAW["Backend/data/netflix_movies.csv"]
        CLN["Backend/outputs/cleaned_netflix_data.csv"]
        SUM["Backend/outputs/analysis_summary.json"]
    end

    subgraph Backend_Python["Python Backend"]
        PREP["Backend/preprocessing/*.py"]
        ANA["Backend/analysis/*.py"]
        VIZ["Backend/visualizations/*.py"]
        API["Backend/app.py (Flask API)"]
    end

    subgraph Frontend_Web["Frontend Dashboard"]
        HTML["Frontend/index.html + style.css"]
        FETCH["ApiClient (Fetch API)"]
        CHARTS["Chart.js + Gallery + Explorer"]
    end

    RAW --> PREP --> CLN
    CLN --> ANA --> SUM
    CLN --> VIZ --> REP
    VIZ --> CHARTS
    CLN --> API
    ANA --> API
    API -->|JSON| FETCH --> CHARTS
    HTML --> FETCH
    BIZ --> ANA
    ANA --> REP
    DOC --- Backend_Python
```

---

## 4. Key Design Principles
1. **Single Responsibility & Modularity:** Quality assessment, preprocessing, statistical analysis, chart generation, REST routing, and frontend rendering live in distinct, testable modules.
2. **Source Data Immutability:** `export_cleaned_dataset()` enforces path comparison so `Backend/data/netflix_movies.csv` can never be overwritten.
3. **Separation of API & UI Logic:** `ApiClient` handles URL construction, Fetch calls, and HTTP error normalization separately from Chart.js rendering functions.
4. **Synchronized Visual Assets:** `save_charts.py` keeps `Backend/outputs/charts/`, `Frontend/assets/charts/`, and `Report/charts/` identical on every pipeline run.
5. **Reproducibility:** `python main.py` runs batch ETL + analysis + chart generation deterministically, and `python main.py --serve` launches the live integrated Flask dashboard.
