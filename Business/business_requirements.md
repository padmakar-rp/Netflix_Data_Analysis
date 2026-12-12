# Business Requirements Document (BRD)

## 1. Project Introduction
**Project Title:** Netflix Movies and TV Shows – Exploratory Data Analysis and Interactive Dashboard  
**Domain:** Entertainment and Media (OTT Streaming Services)  
**Subdomain:** Netflix Content Data Analytics  
**Source Dataset:** `Backend/data/netflix_movies.csv` (8,807 raw records across 12 attributes)

The global Over-The-Top (OTT) streaming industry is driven by content breadth, regional relevance, and audience alignment. This project delivers a complete end-to-end Python Data Analytics pipeline and an interactive web dashboard designed to clean, enrich, analyze, and visualize Netflix's catalog of Movies and TV Shows. By converting raw catalog metadata into structured insights, the solution enables content strategists, regional acquisition leads, and editorial teams to make data-informed programming decisions.

---

## 2. Business Background
As competition among SVOD platforms (Netflix, Amazon Prime Video, Disney+, Max, regional streamers) intensifies, subscriber acquisition and retention depend heavily on balancing high-engagement serialized TV Shows with broad-appeal feature films, expanding international local-language originals, and serving distinct household age segments (Kids, Teens, and Adults).

Historically, raw catalog metadata stored in flat CSV exports lacks standardized numeric durations, clean multi-value parsing (countries, genres, cast, directors), and temporal lag metrics. Without a unified analytical pipeline and interactive exploration layer, decision-makers lack timely answers regarding content mix, regional concentration, genre saturation, maturity balance, and release cadence.

---

## 3. Project Objectives
1. **Catalog Composition Assessment:** Quantify the ratio of Movies to TV Shows and track how Netflix's format strategy evolved across addition years.
2. **Geographic & Localization Strategy:** Identify leading content-producing countries, international expansion patterns, and single-country vs. co-production trends.
3. **Genre & Talent Insights:** Determine dominant genres (`listed_in`), genre differences between Movies and TV Shows, multi-genre co-occurrence, and top directors/actors.
4. **Audience & Maturity Profiling:** Analyze maturity rating distributions (`rating`) across Kids, Teens & Family, and Adults & Mature segments.
5. **Format Depth & Temporal Dynamics:** Evaluate movie runtimes, TV show season counts, annual release/addition growth, seasonal upload patterns, and acquisition latency (`date_added` vs. `release_year`).
6. **Interactive Decision Support:** Present analytical outputs and filterable title-level exploration in a responsive web dashboard.

---

## 4. Business Requirements
- **BR-01 Portfolio Visibility:** Stakeholders must be able to view total catalog size, Movie vs. TV Show split, country coverage, and genre breadth at a glance.
- **BR-02 Data Reliability & Governance:** All raw catalog anomalies (duplicate titles, shifted duration/rating values, inconsistent whitespace, missing metadata) must be systematically resolved and documented before reporting.
- **BR-03 Multi-Dimensional Segmentation:** Analysts and business users must be able to slice metrics by content format (`Movie` / `TV Show`), country, genre, maturity rating/audience segment, and addition year.
- **BR-04 Actionable Executive Reporting:** Quantitative findings must be synthesized into clear business insights and strategic content recommendations backed by visual charts.
- **BR-05 Self-Service Exploration:** Non-technical stakeholders must be able to search titles, filter subsets dynamically, inspect static high-resolution charts, and export filtered CSV slices from a web browser.

---

## 5. Functional Requirements
- **FR-01 Data Ingestion & Validation:** Load `Backend/data/netflix_movies.csv`, verify expected columns, and profile missing values and row counts.
- **FR-02 Data Cleaning & Deduplication:**
  - Normalize string whitespace (including non-breaking spaces `\u00a0`) and parse `date_added` into standardized datetime values.
  - Repair column-shift anomalies where movie durations (e.g., `74 min`, `84 min`, `66 min`) appear in `rating`.
  - Impute missing categorical metadata (`director`, `cast`, `country`, `rating`) with `'Unknown'` and preserve missing `date_added` as `NaT`.
  - Remove exact and semantic duplicates based on normalized `(title, type, release_year)`.
- **FR-03 Feature Engineering:** Derive analytical attributes including `duration_value`, `duration_unit`, `movie_duration_min`, `tv_seasons`, `duration_category`, `year_added`, `month_added`, `month_added_num`, `added_quarter`, `content_age_at_addition`, `is_recent_release`, `release_decade`, `primary_country`, `country_count`, `is_international_coproduction`, `primary_genre`, `genre_count`, `cast_count`, `has_director`, and `audience_segment`.
- **FR-04 Modular Analytical Processing:** Execute dedicated analysis modules covering EDA, content, country, genre, and yearly trends, exporting structured summaries (`analysis_summary.json`).
- **FR-05 Chart Generation & Synchronization:** Generate publication-grade Matplotlib/Seaborn charts and synchronize PNG outputs across `Backend/outputs/charts/`, `Frontend/assets/charts/`, and `Report/charts/`.
- **FR-06 Interactive Web Dashboard:** Deliver `Frontend/index.html` with live KPI cards, cross-filtering controls, interactive charts, a Python chart gallery modal, a sortable/paginated catalog explorer, and client-side CSV export.

---

## 6. Non-Functional Requirements
- **NFR-01 Reproducibility:** Running `python main.py` must execute the full pipeline deterministically from raw CSV to dashboard-ready outputs.
- **NFR-02 Modularity & Code Quality:** Preprocessing, analysis, and visualization logic must reside in cleanly separated single-responsibility Python modules with docstrings and type annotations.
- **NFR-03 Performance:** End-to-end backend execution must complete within 15 seconds; client-side dashboard filtering across all records must respond in under 100 ms.
- **NFR-04 Usability & Accessibility:** The frontend dashboard must use a high-contrast responsive layout suitable for desktop and tablet/mobile viewports without requiring external runtime database servers.
- **NFR-05 Documentation Completeness:** Architecture, data flow, connectivity, and function interfaces must be thoroughly documented in `Documentation/`.

---

## 7. Expected Project Outcomes
1. **Clean, Enriched Dataset:** `Backend/outputs/cleaned_netflix_data.csv` ready for BI tools and statistical modeling.
2. **Automated Analytics & Visual Suite:** `8` high-resolution analytical charts and `analysis_summary.json` quantifying every business question.
3. **Interactive Web Dashboard:** A self-contained browser dashboard enabling instant slicing by format, country, genre, audience segment, and year.
4. **Executive Report Package:** Comprehensive findings, business insights, and strategic recommendations documented in `Report/`.

---

## 8. Project Scope and Limitations

### In Scope
- Exploratory Data Analysis (EDA), cleaning, deduplication, and feature engineering on `netflix_movies.csv`.
- Portfolio composition, regional attribution, genre co-occurrence, rating segmentation, duration/season depth, seasonality, and acquisition-lag analysis.
- Static Python visualizations and an interactive HTML/CSS/JS dashboard.

### Out of Scope & Dataset Limitations
- **No Viewership or Revenue Metrics:** The dataset contains catalog metadata only; subscriber watch hours, completion rates, churn, ratings/IMDb scores, and production budgets are unavailable.
- **Point-in-Time Snapshot:** Records span additions through **September 25, 2021**; Q4 2021 and post-2021 catalog changes are not captured (making partial-year 2021 volume lower than full-year 2020).
- **Incomplete Attribution in Raw Metadata:** Approximately 29.9% of titles lack `director` credits (primarily TV Shows) and 9.4% lack `country` or `cast`, which are preserved transparently as `'Unknown'`.
- **Single-Table Scope:** Analysis reflects Netflix catalog availability captured in the snapshot rather than historical title removals.
