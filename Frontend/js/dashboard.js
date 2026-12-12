"use strict";

/* ============================================================================
 * 1. API CLIENT & DATA TRANSPORT LAYER (Separated from Presentation Logic)
 * ========================================================================== */
const ApiClient = {
  baseUrl: "",
  mode: "flask", // "flask" | "snapshot"

  buildQueryString(paramsObj = {}) {
    const params = new URLSearchParams();
    Object.entries(paramsObj).forEach(([key, val]) => {
      if (val !== undefined && val !== null && val !== "" && val !== "All") {
        params.set(key, String(val));
      }
    });
    const qs = params.toString();
    return qs ? `?${qs}` : "";
  },

  async detectBackend() {
    const isLocalHost =
      window.location.protocol === "file:" ||
      window.location.hostname === "127.0.0.1" ||
      window.location.hostname === "localhost";

    if (!isLocalHost) {
      this.mode = "snapshot";
      return "snapshot";
    }

    const candidates = window.location.protocol === "file:"
      ? ["http://127.0.0.1:5000"]
      : ["", "http://127.0.0.1:5000"];

    for (const candidate of candidates) {
      try {
        const resp = await fetch(`${candidate}/api/health`, {
          headers: { Accept: "application/json" },
        });
        if (resp.ok) {
          const data = await resp.json();
          if (data && data.status === "ok") {
            this.baseUrl = candidate;
            this.mode = "flask";
            return "flask";
          }
        }
      } catch {
        // Try next candidate
      }
    }
    this.mode = "snapshot";
    return "snapshot";
  },

  async fetchJson(endpoint, paramsObj = {}) {
    const url = `${this.baseUrl}${endpoint}${this.buildQueryString(paramsObj)}`;
    let response;
    try {
      response = await fetch(url, { headers: { Accept: "application/json" } });
    } catch (networkErr) {
      throw new Error(`Network error reaching ${endpoint}: ${networkErr.message}`);
    }

    let data = null;
    try {
      data = await response.json();
    } catch {
      data = null;
    }

    if (!response.ok) {
      const serverMsg = data && data.error ? data.error : `HTTP ${response.status} ${response.statusText}`;
      throw new Error(`API error (${endpoint}): ${serverMsg}`);
    }
    return data;
  },

  async fetchSnapshotPayload() {
    const resp = await fetch("assets/dashboard_data.json");
    if (!resp.ok) {
      throw new Error(`Unable to load assets/dashboard_data.json (HTTP ${resp.status})`);
    }
    return resp.json();
  },

  getFilters() {
    return this.fetchJson("/api/filters");
  },
  getOverview(filters) {
    return this.fetchJson("/api/overview", filters);
  },
  getContentTypes(filters) {
    return this.fetchJson("/api/content-types", filters);
  },
  getCountries(filters) {
    return this.fetchJson("/api/countries", { ...filters, top_n: 10 });
  },
  getGenres(filters) {
    return this.fetchJson("/api/genres", { ...filters, top_n: 10 });
  },
  getYearlyTrends(filters) {
    return this.fetchJson("/api/yearly-trends", filters);
  },
  getRatings(filters) {
    return this.fetchJson("/api/ratings", filters);
  },
  getDurations(filters) {
    return this.fetchJson("/api/durations", filters);
  },
  getDirectors(filters) {
    return this.fetchJson("/api/directors", filters);
  },
  getTitles(filters, page, pageSize, sortBy, sortDir) {
    return this.fetchJson("/api/titles", {
      ...filters,
      page,
      page_size: pageSize,
      sort_by: sortBy,
      sort_dir: sortDir,
    });
  },
  getCharts() {
    return this.fetchJson("/api/charts");
  },
  getExportUrl(filters) {
    return `${this.baseUrl}/api/export${this.buildQueryString(filters)}`;
  },
};

/* ============================================================================
 * 2. LOCAL SNAPSHOT AGGREGATOR (Fallback when opened via Live Server / Static HTTP)
 * ========================================================================== */
const SnapshotEngine = {
  records: [],
  summary: null,

  init(payload) {
    this.records = payload.records || [];
    this.summary = payload.summary || null;
  },

  filterRecords(filters) {
    const query = (filters.search || "").toLowerCase();
    return this.records.filter((r) => {
      if (filters.type && filters.type !== "All" && r.type !== filters.type) return false;
      if (filters.segment && filters.segment !== "All" && r.audience_segment !== filters.segment) return false;
      if (filters.year_added && filters.year_added !== "All" && String(r.year_added) !== String(filters.year_added)) return false;
      if (filters.country && filters.country !== "All" && !r.country.split(",").some((c) => c.trim() === filters.country)) return false;
      if (filters.genre && filters.genre !== "All" && !r.listed_in.split(",").some((g) => g.trim() === filters.genre)) return false;
      if (query) {
        const hay = `${r.title} ${r.director} ${r.listed_in} ${r.country}`.toLowerCase();
        if (!hay.includes(query)) return false;
      }
      return true;
    });
  },

  splitCount(records, field, excludeUnknown = true) {
    const map = new Map();
    records.forEach((r) => {
      const raw = r[field];
      if (!raw) return;
      raw.split(",").forEach((part) => {
        const name = part.trim();
        if (!name || (excludeUnknown && name === "Unknown")) return;
        if (!map.has(name)) map.set(name, { name, total: 0, movies: 0, tv_shows: 0 });
        const item = map.get(name);
        item.total += 1;
        if (r.type === "Movie") item.movies += 1;
        else item.tv_shows += 1;
      });
    });
    return [...map.values()].sort((a, b) => b.total - a.total);
  },

  getFilterOptions() {
    const segments = [...new Set(this.records.map((r) => r.audience_segment))].sort();
    const countries = this.splitCount(this.records, "country").slice(0, 60).map((c) => ({ name: c.name, count: c.total }));
    const genres = this.splitCount(this.records, "listed_in", false).map((g) => ({ name: g.name, count: g.total }));
    const years = [...new Set(this.records.map((r) => r.year_added).filter(Boolean))].sort((a, b) => b - a);
    return { segments, countries, genres, years };
  },

  computeBundle(filters, page, pageSize, sortKey, sortDir) {
    const filtered = this.filterRecords(filters);
    const total = filtered.length;
    const movies = filtered.filter((r) => r.type === "Movie");
    const tv = filtered.filter((r) => r.type === "TV Show");
    const countriesAll = this.splitCount(filtered, "country");
    const genresAll = this.splitCount(filtered, "listed_in", false);
    const directorsAll = this.splitCount(filtered, "director");

    const releaseYears = filtered.map((r) => r.release_year);
    const movieDurs = movies.map((m) => m.duration_value).filter((v) => v > 0).sort((a, b) => a - b);
    const avgDur = movieDurs.length ? Number((movieDurs.reduce((a, b) => a + b, 0) / movieDurs.length).toFixed(1)) : 0;
    const medDur = movieDurs.length ? movieDurs[Math.floor(movieDurs.length / 2)] : 0;

    const overview = {
      catalog_total: this.records.length,
      filtered_total: total,
      kpis: {
        total_titles: total,
        movie_count: movies.length,
        tv_show_count: tv.length,
        movie_pct: total ? Number(((movies.length / total) * 100).toFixed(2)) : 0,
        tv_show_pct: total ? Number(((tv.length / total) * 100).toFixed(2)) : 0,
        unique_countries: countriesAll.length,
        unique_genres: genresAll.length,
        release_year_min: releaseYears.length ? Math.min(...releaseYears) : null,
        release_year_max: releaseYears.length ? Math.max(...releaseYears) : null,
        date_added_min: this.summary?.eda?.kpis?.date_added_min || "2008-01-01",
        date_added_max: this.summary?.eda?.kpis?.date_added_max || "2021-09-25",
      },
    };

    const contentTypes = {
      type_distribution: [
        { type: "Movie", count: movies.length, share_pct: overview.kpis.movie_pct },
        { type: "TV Show", count: tv.length, share_pct: overview.kpis.tv_show_pct },
      ],
    };

    const knownCountryTitles = filtered.filter((r) => r.country !== "Unknown");
    const coprodTitles = knownCountryTitles.filter((r) => r.country.includes(",")).length;
    const countries = {
      top_countries: countriesAll.slice(0, 10).map((c) => ({
        country: c.name,
        total: c.total,
        movies: c.movies,
        tv_shows: c.tv_shows,
        movie_share_pct: c.total ? Number(((c.movies / c.total) * 100).toFixed(2)) : 0,
        tv_share_pct: c.total ? Number(((c.tv_shows / c.total) * 100).toFixed(2)) : 0,
      })),
      production_scope: {
        coproduction_share_of_known_pct: knownCountryTitles.length
          ? Number(((coprodTitles / knownCountryTitles.length) * 100).toFixed(2))
          : 0,
      },
    };

    const genres = {
      top_genres: genresAll.slice(0, 10).map((g) => ({
        genre: g.name,
        total: g.total,
        movies: g.movies,
        tv_shows: g.tv_shows,
        title_coverage_pct: total ? Number(((g.total / total) * 100).toFixed(2)) : 0,
      })),
      top_movie_genres: this.splitCount(movies, "listed_in", false).slice(0, 10).map((g) => ({ genre: g.name, count: g.total })),
      top_tv_genres: this.splitCount(tv, "listed_in", false).slice(0, 10).map((g) => ({ genre: g.name, count: g.total })),
    };

    const relMap = new Map();
    const addMap = new Map();
    filtered.forEach((r) => {
      if (r.release_year >= 2000) {
        if (!relMap.has(r.release_year)) relMap.set(r.release_year, { year: r.release_year, movies: 0, tv_shows: 0, total: 0 });
        const row = relMap.get(r.release_year);
        row.total += 1;
        if (r.type === "Movie") row.movies += 1;
        else row.tv_shows += 1;
      }
      if (r.year_added) {
        if (!addMap.has(r.year_added)) addMap.set(r.year_added, { year: r.year_added, movies: 0, tv_shows: 0, total: 0 });
        const row = addMap.get(r.year_added);
        row.total += 1;
        if (r.type === "Movie") row.movies += 1;
        else row.tv_shows += 1;
      }
    });
    const dated = filtered.filter((r) => r.lag !== null && r.lag !== undefined);
    const fresh = dated.filter((r) => r.lag <= 1).length;
    const yearly = {
      release_trends: [...relMap.values()].sort((a, b) => a.year - b.year),
      yearly_additions: [...addMap.values()].sort((a, b) => a.year - b.year),
      acquisition_lag: {
        overall_fresh_release_pct: dated.length ? Number(((fresh / dated.length) * 100).toFixed(2)) : 0,
      },
    };

    const ratingMap = new Map();
    const segMap = new Map();
    filtered.forEach((r) => {
      if (!ratingMap.has(r.rating)) ratingMap.set(r.rating, { rating: r.rating, total: 0, movies: 0, tv_shows: 0 });
      const rt = ratingMap.get(r.rating);
      rt.total += 1;
      if (r.type === "Movie") rt.movies += 1;
      else rt.tv_shows += 1;

      if (!segMap.has(r.audience_segment)) segMap.set(r.audience_segment, { segment: r.audience_segment, total: 0 });
      segMap.get(r.audience_segment).total += 1;
    });
    const ratings = {
      rating_distribution: [...ratingMap.values()].sort((a, b) => b.total - a.total),
      audience_segments: [...segMap.values()].map((s) => ({
        ...s,
        share_pct: total ? Number(((s.total / total) * 100).toFixed(2)) : 0,
      })),
    };

    const seasonMap = new Map();
    tv.forEach((t) => {
      if (t.duration_value) {
        seasonMap.set(t.duration_value, (seasonMap.get(t.duration_value) || 0) + 1);
      }
    });
    const durations = {
      movie_duration_stats: { count: movieDurs.length, mean_min: avgDur, median_min: medDur },
      movie_duration_histogram: [
        { label: "<60m", count: movieDurs.filter((d) => d < 60).length },
        { label: "60-89m", count: movieDurs.filter((d) => d >= 60 && d < 90).length },
        { label: "90-119m", count: movieDurs.filter((d) => d >= 90 && d < 120).length },
        { label: "120-149m", count: movieDurs.filter((d) => d >= 120 && d < 150).length },
        { label: "150m+", count: movieDurs.filter((d) => d >= 150).length },
      ],
      tv_season_distribution: [...seasonMap.entries()]
        .sort((a, b) => a[0] - b[0])
        .map(([seasons, count]) => ({
          seasons,
          count,
          share_pct: tv.length ? Number(((count / tv.length) * 100).toFixed(2)) : 0,
        })),
    };

    const withDirector = filtered.filter((r) => r.director && r.director !== "Unknown").length;
    const directors = {
      top_directors: directorsAll.slice(0, 10).map((d) => ({ name: d.name, title_count: d.total })),
      known_director_pct: total ? Number(((withDirector / total) * 100).toFixed(2)) : 0,
    };

    const titles = this.getPagedTitles(filtered, page, pageSize, sortKey, sortDir);
    return { overview, contentTypes, countries, genres, yearly, ratings, durations, directors, titles };
  },

  getPagedTitles(filteredList, page, pageSize, sortKey, sortDir) {
    const sorted = [...filteredList].sort((a, b) => {
      const av = a[sortKey] ?? "";
      const bv = b[sortKey] ?? "";
      const cmp = typeof av === "number" && typeof bv === "number"
        ? av - bv
        : String(av).localeCompare(String(bv));
      return sortDir === "asc" ? cmp : -cmp;
    });
    const totalPages = Math.max(1, Math.ceil(sorted.length / pageSize));
    const safePage = Math.min(Math.max(1, page), totalPages);
    const start = (safePage - 1) * pageSize;
    return {
      total: sorted.length,
      page: safePage,
      page_size: pageSize,
      total_pages: totalPages,
      items: sorted.slice(start, start + pageSize),
    };
  },
};

/* ============================================================================
 * 3. PRESENTATION & DASHBOARD STATE
 * ========================================================================== */
const CHART_TITLES = {
  "01_movies_vs_tv_shows_bar.png": "01. Bar Chart – Movies vs. TV Shows",
  "02_content_type_pie.png": "02. Pie Chart – Content Type Distribution",
  "03_top_10_countries_hbar.png": "03. Horizontal Bar – Top 10 Producing Countries",
  "04_top_10_genres_bar.png": "04. Bar Chart – Top 10 Netflix Genres",
  "05_content_release_trends_line.png": "05. Line Chart – Content Release Trends (2000–2021)",
  "06_netflix_addition_trends_line.png": "06. Line Chart – Netflix Addition Trends (2012–2021)",
  "07_content_rating_pie.png": "07. Pie Chart – Content Rating Distribution",
  "08_movie_duration_histogram.png": "08. Histogram – Movie Duration Distribution",
  "09_tv_show_seasons_bar.png": "09. Bar Chart – TV Show Season Distribution",
  "10_top_10_directors_bar.png": "10. Bar Chart – Top 10 Directors",
  "11_release_year_vs_duration_scatter.png": "11. Scatter Plot – Release Year vs. Movie Duration",
  "12_numeric_correlation_heatmap.png": "12. Heatmap – Movie Numerical Feature Correlations",
};

const PALETTE = {
  red: "#e50914",
  teal: "#00b4d8",
  gold: "#f5c518",
  muted: "#a6a6b2",
  grid: "#2e2e36",
};

const state = {
  chartInstances: {},
  currentTitles: [],
  sortKey: "year_added",
  sortDir: "desc",
  page: 1,
  pageSize: 20,
  totalPages: 1,
};

const els = {
  searchInput: document.getElementById("searchInput"),
  typeFilter: document.getElementById("typeFilter"),
  segmentFilter: document.getElementById("segmentFilter"),
  countryFilter: document.getElementById("countryFilter"),
  genreFilter: document.getElementById("genreFilter"),
  yearFilter: document.getElementById("yearFilter"),
  resetBtn: document.getElementById("resetBtn"),
  exportBtn: document.getElementById("exportBtn"),
  statusBanner: document.getElementById("statusBanner"),
  modalOverlay: document.getElementById("modalOverlay"),
  modalBody: document.getElementById("modalBody"),
  modalCloseBtn: document.getElementById("modalCloseBtn"),
};

function escapeHtml(text) {
  return String(text ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function getActiveFilters() {
  return {
    search: els.searchInput.value.trim(),
    type: els.typeFilter.value,
    segment: els.segmentFilter.value,
    country: els.countryFilter.value,
    genre: els.genreFilter.value,
    year_added: els.yearFilter.value,
  };
}

function showBanner(msg, isWarning = false) {
  els.statusBanner.classList.remove("hidden");
  els.statusBanner.style.background = isWarning ? "#1d222b" : "#2b1417";
  els.statusBanner.style.borderColor = isWarning ? "#00b4d8" : "#e50914";
  els.statusBanner.style.color = isWarning ? "#d8f3ff" : "#ffd5d8";
  els.statusBanner.innerHTML = msg;
}

function hideBanner() {
  els.statusBanner.classList.add("hidden");
  els.statusBanner.innerHTML = "";
}

function configureChartDefaults() {
  if (typeof Chart === "undefined") return;
  Chart.defaults.color = PALETTE.muted;
  Chart.defaults.borderColor = PALETTE.grid;
  Chart.defaults.font.family = '"Segoe UI", system-ui, -apple-system, sans-serif';
}

function renderChart(canvasId, config) {
  if (typeof Chart === "undefined") return;
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  if (state.chartInstances[canvasId]) {
    state.chartInstances[canvasId].destroy();
  }
  state.chartInstances[canvasId] = new Chart(canvas, config);
}

function populateFilterDropdowns(filterMeta) {
  (filterMeta.segments || []).forEach((seg) => els.segmentFilter.add(new Option(seg, seg)));
  (filterMeta.countries || []).forEach((c) =>
    els.countryFilter.add(new Option(`${c.name} (${c.count})`, c.name))
  );
  (filterMeta.genres || []).forEach((g) =>
    els.genreFilter.add(new Option(`${g.name} (${g.count})`, g.name))
  );
  (filterMeta.years || []).forEach((yr) => els.yearFilter.add(new Option(String(yr), String(yr))));
}

function updateKPIs(overview) {
  const k = overview.kpis;
  const catalogTotal = overview.catalog_total || 1;
  const filteredTotal = overview.filtered_total ?? k.total_titles;

  document.getElementById("kpiTotal").textContent = k.total_titles.toLocaleString();
  document.getElementById("kpiTotalMeta").textContent =
    `${((filteredTotal / catalogTotal) * 100).toFixed(1)}% of ${catalogTotal.toLocaleString()} cleaned titles`;

  document.getElementById("kpiMovies").textContent = k.movie_count.toLocaleString();
  document.getElementById("kpiMoviesMeta").textContent = `${k.movie_pct}% of active selection`;

  document.getElementById("kpiTvShows").textContent = k.tv_show_count.toLocaleString();
  document.getElementById("kpiTvMeta").textContent = `${k.tv_show_pct}% of active selection`;

  document.getElementById("kpiCountries").textContent = k.unique_countries.toLocaleString();
  document.getElementById("kpiCountriesMeta").textContent = "Distinct production markets";

  document.getElementById("kpiGenres").textContent = k.unique_genres.toLocaleString();
  document.getElementById("kpiGenresMeta").textContent = "Unique catalog categories";
}

function renderContentCharts(contentData) {
  const dist = contentData.type_distribution || [];
  const movieEntry = dist.find((d) => d.type === "Movie") || { count: 0 };
  const tvEntry = dist.find((d) => d.type === "TV Show") || { count: 0 };

  renderChart("chartContentBar", {
    type: "bar",
    data: {
      labels: ["Movie", "TV Show"],
      datasets: [
        {
          label: "Titles",
          data: [movieEntry.count, tvEntry.count],
          backgroundColor: [PALETTE.red, PALETTE.teal],
          borderRadius: 6,
          barPercentage: 0.55,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { beginAtZero: true, grid: { color: PALETTE.grid } },
        x: { grid: { display: false } },
      },
      onClick: (_, elements) => {
        if (!elements.length) return;
        const clicked = elements[0].index === 0 ? "Movie" : "TV Show";
        els.typeFilter.value = els.typeFilter.value === clicked ? "All" : clicked;
        refreshDashboard();
      },
    },
  });

  renderChart("chartContentPie", {
    type: "doughnut",
    data: {
      labels: ["Movies", "TV Shows"],
      datasets: [
        {
          data: [movieEntry.count, tvEntry.count],
          backgroundColor: [PALETTE.red, PALETTE.teal],
          borderColor: "#18181c",
          borderWidth: 3,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      cutout: "60%",
      plugins: { legend: { position: "bottom" } },
    },
  });
}

function renderCountryCharts(countryData) {
  const top10 = countryData.top_countries || [];
  renderChart("chartCountryTop10", {
    type: "bar",
    data: {
      labels: top10.map((c) => c.country),
      datasets: [
        { label: "Movies", data: top10.map((c) => c.movies), backgroundColor: PALETTE.red, borderRadius: 3 },
        { label: "TV Shows", data: top10.map((c) => c.tv_shows), backgroundColor: PALETTE.teal, borderRadius: 3 },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        x: { stacked: true, beginAtZero: true, grid: { color: PALETTE.grid } },
        y: { stacked: true, grid: { display: false } },
      },
      onClick: (_, elements) => {
        if (!elements.length) return;
        const country = top10[elements[0].index]?.country;
        if (!country) return;
        const exists = [...els.countryFilter.options].some((o) => o.value === country);
        if (exists) {
          els.countryFilter.value = els.countryFilter.value === country ? "All" : country;
          refreshDashboard();
        }
      },
    },
  });

  const top8 = top10.slice(0, 8);
  renderChart("chartCountryComparison", {
    type: "bar",
    data: {
      labels: top8.map((c) => c.country),
      datasets: [
        { label: "Movie Share (%)", data: top8.map((c) => c.movie_share_pct), backgroundColor: PALETTE.red, borderRadius: 3 },
        { label: "TV Show Share (%)", data: top8.map((c) => c.tv_share_pct), backgroundColor: PALETTE.teal, borderRadius: 3 },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        x: { stacked: true, grid: { display: false } },
        y: { stacked: true, min: 0, max: 100, grid: { color: PALETTE.grid } },
      },
    },
  });
}

function renderGenreCharts(genreData) {
  const top10 = genreData.top_genres || [];
  renderChart("chartGenreTop10", {
    type: "bar",
    data: {
      labels: top10.map((g) => g.genre),
      datasets: [
        { label: "Movies", data: top10.map((g) => g.movies), backgroundColor: PALETTE.red },
        { label: "TV Shows", data: top10.map((g) => g.tv_shows), backgroundColor: PALETTE.teal },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        x: { stacked: true, beginAtZero: true, grid: { color: PALETTE.grid } },
        y: { stacked: true, grid: { display: false } },
      },
      onClick: (_, elements) => {
        if (!elements.length) return;
        const genre = top10[elements[0].index]?.genre;
        if (!genre) return;
        const exists = [...els.genreFilter.options].some((o) => o.value === genre);
        if (exists) {
          els.genreFilter.value = els.genreFilter.value === genre ? "All" : genre;
          refreshDashboard();
        }
      },
    },
  });

  const movieTop = (genreData.top_movie_genres || []).slice(0, 5);
  const tvTop = (genreData.top_tv_genres || []).slice(0, 5);
  const combined = [
    ...movieTop.map((g) => ({ label: g.genre, movies: g.count, tv: 0 })),
    ...tvTop.map((g) => ({ label: g.genre, movies: 0, tv: g.count })),
  ];

  renderChart("chartGenreComparison", {
    type: "bar",
    data: {
      labels: combined.map((g) => g.label),
      datasets: [
        { label: "Top Movie Genres", data: combined.map((g) => g.movies), backgroundColor: PALETTE.red, borderRadius: 4 },
        { label: "Top TV Show Genres", data: combined.map((g) => g.tv), backgroundColor: PALETTE.teal, borderRadius: 4 },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        x: { stacked: true, beginAtZero: true, grid: { color: PALETTE.grid } },
        y: { stacked: true, grid: { display: false } },
      },
    },
  });
}

function renderTrendCharts(yearlyData) {
  const relRows = yearlyData.release_trends || [];
  renderChart("chartReleaseTrends", {
    type: "line",
    data: {
      labels: relRows.map((r) => String(r.year)),
      datasets: [
        { label: "Total", data: relRows.map((r) => r.total), borderColor: PALETTE.gold, backgroundColor: PALETTE.gold, tension: 0.25 },
        { label: "Movies", data: relRows.map((r) => r.movies), borderColor: PALETTE.red, backgroundColor: PALETTE.red, tension: 0.25 },
        { label: "TV Shows", data: relRows.map((r) => r.tv_shows), borderColor: PALETTE.teal, backgroundColor: PALETTE.teal, tension: 0.25 },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        y: { beginAtZero: true, grid: { color: PALETTE.grid } },
        x: { grid: { display: false } },
      },
    },
  });

  const addRows = (yearlyData.yearly_additions || []).filter((r) => r.year >= 2012);
  renderChart("chartAdditionTrends", {
    type: "line",
    data: {
      labels: addRows.map((r) => String(r.year)),
      datasets: [
        {
          label: "Total Added",
          data: addRows.map((r) => r.total),
          borderColor: PALETTE.gold,
          backgroundColor: "rgba(245, 197, 24, 0.12)",
          fill: true,
          tension: 0.25,
        },
        { label: "Movies Added", data: addRows.map((r) => r.movies), borderColor: PALETTE.red, backgroundColor: PALETTE.red, tension: 0.25 },
        { label: "TV Shows Added", data: addRows.map((r) => r.tv_shows), borderColor: PALETTE.teal, backgroundColor: PALETTE.teal, tension: 0.25 },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        y: { beginAtZero: true, grid: { color: PALETTE.grid } },
        x: { grid: { display: false } },
      },
      onClick: (_, elements) => {
        if (!elements.length) return;
        const yr = addRows[elements[0].index]?.year;
        if (!yr) return;
        els.yearFilter.value = els.yearFilter.value === String(yr) ? "All" : String(yr);
        refreshDashboard();
      },
    },
  });
}

function renderRatingChart(ratingsData) {
  const topRatings = (ratingsData.rating_distribution || []).slice(0, 9);
  renderChart("chartRatings", {
    type: "bar",
    data: {
      labels: topRatings.map((r) => r.rating),
      datasets: [
        { label: "Movies", data: topRatings.map((r) => r.movies), backgroundColor: PALETTE.red },
        { label: "TV Shows", data: topRatings.map((r) => r.tv_shows), backgroundColor: PALETTE.teal },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { position: "bottom" } },
      scales: {
        x: { stacked: true, grid: { display: false } },
        y: { stacked: true, beginAtZero: true, grid: { color: PALETTE.grid } },
      },
    },
  });
}

function renderDurationCharts(durationData) {
  const mStats = durationData.movie_duration_stats || {};
  const hist = durationData.movie_duration_histogram || [];
  document.getElementById("movieDurationSub").textContent =
    `Mean: ${mStats.mean_min ?? 0} min · Median: ${mStats.median_min ?? 0} min (${(mStats.count ?? 0).toLocaleString()} films)`;

  renderChart("chartMovieDuration", {
    type: "bar",
    data: {
      labels: hist.map((b) => b.label),
      datasets: [{ label: "Movies", data: hist.map((b) => b.count), backgroundColor: PALETTE.red, borderRadius: 4 }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false } },
        y: { beginAtZero: true, grid: { color: PALETTE.grid } },
      },
    },
  });

  const tvDist = durationData.tv_season_distribution || [];
  const totalTv = tvDist.reduce((acc, s) => acc + s.count, 0);
  const seasonBuckets = [
    { label: "1 Season", count: tvDist.filter((s) => s.seasons === 1).reduce((a, b) => a + b.count, 0) },
    { label: "2 Seasons", count: tvDist.filter((s) => s.seasons === 2).reduce((a, b) => a + b.count, 0) },
    { label: "3 Seasons", count: tvDist.filter((s) => s.seasons === 3).reduce((a, b) => a + b.count, 0) },
    { label: "4 Seasons", count: tvDist.filter((s) => s.seasons === 4).reduce((a, b) => a + b.count, 0) },
    { label: "5+ Seasons", count: tvDist.filter((s) => s.seasons >= 5).reduce((a, b) => a + b.count, 0) },
  ];
  document.getElementById("tvSeasonSub").textContent = `Total series in slice: ${totalTv.toLocaleString()}`;

  renderChart("chartTvSeasons", {
    type: "bar",
    data: {
      labels: seasonBuckets.map((b) => b.label),
      datasets: [{ label: "TV Shows", data: seasonBuckets.map((b) => b.count), backgroundColor: PALETTE.teal, borderRadius: 4 }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { grid: { display: false } },
        y: { beginAtZero: true, grid: { color: PALETTE.grid } },
      },
    },
  });
}

function renderDirectorChart(directorData) {
  const topDirs = directorData.top_directors || [];
  document.getElementById("directorSub").textContent =
    `Known director credit coverage: ${directorData.known_director_pct ?? 0}%`;

  renderChart("chartDirectors", {
    type: "bar",
    data: {
      labels: topDirs.map((d) => d.name),
      datasets: [{ label: "Titles", data: topDirs.map((d) => d.title_count), backgroundColor: PALETTE.gold, borderRadius: 4 }],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { beginAtZero: true, grid: { color: PALETTE.grid } },
        y: { grid: { display: false } },
      },
    },
  });
}

function renderInsights(overview, countries, genres, ratings, durations, yearly, directors) {
  const grid = document.getElementById("insightsGrid");
  const k = overview.kpis;
  if (!k.total_titles) {
    grid.innerHTML = `<article class="insight-card"><h4>No Matching Titles</h4><p>Click <strong>Reset</strong> to restore all ${overview.catalog_total.toLocaleString()} catalog titles.</p></article>`;
    return;
  }

  const topCountry = (countries.top_countries || [])[0];
  const topGenre = (genres.top_genres || [])[0];
  const matureSeg = (ratings.audience_segments || []).find((s) => s.segment === "Adults & Mature");
  const kidsSeg = (ratings.audience_segments || []).find((s) => s.segment === "Kids");
  const oneSeason = (durations.tv_season_distribution || []).find((s) => s.seasons === 1);
  const topDirector = (directors.top_directors || [])[0];
  const freshPct = yearly.acquisition_lag?.overall_fresh_release_pct ?? 0;

  const cards = [
    {
      title: "Format Balance",
      body: `Movies represent ${k.movie_pct}% (${k.movie_count.toLocaleString()}) vs. ${k.tv_show_pct}% TV Shows (${k.tv_show_count.toLocaleString()}) in the active selection.`,
    },
    {
      title: "Leading Production Hub",
      body: topCountry
        ? `${escapeHtml(topCountry.country)} leads with ${topCountry.total.toLocaleString()} credited titles (${topCountry.movie_share_pct}% Movies, ${topCountry.tv_share_pct}% TV Shows). Co-productions make up ${countries.production_scope.coproduction_share_of_known_pct}% of attributed titles.`
        : "No country attribution available in this selection.",
    },
    {
      title: "Top Genre Dominance",
      body: topGenre
        ? `${escapeHtml(topGenre.genre)} leads with ${topGenre.total.toLocaleString()} titles (${topGenre.title_coverage_pct}% catalog coverage).`
        : "No genre tags available.",
    },
    {
      title: "Audience & Maturity Skew",
      body: `${matureSeg ? matureSeg.share_pct : 0}% target Adults & Mature audiences, while Kids programming accounts for ${kidsSeg ? kidsSeg.share_pct : 0}%.`,
    },
    {
      title: "TV Season Depth & Freshness",
      body: oneSeason
        ? `${oneSeason.share_pct}% (${oneSeason.count.toLocaleString()}) of TV Shows have 1 Season; ${freshPct}% of dated titles arrive within 0–1 year of release.`
        : `${freshPct}% of dated titles arrive within 0–1 year of release.`,
    },
    {
      title: "Top Creator Output",
      body: topDirector
        ? `${escapeHtml(topDirector.name)} leads credited directors in this view with ${topDirector.title_count} titles (overall director coverage: ${directors.known_director_pct}%).`
        : "No credited directors match this filter slice.",
    },
  ];

  grid.innerHTML = cards
    .map((c) => `<article class="insight-card"><h4>${c.title}</h4><p>${c.body}</p></article>`)
    .join("");
}

function renderTitlesTable(titlesPayload) {
  state.currentTitles = titlesPayload.items || [];
  state.page = titlesPayload.page || 1;
  state.totalPages = titlesPayload.total_pages || 1;

  document.getElementById("tableCount").textContent =
    `Showing ${state.currentTitles.length} of ${(titlesPayload.total || 0).toLocaleString()} matching titles`;
  document.getElementById("pageIndicator").textContent = `Page ${state.page} of ${state.totalPages}`;
  document.getElementById("prevPageBtn").disabled = state.page <= 1;
  document.getElementById("nextPageBtn").disabled = state.page >= state.totalPages;

  const tbody = document.getElementById("catalogTableBody");
  tbody.innerHTML = state.currentTitles
    .map(
      (r) => `
      <tr data-id="${escapeHtml(r.id)}">
        <td><strong>${escapeHtml(r.title)}</strong></td>
        <td><span class="badge ${r.type === "Movie" ? "badge-movie" : "badge-tv"}">${escapeHtml(r.type)}</span></td>
        <td>${escapeHtml(r.primary_country)}</td>
        <td>${r.release_year}</td>
        <td>${r.year_added || "--"}</td>
        <td>${escapeHtml(r.rating)}</td>
        <td>${escapeHtml(r.duration)}</td>
        <td>${escapeHtml(r.listed_in)}</td>
      </tr>
    `
    )
    .join("");

  tbody.querySelectorAll("tr").forEach((tr) => {
    tr.addEventListener("click", () => {
      const rec = state.currentTitles.find((item) => item.id === tr.dataset.id);
      if (rec) openTitleModal(rec);
    });
  });
}

function openTitleModal(rec) {
  els.modalBody.innerHTML = `
    <span class="badge ${rec.type === "Movie" ? "badge-movie" : "badge-tv"}">${escapeHtml(rec.type)}</span>
    <h2 style="margin-top:0.5rem">${escapeHtml(rec.title)}</h2>
    <p style="color:#b3b3bf;margin-top:0.45rem">${escapeHtml(rec.description)}</p>
    <div class="detail-grid">
      <div class="detail-item"><span>Director</span><strong>${escapeHtml(rec.director)}</strong></div>
      <div class="detail-item"><span>Country</span><strong>${escapeHtml(rec.country)}</strong></div>
      <div class="detail-item"><span>Release Year / Added</span><strong>${rec.release_year} / ${rec.year_added || "Unknown"}</strong></div>
      <div class="detail-item"><span>Maturity Rating</span><strong>${escapeHtml(rec.rating)} (${escapeHtml(rec.audience_segment)})</strong></div>
      <div class="detail-item"><span>Duration</span><strong>${escapeHtml(rec.duration)}</strong></div>
      <div class="detail-item"><span>Genres</span><strong>${escapeHtml(rec.listed_in)}</strong></div>
    </div>
  `;
  els.modalOverlay.classList.remove("hidden");
}

function renderGallery(charts) {
  const gallery = document.getElementById("chartGallery");
  gallery.innerHTML = charts
    .map((filename) => {
      const title = CHART_TITLES[filename] || filename;
      const src = `assets/charts/${filename}`;
      return `
        <article class="gallery-card" data-src="${src}" data-title="${escapeHtml(title)}">
          <img src="${src}" alt="${escapeHtml(title)}" loading="lazy" />
          <div class="gallery-caption">${escapeHtml(title)}</div>
        </article>
      `;
    })
    .join("");

  gallery.querySelectorAll(".gallery-card").forEach((card) => {
    card.addEventListener("click", () => {
      els.modalBody.innerHTML = `
        <h3 style="margin-bottom:0.85rem">${escapeHtml(card.dataset.title)}</h3>
        <img class="modal-img" src="${card.dataset.src}" alt="${escapeHtml(card.dataset.title)}" />
      `;
      els.modalOverlay.classList.remove("hidden");
    });
  });
}

function renderAllSections(bundle, modeLabel) {
  const { overview, contentTypes, countries, genres, yearly, ratings, durations, directors, titles } = bundle;
  const k = overview.kpis;
  if (k.release_year_min && k.date_added_min) {
    document.getElementById("datasetMeta").textContent =
      `${modeLabel} · ${overview.catalog_total.toLocaleString()} cleaned titles · Release ${k.release_year_min}–${k.release_year_max} · Added ${k.date_added_min} to ${k.date_added_max}`;
  }

  updateKPIs(overview);
  renderContentCharts(contentTypes);
  renderCountryCharts(countries);
  renderGenreCharts(genres);
  renderTrendCharts(yearly);
  renderRatingChart(ratings);
  renderDurationCharts(durations);
  renderDirectorChart(directors);
  renderInsights(overview, countries, genres, ratings, durations, yearly, directors);
  renderTitlesTable(titles);
}

async function refreshTitlesOnly() {
  const filters = getActiveFilters();
  if (ApiClient.mode === "snapshot") {
    const filtered = SnapshotEngine.filterRecords(filters);
    renderTitlesTable(SnapshotEngine.getPagedTitles(filtered, state.page, state.pageSize, state.sortKey, state.sortDir));
    return;
  }

  try {
    const payload = await ApiClient.getTitles(filters, state.page, state.pageSize, state.sortKey, state.sortDir);
    renderTitlesTable(payload);
  } catch (err) {
    showBanner(`Failed to fetch catalog records: ${escapeHtml(err.message)}`);
  }
}

async function refreshDashboard() {
  const filters = getActiveFilters();
  if (ApiClient.mode === "snapshot") {
    const bundle = SnapshotEngine.computeBundle(filters, state.page, state.pageSize, state.sortKey, state.sortDir);
    renderAllSections(bundle, "Processed Snapshot Mode");
    return;
  }

  try {
    hideBanner();
    const [overview, contentTypes, countries, genres, yearly, ratings, durations, directors, titles] =
      await Promise.all([
        ApiClient.getOverview(filters),
        ApiClient.getContentTypes(filters),
        ApiClient.getCountries(filters),
        ApiClient.getGenres(filters),
        ApiClient.getYearlyTrends(filters),
        ApiClient.getRatings(filters),
        ApiClient.getDurations(filters),
        ApiClient.getDirectors(filters),
        ApiClient.getTitles(filters, state.page, state.pageSize, state.sortKey, state.sortDir),
      ]);

    renderAllSections(
      { overview, contentTypes, countries, genres, yearly, ratings, durations, directors, titles },
      "Flask API Live"
    );
  } catch (err) {
    showBanner(`<strong>Backend API Error:</strong> ${escapeHtml(err.message)}`);
  }
}

function exportSnapshotCsv(filters) {
  const filtered = SnapshotEngine.filterRecords(filters);
  const headers = ["show_id", "type", "title", "director", "country", "release_year", "year_added", "rating", "duration", "listed_in"];
  const csvEscape = (v) => `"${String(v ?? "").replaceAll('"', '""')}"`;
  const lines = [headers.join(",")];
  filtered.forEach((r) => {
    lines.push([r.id, r.type, r.title, r.director, r.country, r.release_year, r.year_added ?? "", r.rating, r.duration, r.listed_in].map(csvEscape).join(","));
  });
  const blob = new Blob([lines.join("\n")], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "filtered_netflix_catalog.csv";
  a.click();
  URL.revokeObjectURL(url);
}

function switchTab(tabName) {
  document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
  document.getElementById(`tab-${tabName}`).classList.add("active");
}

function wireEvents() {
  document.querySelectorAll(".nav-link").forEach((link) => {
    link.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".nav-link").forEach((l) => l.classList.remove("active"));
      link.classList.add("active");
      switchTab("dashboard");
    });
  });

  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".nav-link").forEach((l) => l.classList.remove("active"));
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      switchTab(btn.dataset.tab);
    });
  });

  let searchDebounce = null;
  els.searchInput.addEventListener("input", () => {
    clearTimeout(searchDebounce);
    searchDebounce = setTimeout(() => {
      state.page = 1;
      refreshDashboard();
    }, 220);
  });

  [els.typeFilter, els.segmentFilter, els.countryFilter, els.genreFilter, els.yearFilter].forEach((el) => {
    el.addEventListener("change", () => {
      state.page = 1;
      refreshDashboard();
    });
  });

  els.resetBtn.addEventListener("click", () => {
    els.searchInput.value = "";
    els.typeFilter.value = "All";
    els.segmentFilter.value = "All";
    els.countryFilter.value = "All";
    els.genreFilter.value = "All";
    els.yearFilter.value = "All";
    state.page = 1;
    refreshDashboard();
  });

  els.exportBtn.addEventListener("click", () => {
    const filters = getActiveFilters();
    if (ApiClient.mode === "snapshot") {
      exportSnapshotCsv(filters);
    } else {
      window.location.href = ApiClient.getExportUrl(filters);
    }
  });

  document.getElementById("prevPageBtn").addEventListener("click", () => {
    if (state.page > 1) {
      state.page -= 1;
      refreshTitlesOnly();
    }
  });

  document.getElementById("nextPageBtn").addEventListener("click", () => {
    if (state.page < state.totalPages) {
      state.page += 1;
      refreshTitlesOnly();
    }
  });

  document.querySelectorAll("th[data-sort]").forEach((th) => {
    th.addEventListener("click", () => {
      const key = th.dataset.sort;
      if (state.sortKey === key) {
        state.sortDir = state.sortDir === "asc" ? "desc" : "asc";
      } else {
        state.sortKey = key;
        state.sortDir = "asc";
      }
      state.page = 1;
      refreshTitlesOnly();
    });
  });

  els.modalCloseBtn.addEventListener("click", () => els.modalOverlay.classList.add("hidden"));
  els.modalOverlay.addEventListener("click", (evt) => {
    if (evt.target === els.modalOverlay) els.modalOverlay.classList.add("hidden");
  });
}

async function initDashboard() {
  configureChartDefaults();
  wireEvents();
  // Always render the 12 Matplotlib/Seaborn chart gallery immediately so images display in every mode
  renderGallery(Object.keys(CHART_TITLES));

  if (typeof Chart === "undefined") {
    showBanner("Chart.js failed to load from CDN. KPI cards, Python Charts gallery, and Catalog Explorer remain operational.", true);
  }

  const mode = await ApiClient.detectBackend();
  if (mode === "flask") {
    try {
      const [filterMeta, chartsMeta] = await Promise.all([
        ApiClient.getFilters(),
        ApiClient.getCharts(),
      ]);
      populateFilterDropdowns(filterMeta);
      if (chartsMeta.charts && chartsMeta.charts.length) {
        renderGallery(chartsMeta.charts);
      }
      await refreshDashboard();
      return;
    } catch (err) {
      ApiClient.mode = "snapshot";
      console.warn("Falling back to processed snapshot due to API error:", err);
    }
  }

  // Fallback for static HTTP servers (e.g., GitHub Pages or VS Code Live Server)
  try {
    const payload = await ApiClient.fetchSnapshotPayload();
    SnapshotEngine.init(payload);
    populateFilterDropdowns(SnapshotEngine.getFilterOptions());
    if (payload.charts && payload.charts.length) {
      renderGallery(payload.charts);
    }
    await refreshDashboard();
    const isLocalHost =
      window.location.protocol === "file:" ||
      window.location.hostname === "127.0.0.1" ||
      window.location.hostname === "localhost";
    if (isLocalHost) {
      showBanner(
        "Connected via processed snapshot (<code>assets/dashboard_data.json</code>). To use the live Flask API, run <code>python main.py --serve</code> and open <code>http://127.0.0.1:5000</code>.",
        true
      );
    }
  } catch (err) {
    showBanner(
      `<strong>Unable to load dashboard data:</strong> ${escapeHtml(err.message)}<br/>` +
      `Start Flask via <code>python main.py --serve</code> and open <code>http://127.0.0.1:5000</code>.`
    );
  }
}

initDashboard();
