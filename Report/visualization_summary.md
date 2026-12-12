# Visualization Summary (Milestone 5)

**Scripts:** [generate_charts.py](../Backend/visualizations/generate_charts.py), [save_charts.py](../Backend/visualizations/save_charts.py)  
**Libraries Used:** `pandas`, `numpy`, `matplotlib`, `seaborn`  
**Output Directories (Synchronized):**
- `Backend/outputs/charts/`
- `Frontend/assets/charts/`
- `Report/charts/`

---

## Generated Charts Inventory (12 High-Resolution PNGs @ 200 DPI)

| # | Chart Type | Filename | Analytical Purpose & Design Choice |
|---:|---|---|---|
| 1 | **Bar Chart** | `01_movies_vs_tv_shows_bar.png` | Compares total Movies (`6,126`) vs. TV Shows (`2,674`) with zero-based Y-axis, exact count/percentage labels, and legend. |
| 2 | **Pie Chart** | `02_content_type_pie.png` | Visualizes binary share split (**69.61%** Movies vs. **30.39%** TV Shows) with legible bottom legend. |
| 3 | **Horizontal Bar Chart** | `03_top_10_countries_hbar.png` | Ranks top 10 countries stacked by Movies vs. TV Shows (`United States` 3,688, `India` 1,045, `UK` 806, etc.) for readable country labels. |
| 4 | **Bar Chart** | `04_top_10_genres_bar.png` | Displays top 10 `listed_in` categories stacked by format with angled X-labels and direct totals. |
| 5 | **Line Chart** | `05_content_release_trends_line.png` | Tracks original `release_year` volume (`2000–2021`) across Total, Movies, and TV Shows, annotating peak release year **2018** (`1,144` titles). |
| 6 | **Line Chart** | `06_netflix_addition_trends_line.png` | Tracks Netflix `year_added` expansion (`2012–2021`), annotating peak addition year **2019** (`2,012` titles) and noting the Sep 25, 2021 cutoff for 2021. |
| 7 | **Pie Chart** | `07_content_rating_pie.png` | Groups top 7 maturity ratings (`TV-MA` 36.41%, `TV-14` 24.52%, etc.) plus `"Other Ratings"` to avoid overlapping micro-slice labels. |
| 8 | **Histogram** | `08_movie_duration_histogram.png` | Plots Movie runtime distribution (`n = 6,126`) with KDE curve and vertical reference lines for Mean (`99.55 min`) and Median (`98 min`). |
| 9 | **Bar Chart** | `09_tv_show_seasons_bar.png` | Shows TV Show depth (`1 Season` = 67.02% / 1,792 shows down to `6+ Seasons`) with count + share annotations. |
| 10 | **Bar Chart** | `10_top_10_directors_bar.png` | Ranks top 10 directors excluding `'Unknown'` placeholders (`Rajiv Chilaka` 22, `Jan Suter` 21, `Raúl Campos` 19). |
| 11 | **Scatter Plot** | `11_release_year_vs_duration_scatter.png` | Plots `release_year` vs. `movie_duration_min` across `6,126` Movies with low-alpha points (`0.28`) to avoid overplotting and a modern-era (`1960–2021`) linear trend line (`-0.81 min/yr`, computed via `np.polyfit`). |
| 12 | **Heatmap** | `12_numeric_correlation_heatmap.png` | Displays Pearson correlations across 6 non-tautological numeric features for Movies (`n = 6,126`) with diverging `RdBu_r` scale centered at `0.0` (`-1` to `+1`), highlighting `Movie Duration` vs. `Genre Count` (`r = +0.41`) and `Cast Size` (`r = +0.34`). |

---

## Visual Integrity Standards Applied
- **Zero-Baseline Bar Charts:** All bar and horizontal bar charts start at `0` so visual bar lengths stay proportional to counts.
- **No Misleading Truncation or Overcrowding:** Rare rating slices (`<2%`) are cleanly aggregated in the rating pie chart; scatter points use transparency (`alpha=0.28`); correlation heatmap excludes derived algebraic tautologies (`content_age_at_addition = year_added - release_year`).
- **Consistent Styling:** Unified Netflix dark theme (`#141414` canvas, `#1E1E1E` plot background, `#E50914` Netflix Red for Movies, `#00B4D8` Teal for TV Shows, `#F5C518` Gold for totals/medians).
