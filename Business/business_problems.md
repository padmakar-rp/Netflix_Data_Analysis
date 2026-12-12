# Business Problems & Analytical Challenges

## 1. Core Business Problems Investigated Using the Netflix Dataset

### BP-01: Lack of Visibility into the Distribution of Movies and TV Shows
Streaming platforms balance capital-intensive multi-season TV series against higher-volume licensed or original feature films. Without clear visibility into the overall ratio of Movies to TV Shows and how that mix has shifted year over year, content leadership cannot evaluate whether the catalog is over-indexed on one format or aligned with retention-oriented series growth.

### BP-02: Difficulty Identifying Popular Content Categories & Genre Overlap
Netflix titles are tagged with comma-separated multi-genre labels (`listed_in`). Without parsing and separating Movie genres from TV Show genres—and measuring multi-genre co-occurrence—editorial and commissioning teams struggle to distinguish saturated categories from underserved niche opportunities.

### BP-03: Limited Understanding of Netflix's Content Production by Country
Geographic diversification is critical as domestic markets mature. Multi-country co-productions and missing country fields obscure true regional contribution, leaving acquisition teams with limited clarity on which countries drive overall volume, which specialize in Movies vs. TV Shows, and how concentrated the library is in the top 3 markets.

### BP-04: Difficulty Analyzing Content Release Trends & Addition Cadence Over Time
Evaluating catalog growth requires distinguishing between when a title was originally released (`release_year`) and when it was added to Netflix (`date_added`). Without separating these timelines, leadership cannot identify peak expansion years, seasonal release surges, or the acquisition lag between theatrical/broadcast release and streaming availability.

### BP-05: Lack of Insights into Content Maturity Ratings & Audience Segmentation
A streaming household spans children, teens, and adults. Raw rating codes (`TV-MA`, `TV-14`, `R`, `PG-13`, `TV-Y7`, `NR`, etc.) are fragmented across US film and TV rating systems, making it difficult to assess whether the catalog over-indexes on mature adult programming at the expense of Kids & Family retention.

### BP-06: Difficulty Understanding Movie Duration and TV Show Season Distributions
Because the raw `duration` column mixes minutes (`90 min`) and seasons (`2 Seasons`) in a single text field, stakeholders cannot directly measure typical movie runtime trends across decades or quantify how many TV shows stall after a single season versus becoming multi-season anchor franchises.

### BP-07: Underutilized Talent & Metadata Completeness Blind Spots
Multi-value `director` and `cast` fields hide recurring high-output creators and regional stars, while uncredited metadata (especially directors on TV shows) limits creator-level portfolio tracking.

---

## 2. Underlying Data Quality Problems Identified in `netflix_movies.csv`
Initial profiling of the raw dataset (`8,807` rows, `12` columns) uncovered several concrete technical problems that must be resolved during preprocessing so business KPIs remain accurate:

1. **Missing Metadata Values:**
   - `director`: 2,634 missing (~29.9%), heavily concentrated in TV Shows.
   - `country`: 831 missing (~9.4%), impacting regional attribution.
   - `cast`: 825 missing (~9.4%), common in documentaries and stand-up specials.
   - `date_added`: 10 missing (0.11%), affecting time-series completeness.
   - `rating`: 4 missing (0.05%) and `duration`: 3 missing (0.03%).
2. **Column-Shift Anomaly (`rating` vs. `duration`):**
   - Three Movie records (`s5542`, `s5795`, `s5814`) mistakenly store runtime strings (`74 min`, `84 min`, `66 min`) in the `rating` column while leaving `duration` blank.
3. **Hidden Semantic Duplicates:**
   - Because every row has a distinct `show_id`, exact-row duplicate checks report `0` duplicates.
   - Normalizing whitespace (including non-breaking spaces `\u00a0`) and case across `(title, type, release_year)` reveals **7 duplicate catalog entries** that would otherwise inflate counts.
4. **Mixed-Type & Delimited Attributes:**
   - `duration` combines incompatible units (`min` vs. `Season`/`Seasons`).
   - `country`, `listed_in`, `cast`, and `director` contain comma-delimited lists requiring tokenization and explosion.
   - `date_added` contains inconsistent leading whitespace prior to datetime parsing.
