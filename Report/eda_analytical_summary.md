# Exploratory Data Analysis (EDA): Analytical Summary & Key Statistical Findings (Milestone 4)

**EDA Scripts:**
- [exploratory_data_analysis.py](../Backend/analysis/exploratory_data_analysis.py)
- [content_analysis.py](../Backend/analysis/content_analysis.py)
- [country_analysis.py](../Backend/analysis/country_analysis.py)
- [genre_analysis.py](../Backend/analysis/genre_analysis.py)
- [yearly_analysis.py](../Backend/analysis/yearly_analysis.py)

**Structured Output:** [analysis_summary.json](../Backend/outputs/analysis_summary.json)

---

## 1. Content Analysis
| Metric | Value | Share |
|---|---:|---:|
| **Total Unique Titles** | 8,800 | 100.00% |
| **Total Movies** | 6,126 | 69.61% |
| **Total TV Shows** | 2,674 | 30.39% |

- **Format Ratio:** Movies outnumber TV Shows by **2.29 : 1** across the cumulative catalog.
- **Growth Trend:** While Movies make up the majority every year, TV Shows expanded from **25.03%** of annual additions in 2018 to **29.32%** (2019), **31.67%** (2020), and **33.71%** (2021).

---

## 2. Country Analysis
- **Total Unique Countries Represented:** `122` (excluding `830` `'Unknown'` titles).
- **Market Concentration:** The top 3 primary producing countries (United States, India, United Kingdom) account for **60.79%** of all known-country titles.

### Top 10 Content-Producing Countries (All Credited Appearances)
| Rank | Country | Total Titles | Movies | TV Shows | Movie % | TV Show % |
|---:|---|---:|---:|---:|---:|---:|
| 1 | United States | 3,688 | 2,751 | 937 | 74.59% | 25.41% |
| 2 | India | 1,045 | 961 | 84 | 91.96% | 8.04% |
| 3 | United Kingdom | 806 | 534 | 272 | 66.25% | 33.75% |
| 4 | Canada | 445 | 319 | 126 | 71.69% | 28.31% |
| 5 | France | 393 | 303 | 90 | 77.10% | 22.90% |
| 6 | Japan | 318 | 119 | 199 | 37.42% | 62.58% |
| 7 | Spain | 232 | 171 | 61 | 73.71% | 26.29% |
| 8 | South Korea | 231 | 61 | 170 | 26.41% | 73.59% |
| 9 | Germany | 226 | 182 | 44 | 80.53% | 19.47% |
| 10 | Mexico | 169 | 111 | 58 | 65.68% | 34.32% |

### Multiple-Country Production Analysis (Known-Country Titles = 7,970)
- **Single-Country Productions:** `6,657` titles (**83.53%** of known-country titles).
- **Multi-Country Co-Productions (`2+` countries):** `1,313` titles (**16.47%** of known-country titles), including `868` two-country (10.89%), `271` three-country (3.40%), `115` four-country (1.44%), and up to `12` co-producing countries on a single title.

---

## 3. Genre Analysis
- **Total Unique Categories (`listed_in`):** `42`
- **Multi-Genre Depth:** `42.32%` (3,724) carry 3 genre tags, `34.73%` (3,056) carry 2 tags, and `22.95%` (2,020) carry 1 tag.

### Top 10 Content Categories Overall
| Rank | Genre Category | Total Titles | Catalog Coverage (%) | Format |
|---:|---|---:|---:|---|
| 1 | International Movies | 2,749 | 31.24% | Movie |
| 2 | Dramas | 2,423 | 27.53% | Movie |
| 3 | Comedies | 1,671 | 18.99% | Movie |
| 4 | International TV Shows | 1,349 | 15.33% | TV Show |
| 5 | Documentaries | 869 | 9.88% | Movie |
| 6 | Action & Adventure | 859 | 9.76% | Movie |
| 7 | TV Dramas | 761 | 8.65% | TV Show |
| 8 | Independent Movies | 755 | 8.58% | Movie |
| 9 | Children & Family Movies | 641 | 7.28% | Movie |
| 10 | Romantic Movies | 616 | 7.00% | Movie |

### Movie vs. TV Show Top 5 Genre Comparison
- **Top Movie Genres:** `International Movies` (2,749), `Dramas` (2,423), `Comedies` (1,671), `Documentaries` (869), `Action & Adventure` (859).
- **Top TV Show Genres:** `International TV Shows` (1,349), `TV Dramas` (761), `TV Comedies` (581), `Crime TV Shows` (470), `Kids' TV` (451).

---

## 4. Yearly Analysis
- **Release Year Distribution (`1925–2021`):**
  - Peak original release year: **2018** (`1,144` titles), followed by **2017** (`1,032`), **2019** (`1,029`), **2020** (`953`), and **2016** (`902`).
  - Decade concentration: **2010s** (`5,921` titles, 67.28%), **2020s** (`1,545`), **2000s** (`810`), **1990s** (`274`).
- **Netflix Addition Trends (`2008–2021`, `8,790` dated titles):**
  - Rapid scaling from `82` titles (2015) -> `429` (+423.17% YoY in 2016) -> `1,188` (+176.92% in 2017) -> `1,646` (+38.55% in 2018) -> **Peak 2019 (`2,012`, +22.24% YoY)**.
  - Moderated to `1,879` (-6.61% in 2020) and `1,498` in partial-year 2021 (through Sep 25, 2021).
- **Seasonality & Freshness:** **July** (`826`) and **December** (`813`) lead monthly uploads; **55.02%** of dated titles are fresh releases (`<=1 yr` lag), led by TV Shows (**67.42%**, median `0.0` yrs) vs. Movies (**49.62%**, median `2.0` yrs).

---

## 5. Rating Analysis
| Rating | Total | Share (%) | Movies | TV Shows | Audience Segment |
|---|---:|---:|---:|---:|---|
| `TV-MA` | 3,204 | 36.41% | 2,060 | 1,144 | Adults & Mature |
| `TV-14` | 2,158 | 24.52% | 1,426 | 732 | Teens & Family |
| `TV-PG` | 863 | 9.81% | 540 | 323 | Teens & Family |
| `R` | 798 | 9.07% | 796 | 2 | Adults & Mature |
| `PG-13` | 490 | 5.57% | 490 | 0 | Teens & Family |
| `TV-Y7` | 334 | 3.80% | 139 | 195 | Kids |
| `TV-Y` | 307 | 3.49% | 131 | 176 | Kids |
| `PG` | 287 | 3.26% | 287 | 0 | Teens & Family |
| `TV-G` | 220 | 2.50% | 126 | 94 | Kids |

- **Format-Rating Divergence:** MPAA theatrical codes (`PG-13`, `PG`, `G`, `R`) concentrate almost exclusively in Movies (`796` of `798` `R` titles are Movies), whereas TV parental codes (`TV-Y7`, `TV-Y`) skew toward TV Shows (`58.38%` and `57.33%` TV Shows, respectively).

---

## 6. Duration Analysis
- **Movie Duration Statistics (`n = 6,126`):**
  - **Mean:** `99.55 min` | **Median:** `98.0 min` | **Std Dev:** `28.29 min`
  - **Quartiles / Extremes:** Min `3 min`, Q1 `87.0 min`, Q3 `114.0 min`, 90th percentile `133.0 min`, Max `312 min`.
  - **Buckets:** Standard (`60–120 min`) = **73.91%** (`4,528`), Long (`>120 min`) = **18.61%** (`1,140`), Short (`<60 min`) = **7.48%** (`458`).
- **TV Show Season Distribution (`n = 2,674`, Mean = `1.76` seasons):**
  - `1 Season`: **1,792 (67.02%)**
  - `2 Seasons`: **425 (15.89%)**
  - `3 Seasons`: **198 (7.40%)**
  - `4 Seasons`: **95 (3.55%)**
  - `5+ Seasons`: **164 (6.13%)** (maximum `17` seasons)

---

## 7. Cast and Director Analysis
*(Computed after excluding `'Unknown'` placeholders so missing credits do not skew rankings)*

| Rank | Top Directors | Titles | Top Actors / Cast | Titles |
|---:|---|---:|---|---:|
| 1 | Rajiv Chilaka | 22 | Anupam Kher | 43 |
| 2 | Jan Suter | 21 | Shah Rukh Khan | 35 |
| 3 | Raúl Campos | 19 | Julie Tejwani | 33 |
| 4 | Suhas Kadav | 16 | Naseeruddin Shah | 32 |
| 5 | Marcus Raboy | 16 | Takahiro Sakurai | 32 |
| 6 | Jay Karas | 15 | Rupa Bhimani | 31 |
| 7 | Cathy Garcia-Molina | 13 | Akshay Kumar | 30 |
| 8 | Youssef Chahine | 12 | Om Puri | 30 |
| 9 | Martin Scorsese | 12 | Yuki Kaji | 29 |
| 10 | Jay Chapman | 12 | Amitabh Bachchan | 28 |

- **Observation:** Animation/children's directors (`Rajiv Chilaka`, `Suhas Kadav`) and stand-up comedy special directors (`Jan Suter`, `Raúl Campos`, `Marcus Raboy`, `Jay Karas`, `Jay Chapman`) dominate director volume, while Indian cinema icons (`Anupam Kher`, `Shah Rukh Khan`) and prolific Japanese/Indian voice actors (`Takahiro Sakurai`, `Julie Tejwani`, `Rupa Bhimani`) lead actor appearances.
