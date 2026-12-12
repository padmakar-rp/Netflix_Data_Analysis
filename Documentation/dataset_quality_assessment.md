# Dataset Understanding & Quality Assessment (Milestone 2)

**Source File:** `Backend/data/netflix_movies.csv`  
**Assessment Script:** [data_quality_assessment.py](../Backend/preprocessing/data_quality_assessment.py)  
**Structured Output:** [data_quality_report.json](../Backend/outputs/data_quality_report.json)

---

## Part 1: Initial Dataset Summary

### 1.1 Shape & Schema
- **Dimensions:** `8,807` rows x `12` columns
- **Memory/Format:** UTF-8 CSV with 1 numeric column (`release_year`, `int64`) and 11 string/text columns (`str`/`object`).

| # | Column Name | Data Type | Non-Null Count | Missing Count | Missing (%) | Unique Values | Sample / Format |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | `show_id` | `str` | 8,807 | 0 | 0.00% | 8,807 | `s1`, `s2`, ..., `s8807` |
| 2 | `type` | `str` | 8,807 | 0 | 0.00% | 2 | `Movie` (6,131), `TV Show` (2,676) |
| 3 | `title` | `str` | 8,807 | 0 | 0.00% | 8,804 | `Dick Johnson Is Dead` |
| 4 | `director` | `str` | 6,173 | 2,634 | 29.91% | 4,528 | Comma-separated names |
| 5 | `cast` | `str` | 7,982 | 825 | 9.37% | 7,692 | Comma-separated actor names |
| 6 | `country` | `str` | 7,976 | 831 | 9.44% | 748 | Comma-separated country names |
| 7 | `date_added` | `str` | 8,797 | 10 | 0.11% | 1,767 | `September 25, 2021` |
| 8 | `release_year` | `int64` | 8,807 | 0 | 0.00% | 74 | `1925` – `2021` |
| 9 | `rating` | `str` | 8,803 | 4 | 0.05% | 17 | `TV-MA`, `TV-14`, `R`, `PG-13`, etc. |
| 10 | `duration` | `str` | 8,804 | 3 | 0.03% | 220 | `90 min`, `2 Seasons` |
| 11 | `listed_in` | `str` | 8,807 | 0 | 0.00% | 514 | Comma-separated genre tags |
| 12 | `description` | `str` | 8,807 | 0 | 0.00% | 8,775 | Free-text synopsis |

---

### 1.2 First Five Records (`df.head(5)`)
| `show_id` | `type` | `title` | `director` | `country` | `date_added` | `release_year` | `rating` | `duration` | `listed_in` |
|---|---|---|---|---|---|---:|---|---|---|
| `s1` | Movie | Dick Johnson Is Dead | Kirsten Johnson | United States | September 25, 2021 | 2020 | PG-13 | 90 min | Documentaries |
| `s2` | TV Show | Blood & Water | NaN | South Africa | September 24, 2021 | 2021 | TV-MA | 2 Seasons | International TV Shows, TV Dramas, TV Mysteries |
| `s3` | TV Show | Ganglands | Julien Leclercq | NaN | September 24, 2021 | 2021 | TV-MA | 1 Season | Crime TV Shows, International TV Shows, TV Action & Adventure |
| `s4` | TV Show | Jailbirds New Orleans | NaN | NaN | September 24, 2021 | 2021 | TV-MA | 1 Season | Docuseries, Reality TV |
| `s5` | TV Show | Kota Factory | NaN | India | September 24, 2021 | 2021 | TV-MA | 2 Seasons | International TV Shows, Romantic TV Shows, TV Comedies |

### 1.3 Last Five Records (`df.tail(5)`)
| `show_id` | `type` | `title` | `director` | `country` | `date_added` | `release_year` | `rating` | `duration` | `listed_in` |
|---|---|---|---|---|---|---:|---|---|---|
| `s8803` | Movie | Zodiac | David Fincher | United States | November 20, 2019 | 2007 | R | 158 min | Cult Movies, Dramas, Thrillers |
| `s8804` | TV Show | Zombie Dumb | NaN | NaN | July 1, 2019 | 2018 | TV-Y7 | 2 Seasons | Kids' TV, Korean TV Shows, TV Comedies |
| `s8805` | Movie | Zombieland | Ruben Fleischer | United States | November 1, 2019 | 2009 | R | 88 min | Comedies, Horror Movies |
| `s8806` | Movie | Zoom | Peter Hewitt | United States | January 11, 2020 | 2006 | PG | 88 min | Children & Family Movies, Comedies |
| `s8807` | Movie | Zubaan | Mozez Singh | India | March 2, 2019 | 2015 | TV-14 | 111 min | Dramas, International Movies, Music & Musicals |

---

### 1.4 Numerical & Categorical Summaries

#### Numerical Column (`release_year`)
| Metric | Value |
|---|---:|
| Count | 8,807 |
| Mean | 2014.18 |
| Std Dev | 8.82 |
| Min | 1925 |
| 25% (Q1) | 2013 |
| 50% (Median) | 2017 |
| 75% (Q3) | 2019 |
| Max | 2021 |

#### Categorical Columns Highlights (`df.describe(include=['object', 'string'])`)
- **`type`:** 2 unique values; top = `Movie` (6,131).
- **`title`:** 8,804 exact unique strings across 8,807 rows (indicating exact title repeats like `15-Aug`, `22-Jul`, `Feb-09`, plus case/whitespace variants).
- **`director`:** 4,528 unique string combinations; top raw value = `Rajiv Chilaka` (19 exact; 22 including co-directed credits).
- **`cast`:** 7,692 unique cast strings; top single-value entry = `David Attenborough` (19).
- **`country`:** 748 unique country strings; top raw value = `United States` (2,818 single-country; 3,688 including co-productions).
- **`date_added`:** 1,767 unique strings; most frequent addition date = `January 1, 2020` (109 titles).
- **`rating`:** 17 unique values in raw data (14 legitimate ratings + 3 misfiled duration strings).
- **`duration`:** 220 unique strings (`min` for Movies, `Season`/`Seasons` for TV Shows).
- **`listed_in`:** 514 unique multi-genre combinations; top = `Dramas, International Movies` (362).

---

## Part 2: Dataset Quality Assessment Findings

### 2.1 Missing Values Breakdown by Content Type
| Column | Total Missing | Movies Missing | TV Shows Missing | Root Cause Observation |
|---|---:|---:|---:|---|
| `director` | 2,634 (29.91%) | 188 | 2,446 | **92.86%** of missing directors occur in TV Shows, where series utilize episodic directors/showrunners rather than a single credited director. |
| `country` | 831 (9.44%) | 440 | 391 | Unattributed origin metadata across both formats. |
| `cast` | 825 (9.37%) | 475 | 350 | Common in documentaries, stand-up specials, and nature/reality series. |
| `date_added` | 10 (0.11%) | 0 | 10 | All 10 missing addition dates belong to older licensed TV Shows (`Frasier`, `Friends`, `Maron`, `Anthony Bourdain: Parts Unknown`, etc.). |
| `rating` | 4 (0.05%) | 2 | 2 | `s5990`, `s6828`, `s7313`, `s7538` lack maturity rating codes. |
| `duration` | 3 (0.03%) | 3 | 0 | Caused entirely by column-shifted values on `s5542`, `s5795`, `s5814`. |

### 2.2 Duplicate Records Assessment
- **Exact full-row duplicates (`df.duplicated()`):** `0` (because `show_id` is unique for every record).
- **Semantic duplicates on normalized `(title, type, release_year)`:** **7 duplicate pairs** (`14` rows involved):
  1. `15-Aug` (Movie, 2019) — `s3963` & `s5967`
  2. `22-Jul` (Movie, 2018) — `s4523` & `s5966`
  3. `Feb-09` (TV Show, 2018) — `s3997` & `s5965`
  4. `Consequences` vs. `Consequences\u00a0` (Movie, 2014) — `s3372` & `s6530` (hidden trailing non-breaking space)
  5. `Esperando la carroza` vs. `Esperando La Carroza` (Movie, 1985) — `s304` & `s6706` (casing difference)
  6. `Love in a Puff` vs. `Love In A Puff` (Movie, 2010) — `s160` & `s7346` (casing difference)
  7. `Sin senos sí hay paraíso` vs. `Sin Senos sí Hay Paraíso` (TV Show, 2018) — `s1271` & `s8023` (casing difference)

### 2.3 Format Inconsistencies
1. **Mixed Units in `duration`:** Combines `min` (`6,128` Movies) with `Season` (`1,793` TV Shows) and `Seasons` (`883` TV Shows), preventing numeric aggregation without regex extraction and unit separation.
2. **Whitespace in `date_added`:** `88` records contain leading/trailing whitespace (e.g., `" August 4, 2017"`). Once trimmed, **0** records fail datetime parsing (date span: `2008-01-01` to `2021-09-25`).
3. **Delimited Multi-Value Columns:** `country`, `listed_in`, `director`, and `cast` store comma-separated strings (with up to 3 genres and dozens of cast members per row).

### 2.4 Invalid & Unusual Values
1. **Column-Shift Anomaly (`rating` -> `duration`):**
   - `s5542` (*Louis C.K. 2017*): `rating="74 min"`, `duration=NaN`
   - `s5795` (*Louis C.K.: Hilarious*): `rating="84 min"`, `duration=NaN`
   - `s5814` (*Louis C.K.: Live at the Comedy Store*): `rating="66 min"`, `duration=NaN`
2. **Negative Acquisition Lag (`year_added < release_year`):** `14` titles show `date_added` earlier than `release_year` (e.g., renewed Netflix Originals like *BoJack Horseman*, *Fuller House*, *Sense8*, where `release_year` reflects a newer season while `date_added` captures initial series launch).
3. **Runtime Outliers:** `16` short-form Movies are under 15 minutes (minimum `3 min`, *Silent*), and `3` epic/compiled Movies exceed 240 minutes (maximum `312 min`, *Black Mirror: Bandersnatch*). These are valid catalog records, not data corruption.

### 2.5 Text Encoding & Whitespace Diagnostics
| Column | Leading/Trailing Space | Non-Breaking Space (`\u00a0`) | Replacement Char (`\ufffd`) | Valid Non-ASCII Records |
|---|---:|---:|---:|---:|
| `title` | 1 | 5 | 0 | 223 |
| `director` | 0 | 0 | 0 | 355 |
| `cast` | 0 | 0 | 0 | 1,324 |
| `date_added` | 88 | 0 | 0 | 0 |
| `description` | 0 | 9 | 0 | 1,297 |

No corrupt UTF-8 replacement characters (`\ufffd`) exist; international diacritics and scripts are intact, while `\u00a0` non-breaking spaces and stray whitespace must be normalized.

---

## Part 3: Data Quality Documentation & Handling Strategy

To preserve maximum analytical coverage (**never dropping valid records unnecessarily**), each quality issue is resolved systematically in `Backend/preprocessing/`:

| Issue ID | Category | Affected Scope | Handling Strategy | Implementing Module |
|---|---|---|---|---|
| **DQ-01** | Whitespace & `\u00a0` encoding | 88 `date_added`, 6 `title`, 9 `description` | Replace `\u00a0` with standard space and `.str.strip()` across all string columns; convert empty strings back to `pd.NA`. | `clean_data.py` |
| **DQ-02** | Semantic duplicates | 7 duplicate pairs (14 rows) | Deduplicate on normalized `(title, type, release_year)`, keeping the record with fewest null fields (`8,807 -> 8,800` rows). | `remove_duplicates.py` |
| **DQ-03** | Shifted `rating`/`duration` | 3 rows (`s5542`, `s5795`, `s5814`) | Match `^\d+\s*min$` in `rating` when `duration` is null; move value to `duration` and reset `rating` to `NaN` for imputation. | `handle_missing_values.py` |
| **DQ-04** | Missing `director`, `cast`, `country`, `rating` | 2,632 / 825 / 830 / 7 rows (post-dedup & shift fix) | Impute with `'Unknown'` rather than dropping ~38% of the catalog or conflating missing ratings with explicit `'NR'` (Not Rated). | `handle_missing_values.py` |
| **DQ-05** | Missing `date_added` | 10 TV Shows | Retain all 10 records in the master catalog with `date_added_parsed = NaT` and nullable `Int64` `year_added`; exclude only from time-series aggregations. | `handle_missing_values.py`, `feature_engineering.py` |
| **DQ-06** | Mixed `duration` units | 8,800 rows | Parse into numeric `duration_value`, `duration_unit`, `movie_duration_min`, `tv_seasons`, and `duration_category`. | `feature_engineering.py` |
| **DQ-07** | Multi-value delimited text | `country`, `listed_in`, `director`, `cast` | Preserve original strings, extract `primary_country`/`primary_genre` & counts, and use `explode_csv_column()` during attribution analysis. | `feature_engineering.py`, `analysis/__init__.py` |
| **DQ-08** | Negative acquisition lag | 14 renewed series | Clip `content_age_at_addition` at `0` so renewed multi-season debuts do not produce misleading negative ages. | `feature_engineering.py` |
