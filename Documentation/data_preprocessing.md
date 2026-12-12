# Data Preprocessing Documentation (Milestone 3)

## 1. Overview
The preprocessing layer in `Backend/preprocessing/` transforms the raw Netflix catalog ([netflix_movies.csv](../Backend/data/netflix_movies.csv)) into an analysis-ready dataset ([cleaned_netflix_data.csv](../Backend/outputs/cleaned_netflix_data.csv)) without modifying or overwriting the raw source file.

---

## 2. Modular Preprocessing Pipeline Steps

| Step | Function | Module | Responsibility & Error Handling |
|---:|---|---|---|
| 1 | `load_dataset()` | `clean_data.py` | Verifies file existence (`FileNotFoundError`), rejects empty CSVs, and validates presence of all 12 required columns (`ValueError`). |
| 2 | `inspect_dataset_info()` | `clean_data.py` | Captures initial row/column counts, column dtypes, null counts, exact duplicate count, and memory footprint. |
| 3 | `clean_text_columns()` | `clean_data.py` | Replaces non-breaking spaces (`\u00a0`), collapses repeated internal whitespace, trims ends, and restores blank strings to `pd.NA`. |
| 4 | `remove_duplicates()` | `remove_duplicates.py` | Drops exact duplicates (`0` found) and semantic duplicates across normalized `(title, type, release_year)`, keeping the row with fewest nulls (`8,807 -> 8,800` rows). |
| 5 | `handle_missing_values()` | `handle_missing_values.py` | Calls `fix_shifted_rating_duration()` to move `74 min` / `84 min` / `66 min` from `rating` to `duration` (`s5542`, `s5795`, `s5814`), imputes `director`/`cast`/`country`/`rating` nulls as `'Unknown'`, applies type-aware duration fallbacks, and preserves 10 missing `date_added` values as `NaT`. |
| 6 | `convert_date_columns()` | `feature_engineering.py` | Strips stray spaces on `date_added` and parses into `date_added_parsed` (`datetime64[ns]`) with `errors="coerce"`. |
| 7 | `extract_year_and_month()` | `feature_engineering.py` | Derives `year_added`, `month_added_num`, `month_added`, `added_quarter`, `content_age_at_addition` (clipped at `0`), `is_recent_release`, and `release_decade`. |
| 8 | `separate_movie_duration_and_seasons()` | `feature_engineering.py` | Extracts numeric `duration_value` and normalized `duration_unit` (`min` vs `Season`), plus `movie_duration_min`, `tv_seasons`, and `duration_category`. |
| 9 | `split_multiple_countries()` | `feature_engineering.py` | Standardizes comma spacing in `country`, extracts `primary_country`, counts countries (`country_count`), and flags `is_international_coproduction`. |
| 10 | `split_multiple_genres()` | `feature_engineering.py` | Standardizes comma spacing in `listed_in`, extracts `primary_genre`, and computes `genre_count`. |
| 11 | `process_cast_and_directors()` | `feature_engineering.py` | Standardizes comma spacing in `cast` and `director`, computes `cast_count`, `has_director`, and maps `rating` -> `audience_segment`. |
| 12 | `correct_data_types()` | `clean_data.py` | Casts integer fields to nullable `Int64`, `release_year` to `int64`, flags to `bool`, and `date_added_parsed` to `datetime64`. |
| 13 | `validate_cleaned_dataset()` | `clean_data.py` | Enforces schema completeness, non-null guarantees, valid `type` values (`Movie`, `TV Show`), positive `duration_value`, and `0` remaining semantic duplicates. |
| 14 | `export_cleaned_dataset()` | `clean_data.py` | Verifies destination path is distinct from `raw_path` (protecting original data from overwrite) and saves UTF-8 CSV to `Backend/outputs/cleaned_netflix_data.csv`. |

---

## 3. Execution Instructions

Run only preprocessing:
```bash
python -m Backend.preprocessing.clean_data
```

Run the full analytics pipeline:
```bash
python main.py
```

---

## 4. Transformation Outcome
- **Raw Dataset:** `8,807` rows × `12` columns (unchanged at `Backend/data/netflix_movies.csv`)
- **Cleaned Dataset:** `8,800` rows × `33` columns (saved at `Backend/outputs/cleaned_netflix_data.csv`)
- **Validation Status:** `PASSED` (`0` semantic duplicates remaining, `0` invalid types, `0` null categorical fields, `3` shifted rows repaired)
