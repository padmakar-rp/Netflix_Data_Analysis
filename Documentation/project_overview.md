# Project Overview

## 1. Project Purpose
**Project Title:** Netflix Movies and TV Shows – Exploratory Data Analysis and Interactive Dashboard  
**Domain:** Entertainment and Media (OTT Streaming Services)  
**Subdomain:** Netflix Content Data Analytics  

The purpose of this project is to build an end-to-end, reproducible **Data Analytics and Full-Stack Web Application** that transforms raw Netflix catalog metadata ([netflix_movies.csv](../Backend/data/netflix_movies.csv)) into business-ready insights. The system cleans raw catalog anomalies, engineers 21 analytical features, computes multi-dimensional statistical summaries, generates 12 publication-grade Matplotlib/Seaborn charts, exposes live filtered analytics via a Flask REST API, and renders an interactive Netflix-themed web dashboard using Chart.js.

---

## 2. Technology Stack

| Layer | Technologies & Versions | Purpose |
|---|---|---|
| **Data Processing & Analysis** | Python 3, `pandas==3.1.2`, `numpy==2.5.5` | Data ingestion, deduplication, shift repair, feature engineering, EDA aggregations |
| **Static Visualization** | `matplotlib==3.11.2`, `seaborn==0.13.2`, `pillow==13.0.0` | High-resolution (200 DPI) PNG charts synchronized across Backend, Frontend, and Report |
| **Backend API & Serving** | `Flask==3.1.3` | REST API endpoints (`/api/*`), dynamic query filtering, CSV streaming export, static serving |
| **Frontend Presentation** | HTML5, CSS3, Vanilla JavaScript (ES6+ Fetch API), `Chart.js 4.4.3` | Responsive dark-themed dashboard, 11 interactive charts, Python chart gallery, catalog explorer |
| **Documentation & Reporting** | Markdown (`Business/`, `Documentation/`, `Report/`) | BRD, quality audit, technical specs, statistical findings, and strategic recommendations |

---

## 3. Project Objectives
1. **Data Quality & Governance:** Profile and resolve raw catalog issues (semantic duplicates, shifted rating/duration values, whitespace/non-breaking space anomalies, missing metadata) without dropping valid records unnecessarily.
2. **Catalog & Format Analysis:** Quantify the split between Movies (`6,126` / `69.61%`) and TV Shows (`2,674` / `30.39%`), movie runtime distributions, and TV show season depth.
3. **Geographic & Genre Intelligence:** Measure top content-producing countries (`122` total), co-production share (`16.47%`), dominant genres (`42` categories), and Movie vs. TV Show genre specialization.
4. **Temporal & Audience Insights:** Analyze original release trends (`1925–2021`), platform addition growth (`2008–2021`), seasonality, acquisition lag, maturity ratings, and audience segments.
5. **Full-Stack Interactive Delivery:** Connect the Python/Pandas backend to an interactive HTML/CSS/JS dashboard through clean Flask REST endpoints so stakeholders can slice the live cleaned catalog dynamically.

---

## 4. Dataset Snapshot
| Metric | Raw Dataset | Cleaned Dataset |
| :--- | :--- | :--- |
| **Rows** | 8,807 | 8,800 (7 semantic duplicates removed) |
| **Columns** | 12 | 33 (21 engineered features added) |
| **Movies / TV Shows** | 6,131 / 2,676 | 6,126 (69.61%) / 2,674 (30.39%) |
| **Release Year Span** | 1925 – 2021 | 1925 – 2021 |
| **Date Added Span** | Jan 1, 2008 – Sep 25, 2021 | Jan 1, 2008 – Sep 25, 2021 (10 missing dates preserved as `NaT`) |
| **Countries / Genres** | 122 / 42 | 122 / 42 |

---

## 5. Folder Structure
```text
Netflix_Data_Analysis/
├── Business/
│   ├── business_requirements.md       # BRD: introduction, background, objectives, FR/NFR, scope
│   ├── business_problems.md           # 7 business problems + raw data quality challenges
│   └── business_questions.md          # 20 analytical questions across 6 themes
├── Backend/
│   ├── app.py                         # Flask REST API server & static frontend host
│   ├── data/
│   │   └── netflix_movies.csv         # Immutable raw source dataset (8,807 x 12)
│   ├── preprocessing/
│   │   ├── data_quality_assessment.py # Milestone 2 quality profiling & JSON report
│   │   ├── clean_data.py              # Orchestrator: load, inspect, text clean, types, validate, export
│   │   ├── handle_missing_values.py   # Shifted rating/duration repair & 'Unknown' imputation
│   │   ├── remove_duplicates.py       # Exact & normalized semantic deduplication
│   │   └── feature_engineering.py     # Temporal, duration, country, genre & talent features
│   ├── analysis/
│   │   ├── exploratory_data_analysis.py # Executive KPIs, top directors, top cast
│   │   ├── content_analysis.py        # Format split, ratings, audience segments, durations
│   │   ├── country_analysis.py        # Top countries, format shares, co-productions
│   │   ├── genre_analysis.py          # Top genres, Movie vs. TV genres, genre pairs
│   │   └── yearly_analysis.py         # Release & addition trends, seasonality, acquisition lag
│   ├── visualizations/
│   │   ├── generate_charts.py         # 12 Matplotlib/Seaborn charts (200 DPI PNG)
│   │   └── save_charts.py             # Saves & syncs charts to Backend, Frontend & Report
│   └── outputs/
│       ├── cleaned_netflix_data.csv   # Validated cleaned dataset (8,800 x 33)
│       ├── analysis_summary.json      # Combined statistical output from all 5 analysis modules
│       ├── data_quality_report.json   # Raw dataset profiling audit
│       └── charts/                    # 12 PNG charts
├── Frontend/
│   ├── index.html                     # Semantic HTML5 dashboard & Chart.js canvas layout
│   ├── css/style.css                  # Responsive Netflix-inspired dark theme
│   ├── js/dashboard.js                # ApiClient (Fetch API) + Chart.js & UI rendering
│   └── assets/
│       ├── dashboard_data.json        # Batch-exported frontend payload
│       └── charts/                    # Synchronized 12 PNG charts
├── Documentation/
│   ├── project_overview.md
│   ├── dataset_quality_assessment.md
│   ├── data_preprocessing.md
│   ├── function_documentation.md
│   ├── data_connectivity.md
│   ├── data_flow_documentation.md
│   └── system_architecture.md
├── Report/
│   ├── eda_analytical_summary.md
│   ├── visualization_summary.md
│   ├── final_data_analysis_report.md
│   ├── business_insights.md
│   ├── recommendations.md
│   └── charts/                        # Synchronized 12 PNG charts
├── main.py                            # Single entry point (`python main.py` / `--serve`)
├── requirements.txt                   # Pinned Python dependencies
└── README.md                          # Project setup & usage guide
```
