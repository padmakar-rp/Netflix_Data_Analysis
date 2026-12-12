# Final Data Analysis Report: Netflix Movies & TV Shows

**Project Title:** Netflix Movies and TV Shows – Exploratory Data Analysis and Interactive Dashboard  
**Domain / Subdomain:** Entertainment & Media (OTT Streaming Services) / Netflix Content Data Analytics  
**Source Dataset:** `Backend/data/netflix_movies.csv` (`8,807` raw records → `8,800` cleaned records)

---

## 1. Project Introduction
Streaming platforms compete globally on catalog depth, regional relevance, and audience alignment. This project implements a full-stack Python Data Analytics and Flask web dashboard solution that profiles, cleans, enriches, analyzes, and visualizes Netflix's catalog of Movies and TV Shows. By combining reproducible Pandas/NumPy data engineering, 12 Matplotlib/Seaborn visualizations, a live Flask REST API, and an interactive Chart.js dashboard, the project turns static catalog metadata into actionable content strategy intelligence.

---

## 2. Business Problem Statement
Without a structured analytical pipeline, content and editorial stakeholders face seven core blind spots when evaluating raw Netflix catalog records:
1. **Format Balance Visibility:** Inability to track the cumulative and year-over-year split between Movies and serialized TV Shows.
2. **Genre & Category Overlap:** Multi-value `listed_in` strings obscure true top categories, Movie vs. TV genre divergence, and co-occurring genre pairs.
3. **Geographic Production Concentration:** Unparsed multi-country credits and missing country entries mask regional market dependence and co-production volume.
4. **Release vs. Addition Timing:** Conflating `release_year` with `date_added` prevents measurement of platform growth surges, seasonality, and acquisition lag.
5. **Audience & Maturity Skew:** Fragmented rating codes (`TV-MA`, `R`, `TV-14`, `PG-13`, `TV-Y7`, etc.) hide household segment coverage across Kids, Teens & Family, and Adults.
6. **Duration & Series Depth:** Mixed-unit `duration` text (`90 min` vs. `2 Seasons`) prevents numeric aggregation of movie runtimes and TV show longevity.
7. **Metadata Quality & Talent Blind Spots:** Duplicate titles, shifted fields, and missing credits distort KPIs and creator rankings.

---

## 3. Project Objectives
1. Conduct a comprehensive dataset quality assessment and resolve anomalies without discarding valid records unnecessarily.
2. Engineer normalized temporal, duration, geographic, genre, and audience-segment features in a reproducible Python ETL pipeline.
3. Perform exploratory and domain-specific analysis across content format, country, genre, yearly trends, maturity ratings, durations, and directors/cast.
4. Produce 12 clear, non-misleading PNG visualizations and connect all processed outputs through a Flask REST API to an interactive Chart.js web dashboard.
5. Synthesize verified quantitative findings into grounded business insights and strategic recommendations.

---

## 4. Dataset Description
- **Raw Source:** `Backend/data/netflix_movies.csv` (`8,807` rows × `12` columns).
- **Cleaned Output:** `Backend/outputs/cleaned_netflix_data.csv` (`8,800` rows × `33` columns, including `21` engineered features).
- **Original Attributes (12):** `show_id` (unique ID), `type` (`Movie` / `TV Show`), `title`, `director`, `cast`, `country`, `date_added`, `release_year` (`1925–2021`, mean `2014.18`, std `8.82`), `rating`, `duration`, `listed_in`, and `description`.
- **Temporal Coverage:** Titles added between **January 1, 2008** and **September 25, 2021** (`8,790` dated records; `10` older TV Shows lack `date_added`).

---

## 5. Dataset Quality Assessment
Initial profiling via [data_quality_assessment.py](../Backend/preprocessing/data_quality_assessment.py) ([data_quality_report.json](../Backend/outputs/data_quality_report.json)) identified the following issues:

| Quality Dimension | Raw Finding | Root Cause / Impact |
|---|---|---|
| **Missing `director`** | `2,634` (`29.91%`) | `2,446` TV Shows vs. `188` Movies (`92.86%` of missing directors are TV series) |
| **Missing `country` & `cast`** | `831` (`9.44%`) & `825` (`9.37%`) | Unattributed regional origin and documentary/stand-up cast omissions |
| **Missing `date_added`** | `10` (`0.11%`) | All `10` belong to licensed TV Shows (`Frasier`, `Friends`, `Maron`, etc.) |
| **Missing `rating` & `duration`** | `4` (`0.05%`) & `3` (`0.03%`) | `3` null durations caused by column-shift into `rating` |
| **Column-Shift Anomaly** | `3` records (`s5542`, `s5795`, `s5814`) | Movie runtimes (`74 min`, `84 min`, `66 min`) stored in `rating` instead of `duration` |
| **Semantic Duplicates** | `7` duplicate pairs (`14` rows) | Unique `show_id` masked title duplicates (`15-Aug`, `22-Jul`, `Feb-09`, `Consequences\u00a0`, plus 3 casing variants) |
| **Whitespace & Encoding** | `88` `date_added`, `5` `title`, `9` `description` | Leading/trailing whitespace and non-breaking spaces (`\u00a0`); `0` corrupt `\ufffd` chars |
| **Negative Raw Lag** | `14` renewed series | Latest-season `release_year` exceeded initial series `date_added` year |

---

## 6. Data Preprocessing Techniques
Implemented modularly across `Backend/preprocessing/`:
1. **Text & Whitespace Normalization (`clean_text_columns`):** Replaced `\u00a0` with spaces, collapsed repeated whitespace, trimmed edges, and restored empty strings to `pd.NA`.
2. **Semantic Deduplication (`remove_duplicates`):** Deduplicated on normalized `(title, type, release_year)`, retaining the record with the fewest missing fields (`8,807 -> 8,800` rows).
3. **Shift Repair & Missing Value Imputation (`handle_missing_values`):** Moved `74 min`, `84 min`, and `66 min` back from `rating` to `duration`; imputed missing `director`, `cast`, `country`, and `rating` with `'Unknown'` (keeping missing ratings separate from official `'NR'`); preserved `10` missing `date_added` values as `NaT` rather than dropping rows.
4. **Feature Engineering & Typing (`feature_engineering.py` & `correct_data_types`):** Parsed `date_added_parsed`, extracted `year_added`, `month_added`, `added_quarter`, `release_decade`, `content_age_at_addition` (clipped at `0`), and `is_recent_release`; separated `duration` into `duration_value`, `duration_unit`, `movie_duration_min`, `tv_seasons`, and `duration_category`; extracted `primary_country`, `country_count`, `is_international_coproduction`, `primary_genre`, `genre_count`, `cast_count`, `has_director`, and `audience_segment`.
5. **Validation & Protected Export (`validate_cleaned_dataset` & `export_cleaned_dataset`):** Asserted zero remaining semantic duplicates, valid `type` values, non-null required metadata, and refused overwriting `Backend/data/netflix_movies.csv`.

---

## 7. Exploratory Data Analysis & 8. Data Visualization
Five analytical modules (`Backend/analysis/`) and `generate_charts.py` generated verified statistics and 12 synchronized 200 DPI PNG visualizations:

### 7.1 Content Composition & Audience Ratings
![Movies vs. TV Shows](charts/01_movies_vs_tv_shows_bar.png)
![Content Type Distribution](charts/02_content_type_pie.png)

- **Catalog Mix:** `6,126` Movies (**69.61%**) vs. `2,674` TV Shows (**30.39%**) — a **2.29 : 1** ratio.
- **Ratings & Audience Segments:** `TV-MA` leads (`3,204`, **36.41%**), followed by `TV-14` (`2,158`, **24.52%**), `TV-PG` (`863`, **9.81%**), `R` (`798`, **9.07%**), and `PG-13` (`490`, **5.57%**). Grouped by audience segment:

| Audience Segment | Total Titles | Share (%) | Movies | TV Shows |
| :--- | ---: | ---: | ---: | ---: |
| **Adults & Mature** (`TV-MA`, `R`, `NC-17`) | 4,005 | 45.51% | 2,859 | 1,146 |
| **Teens & Family** (`TV-14`, `TV-PG`, `PG-13`, `PG`) | 3,798 | 43.16% | 2,743 | 1,055 |
| **Kids** (`TV-Y`, `TV-Y7`, `TV-Y7-FV`, `G`, `TV-G`) | 908 | 10.32% | 442 | 466 |
| **Unrated / Unknown** (`NR`, `UR`, `Unknown`) | 89 | 1.01% | 82 | 7 |

![Maturity Rating Distribution](charts/07_content_rating_pie.png)

### 7.2 Country Analysis
![Top 10 Content-Producing Countries](charts/03_top_10_countries_hbar.png)

- **Global Reach:** `122` unique countries represented (`7,970` attributed titles; `830` `'Unknown'`).
- **Top 3 Concentration:** The United States, India, and the United Kingdom account for **60.79%** of primary-country attributed titles.
- **Format Specialization:** India (`1,045` credits: **91.96% Movies**), the United States (`3,688`: **74.59% Movies**), and the United Kingdom (`806`: **66.25% Movies**) lean toward feature films, whereas **South Korea** (`231`: **73.59% TV Shows**) and **Japan** (`318`: **62.58% TV Shows**) specialize in serialized series.
- **Co-Productions:** `1,313` titles (**16.47%** of known-country titles) involve `2–12` co-producing countries vs. `6,657` single-country productions (**83.53%**).

### 7.3 Genre & Talent Analysis
![Top 10 Genres](charts/04_top_10_genres_bar.png)
![Top 10 Directors](charts/10_top_10_directors_bar.png)

- **Top Categories (`42` total):** `International Movies` (`2,749`, **31.24%** coverage), `Dramas` (`2,423`, **27.53%**), `Comedies` (`1,671`, **18.99%**), `International TV Shows` (`1,349`, **15.33%**), and `Documentaries` (`869`, **9.88%**).
- **Multi-Genre Tagging:** **77.05%** of titles span `2` (`34.73%`) or `3` (`42.32%`) genres; the leading pair is `Dramas + International Movies` (`1,481`).
- **Top Creators (excl. `'Unknown'`):** Leading directors are **Rajiv Chilaka** (`22`), **Jan Suter** (`21`), and **Raúl Campos** (`19`). Leading cast members are **Anupam Kher** (`43`), **Shah Rukh Khan** (`35`), and **Julie Tejwani** (`33`).

### 7.4 Yearly Trends, Duration Depth & Feature Correlations
![Content Release Trends](charts/05_content_release_trends_line.png)
![Netflix Addition Trends](charts/06_netflix_addition_trends_line.png)

- **Release vs. Addition Peaks:** Original releases peaked in **2018** (`1,144` titles), while platform additions surged from `82` (2015) to a peak of **2,012** in **2019** (+22.24% YoY), moderated to `1,879` in 2020 (-6.61% YoY), and reached `1,498` through September 25, 2021 (TV Show share climbed from `25.03%` in 2018 to `33.71%` in 2021).
- **Seasonality & Acquisition Lag:** **July** (`826`) and **December** (`813`) are peak addition months; **55.02%** of dated titles are added within `0–1` year of release (**67.42%** for TV Shows, median `0.0` yrs vs. **49.62%** for Movies, median `2.0` yrs).

![Movie Duration Distribution](charts/08_movie_duration_histogram.png)
![TV Show Season Distribution](charts/09_tv_show_seasons_bar.png)

- **Movie Runtimes (`n = 6,126`):** Mean `99.55 min`, median `98.0 min` (IQR `87.0–114.0 min`, 90th percentile `133.0 min`, range `3–312 min`). `73.91%` (`4,528`) fall in `60–120 min`.
- **TV Show Seasons (`n = 2,674`):** Mean `1.76` seasons; **67.02%** (`1,792`) have `1 Season`, **15.89%** (`425`) have `2 Seasons`, **7.40%** (`198`) have `3 Seasons`, and **6.13%** (`164`) reach `5+ Seasons`.

![Release Year vs Movie Duration](charts/11_release_year_vs_duration_scatter.png)
![Correlation Heatmap](charts/12_numeric_correlation_heatmap.png)

- **Numerical Relationships (`n = 6,126` Movies):** Movie duration correlates positively with `genre_count` (`r = +0.41`) and `cast_count` (`r = +0.34`), and negatively with `release_year` (`r = -0.21`; modern-era `1960–2021` linear slope of `-0.81 min/yr`).

---

## 9. Major Analytical Findings
1. **Movies anchor total catalog volume (`69.61%`),** but TV Shows have steadily expanded their share of annual additions (`25.03%` in 2018 → `33.71%` in 2021) and arrive significantly fresher (`67.42%` within `<=1` year).
2. **A sharp "One-Season Cliff" characterizes TV series:** `67.02%` of TV Shows hold only `1 Season`, while `4+` season titles account for under `10%` (`9.68%`) of all series.
3. **Geographic supply is both concentrated and format-specialized:** Three countries represent `60.79%` of known primary-country titles, while East Asian hubs (`South Korea` 73.59% TV, `Japan` 62.58% TV) contrast sharply with film-centric markets (`India` 91.96% Movies).
4. **Mature programming leads the portfolio:** `45.51%` of titles target Adults & Mature (`TV-MA` alone is `36.41%`), whereas Kids content comprises `10.32%`.
5. **International storytelling dominates genre tags:** `International Movies` (`2,749`) and `International TV Shows` (`1,349`) are the #1 Movie and TV genres respectively.

---

## 10. Business Insights
*(Detailed breakdown in [business_insights.md](./business_insights.md))*
- Netflix's catalog trajectory reflects a strategic transition from older licensed films toward timely, recurring-engagement serialized TV.
- High single-season concentration highlights an opportunity to distinguish limited miniseries from cancelled series while nurturing multi-season anchor hits.
- Regional investment strategies must account for local production strengths (e.g., film volume in India vs. series strength in South Korea and Japan).

---

## 11. Business Recommendations
*(Action roadmap in [recommendations.md](./recommendations.md))*
1. **Increase Multi-Season Franchise Retention** in proven TV Drama and Crime genres, and separate limited series in catalog UX.
2. **Scale Serialized Local TV Commissioning** in movie-heavy markets such as India (`91.96%` Movies) and Latin America.
3. **Expand the Underserved Kids Segment (`10.32%`)** with Q2/Q3 seasonal animation and family releases.
4. **Prioritize Cross-Border Co-Productions (`16.47%`) & Niche Genres** (`Docuseries`, `Anime Series`, genre crossovers) over saturated `Dramas + International Movies`.
5. **Enforce Ingestion Schema Validation & Counter-Program Off-Peak Months** (`February`, `May`).

---

## 12. Project Limitations
1. **No Engagement, Viewership, or Financial Data:** The CSV contains catalog metadata only; subscriber watch hours, completion rates, ratings/IMDb scores, churn impact, and licensing/production costs cannot be measured from this dataset.
2. **Point-in-Time Snapshot Cutoff:** Records end on **September 25, 2021**; partial-year 2021 counts (`1,498`) exclude Q4 2021 additions and must not be interpreted as a full-year decline relative to 2020 (`1,879`).
3. **Metadata Completeness Gaps:** `29.91%` of raw rows lack `director` (mainly TV Shows), `9.44%` lack `country`, and `9.37%` lack `cast`; `'Unknown'` imputation preserves rows without fabricating credits, meaning country/director rankings reflect attributed titles only.
4. **No Removal History:** The dataset captures active catalog entries in the snapshot rather than historical title expirations.

---

## 13. Conclusion
This project successfully delivered a validated, end-to-end analytics platform for Netflix's global content catalog. Through disciplined preprocessing (`8,807 -> 8,800` deduplicated records across `33` engineered attributes), rigorous Pandas/NumPy exploratory analysis, 12 non-misleading visualizations, and a live Flask + Chart.js interactive dashboard, stakeholders gain immediate, data-grounded visibility into format evolution, regional hubs, genre saturation, maturity balance, and acquisition cadence.
