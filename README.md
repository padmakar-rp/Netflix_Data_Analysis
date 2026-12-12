# Netflix Movies & TV Shows – Exploratory Data Analysis & Interactive Dashboard

An end-to-end **Data Analytics & Full-Stack Visualization** project analyzing Netflix's content catalog (`netflix_movies.csv`) across format mix, geographic diversity, genre positioning, maturity ratings, runtime depth, seasonality, and acquisition latency.

---

## Key Highlights (Verified Pipeline Output)
- **Cleaned Catalog:** `8,800` unique titles (7 semantic duplicates removed from `8,807` raw rows; 3 column-shifted runtime entries repaired; 21 engineered features added).
- **Format Split:** `6,126` Movies (**69.61%**) vs. `2,674` TV Shows (**30.39%**).
- **Global Footprint:** `122` countries and `42` genre categories; **60.79%** of known-country primary titles originate from the US, India, and the UK.
- **Peak Expansion:** **2019** (`2,012` titles added), with TV Shows rising to **33.71%** of annual additions in 2021.
- **Interactive Dashboard:** Client-side cross-filtering across all 8,800 titles, interactive SVG charts, a Python Matplotlib/Seaborn chart gallery, sortable title explorer, and filtered CSV export.

---

## Project Structure
```text
Netflix_Data_Analysis/
├── Business/
│   ├── business_requirements.md
│   ├── business_problems.md
│   └── business_questions.md
├── Backend/
│   ├── data/netflix_movies.csv
│   ├── preprocessing/
│   │   ├── clean_data.py
│   │   ├── handle_missing_values.py
│   │   ├── remove_duplicates.py
│   │   └── feature_engineering.py
│   ├── analysis/
│   │   ├── exploratory_data_analysis.py
│   │   ├── content_analysis.py
│   │   ├── country_analysis.py
│   │   ├── genre_analysis.py
│   │   └── yearly_analysis.py
│   ├── visualizations/
│   │   ├── generate_charts.py
│   │   └── save_charts.py
│   └── outputs/
│       ├── cleaned_netflix_data.csv
│       ├── analysis_summary.json
│       └── charts/
├── Frontend/
│   ├── index.html
│   ├── css/style.css
│   ├── js/dashboard.js
│   └── assets/
│       ├── dashboard_data.json
│       └── charts/
├── Documentation/
│   ├── project_overview.md
│   ├── function_documentation.md
│   ├── data_connectivity.md
│   ├── data_flow_documentation.md
│   └── system_architecture.md
├── Report/
│   ├── final_data_analysis_report.md
│   ├── business_insights.md
│   ├── recommendations.md
│   └── charts/
├── main.py
└── requirements.txt
```

---

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the End-to-End Analytics Pipeline
```bash
python main.py
```
This cleans the dataset, executes all 5 analytical modules, generates 12 high-resolution charts (synced to `Backend/outputs/charts/`, `Frontend/assets/charts/`, and `Report/charts/`), and builds `Frontend/assets/dashboard_data.json`.

### 3. Launch the Integrated Flask API & Dashboard
```bash
python main.py --serve
```
Or start only the Flask server (if `cleaned_netflix_data.csv` is already generated):
```bash
python Backend/app.py
```
Open `http://127.0.0.1:5000` in your browser.

---

## Hosting as a Web Application on GitHub Pages

The `Frontend/` dashboard runs fully client-side using the pre-generated `Frontend/assets/dashboard_data.json` snapshot, bundled `Chart.js` (`Frontend/js/chart.umd.min.js`), and generated chart images (`Frontend/assets/charts/`), requiring no Python server in production.

### Option A — Deploy via GitHub Actions (Recommended)
1. Open your repository on GitHub → **Settings** → **Pages**.
2. Under **Build and deployment → Source**, select **GitHub Actions**.
3. The included workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) automatically deploys `Frontend/` to `https://padmakar-rp.github.io/Netflix_Data_Analysis/` on every push to `main`.

### Option B — Deploy from Branch
1. Open **Settings** → **Pages** → **Source**: **Deploy from a branch**.
2. Select branch `main` and folder `/ (root)`, then click **Save**.
3. The root `index.html` redirects visitors directly to `Frontend/`.
