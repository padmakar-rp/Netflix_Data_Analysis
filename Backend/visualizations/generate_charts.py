"""Publication-grade Matplotlib & Seaborn chart suite for Milestone 5 visualizations."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from Backend.visualizations.save_charts import (
    BACKEND_CHARTS_DIR,
    clear_chart_directories,
    save_and_sync_figure,
)

NETFLIX_RED = "#E50914"
TEAL_ACCENT = "#00B4D8"
GOLD_ACCENT = "#F5C518"
GREEN_ACCENT = "#46D369"
PURPLE_ACCENT = "#9D4EDD"
ORANGE_ACCENT = "#F77F00"
SLATE_ACCENT = "#6C757D"
BG_DARK = "#141414"
PANEL_DARK = "#1E1E1E"
GRID_COLOR = "#2E2E2E"
TEXT_PRIMARY = "#F5F5F1"
TEXT_MUTED = "#B3B3B3"


def _configure_theme() -> None:
    """Apply consistent dark Netflix analytics styling across all figures."""
    plt.rcParams.update(
        {
            "figure.facecolor": BG_DARK,
            "axes.facecolor": PANEL_DARK,
            "axes.edgecolor": GRID_COLOR,
            "axes.labelcolor": TEXT_PRIMARY,
            "axes.titlecolor": TEXT_PRIMARY,
            "xtick.color": TEXT_MUTED,
            "ytick.color": TEXT_MUTED,
            "text.color": TEXT_PRIMARY,
            "grid.color": GRID_COLOR,
            "grid.linestyle": "--",
            "grid.alpha": 0.6,
            "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Arial"],
            "axes.titleweight": "bold",
            "axes.titlesize": 13.5,
            "axes.labelsize": 10.5,
        }
    )


def _style_axes(ax: plt.Axes, grid_axis: str = "y") -> None:
    """Apply clean spines and subtle gridlines to an Axes."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(GRID_COLOR)
    ax.spines["bottom"].set_color(GRID_COLOR)
    if grid_axis in ("x", "y", "both"):
        ax.grid(True, axis=grid_axis)
    else:
        ax.grid(False)


def _plot_01_movies_vs_tv_bar(content_res: dict[str, Any], output_dir: Path) -> str:
    """01. Bar Chart - Movies vs TV Shows."""
    type_dist = content_res["type_distribution"]
    labels = [item["type"] for item in type_dist]
    counts = [item["count"] for item in type_dist]
    shares = [item["share_pct"] for item in type_dist]

    fig, ax = plt.subplots(figsize=(8.2, 5.2))
    fig.patch.set_facecolor(BG_DARK)

    bars = ax.bar(labels, counts, color=[NETFLIX_RED, TEAL_ACCENT], width=0.5)
    ax.set_xlabel("Content Type")
    ax.set_ylabel("Number of Titles")
    ax.set_title("Movies vs. TV Shows in Netflix Catalog (n = 8,800)", pad=14)
    ax.set_ylim(0, max(counts) * 1.18)
    _style_axes(ax, grid_axis="y")
    ax.legend(bars, [f"{l} ({s}%)" for l, s in zip(labels, shares)], frameon=False, loc="upper right")

    for bar, cnt, pct in zip(bars, counts, shares):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            cnt + 140,
            f"{cnt:,}\n({pct}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
            color=TEXT_PRIMARY,
        )

    fig.tight_layout()
    filename = "01_movies_vs_tv_shows_bar.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_02_content_type_pie(content_res: dict[str, Any], output_dir: Path) -> str:
    """02. Pie Chart - Content Type Distribution."""
    type_dist = content_res["type_distribution"]
    labels = [item["type"] for item in type_dist]
    counts = [item["count"] for item in type_dist]
    shares = [item["share_pct"] for item in type_dist]

    fig, ax = plt.subplots(figsize=(7.8, 5.6))
    fig.patch.set_facecolor(BG_DARK)

    wedges, _, autotexts = ax.pie(
        counts,
        labels=None,
        autopct="%1.2f%%",
        pctdistance=0.68,
        startangle=90,
        colors=[NETFLIX_RED, TEAL_ACCENT],
        wedgeprops={"edgecolor": BG_DARK, "linewidth": 3},
        textprops={"color": TEXT_PRIMARY, "fontsize": 11, "fontweight": "bold"},
    )
    ax.set_title("Content Type Share Distribution (Movies vs. TV Shows)", pad=14)
    ax.legend(
        wedges,
        [f"{lbl}: {cnt:,} ({pct}%)" for lbl, cnt, pct in zip(labels, counts, shares)],
        loc="lower center",
        bbox_to_anchor=(0.5, -0.08),
        frameon=False,
        ncol=2,
        fontsize=10,
    )

    fig.tight_layout()
    filename = "02_content_type_pie.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_03_top_10_countries_hbar(country_res: dict[str, Any], output_dir: Path) -> str:
    """03. Horizontal Bar Chart - Top 10 Countries."""
    top = country_res["top_countries"][:10]
    countries = [c["country"] for c in top]
    movies = [c["movies"] for c in top]
    tv = [c["tv_shows"] for c in top]
    totals = [c["total"] for c in top]

    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    fig.patch.set_facecolor(BG_DARK)
    y = np.arange(len(countries))

    ax.barh(y, movies, color=NETFLIX_RED, label="Movies", height=0.62)
    ax.barh(y, tv, left=movies, color=TEAL_ACCENT, label="TV Shows", height=0.62)
    ax.set_yticks(y)
    ax.set_yticklabels(countries)
    ax.invert_yaxis()
    ax.set_xlabel("Number of Credited Titles")
    ax.set_ylabel("Country")
    ax.set_title("Top 10 Content-Producing Countries on Netflix", pad=14)
    ax.set_xlim(0, max(totals) * 1.16)
    _style_axes(ax, grid_axis="x")
    ax.legend(frameon=False, loc="lower right")

    for idx, total in enumerate(totals):
        ax.text(total + 45, idx, f"{total:,}", va="center", fontsize=9.5, color=TEXT_PRIMARY)

    fig.tight_layout()
    filename = "03_top_10_countries_hbar.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_04_top_10_genres_bar(genre_res: dict[str, Any], output_dir: Path) -> str:
    """04. Bar Chart - Top 10 Genres."""
    top = genre_res["top_genres"][:10]
    genres = [g["genre"] for g in top]
    movies = [g["movies"] for g in top]
    tv = [g["tv_shows"] for g in top]
    totals = [g["total"] for g in top]

    fig, ax = plt.subplots(figsize=(11.5, 5.8))
    fig.patch.set_facecolor(BG_DARK)
    x = np.arange(len(genres))

    ax.bar(x, movies, color=NETFLIX_RED, label="Movies", width=0.6)
    ax.bar(x, tv, bottom=movies, color=TEAL_ACCENT, label="TV Shows", width=0.6)
    ax.set_xticks(x)
    ax.set_xticklabels(genres, rotation=28, ha="right")
    ax.set_xlabel("Genre Category (listed_in)")
    ax.set_ylabel("Number of Titles")
    ax.set_title("Top 10 Netflix Content Categories by Format", pad=14)
    ax.set_ylim(0, max(totals) * 1.15)
    _style_axes(ax, grid_axis="y")
    ax.legend(frameon=False, loc="upper right")

    for idx, total in enumerate(totals):
        ax.text(idx, total + 45, f"{total:,}", ha="center", va="bottom", fontsize=9, color=TEXT_PRIMARY)

    fig.tight_layout()
    filename = "04_top_10_genres_bar.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_05_release_trends_line(df: pd.DataFrame, output_dir: Path) -> str:
    """05. Line Chart - Content Release Trends (by original release_year)."""
    recent = df[df["release_year"] >= 2000].copy()
    ct = (
        pd.crosstab(recent["release_year"], recent["type"])
        .reindex(columns=["Movie", "TV Show"], fill_value=0)
        .sort_index()
    )
    ct["Total"] = ct["Movie"] + ct["TV Show"]
    years = ct.index.to_numpy()

    fig, ax = plt.subplots(figsize=(11.2, 5.4))
    fig.patch.set_facecolor(BG_DARK)

    ax.plot(years, ct["Total"], color=GOLD_ACCENT, marker="o", linewidth=2.5, label="Total Releases")
    ax.plot(years, ct["Movie"], color=NETFLIX_RED, marker="s", linewidth=2.0, label="Movies")
    ax.plot(years, ct["TV Show"], color=TEAL_ACCENT, marker="^", linewidth=2.0, label="TV Shows")

    peak_year = int(ct["Total"].idxmax())
    peak_val = int(ct["Total"].max())
    ax.annotate(
        f"Peak Release Year: {peak_year}\n({peak_val:,} titles)",
        xy=(peak_year, peak_val),
        xytext=(peak_year - 5.5, peak_val + 85),
        arrowprops={"arrowstyle": "->", "color": GOLD_ACCENT, "lw": 1.4},
        fontsize=9.5,
        fontweight="bold",
        color=GOLD_ACCENT,
    )

    ax.set_xticks(years[::2])
    ax.set_xlabel("Original Release Year (2000–2021)")
    ax.set_ylabel("Number of Catalog Titles")
    ax.set_title("Content Release Trends by Original Release Year (2000–2021)", pad=14)
    ax.set_ylim(0, peak_val * 1.2)
    _style_axes(ax, grid_axis="both")
    ax.legend(frameon=False, loc="upper left")

    fig.tight_layout()
    filename = "05_content_release_trends_line.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_06_addition_trends_line(yearly_res: dict[str, Any], output_dir: Path) -> str:
    """06. Line Chart - Netflix Content Addition Trends (by year_added)."""
    data = [row for row in yearly_res["yearly_additions"] if row["year"] >= 2012]
    years = [d["year"] for d in data]
    movies = [d["movies"] for d in data]
    tv = [d["tv_shows"] for d in data]
    totals = [d["total"] for d in data]

    fig, ax = plt.subplots(figsize=(11.2, 5.4))
    fig.patch.set_facecolor(BG_DARK)

    ax.plot(years, totals, color=GOLD_ACCENT, marker="o", linewidth=2.6, label="Total Additions")
    ax.plot(years, movies, color=NETFLIX_RED, marker="s", linewidth=2.1, label="Movies Added")
    ax.plot(years, tv, color=TEAL_ACCENT, marker="^", linewidth=2.1, label="TV Shows Added")
    ax.fill_between(years, totals, alpha=0.1, color=GOLD_ACCENT)

    peak = yearly_res["peak_addition_year"]
    ax.annotate(
        f"Peak Addition Year: {peak['year']}\n({peak['total']:,} titles)",
        xy=(peak["year"], peak["total"]),
        xytext=(peak["year"] - 2.6, peak["total"] + 160),
        arrowprops={"arrowstyle": "->", "color": GOLD_ACCENT, "lw": 1.4},
        fontsize=9.5,
        fontweight="bold",
        color=GOLD_ACCENT,
    )
    ax.text(
        0.99,
        0.03,
        "Note: 2021 reflects additions through Sep 25, 2021",
        transform=ax.transAxes,
        ha="right",
        fontsize=8.5,
        color=TEXT_MUTED,
        style="italic",
    )

    ax.set_xticks(years)
    ax.set_xlabel("Year Added to Netflix")
    ax.set_ylabel("Titles Added")
    ax.set_title("Netflix Content Addition Trends Over Time (2012–2021)", pad=14)
    ax.set_ylim(0, max(totals) * 1.2)
    _style_axes(ax, grid_axis="both")
    ax.legend(frameon=False, loc="upper left")

    fig.tight_layout()
    filename = "06_netflix_addition_trends_line.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_07_content_rating_pie(content_res: dict[str, Any], output_dir: Path) -> str:
    """07. Pie Chart - Content Rating Distribution (Top 7 + Other for readability)."""
    ratings_data = content_res["rating_distribution"]
    top_7 = ratings_data[:7]
    other_total = sum(r["total"] for r in ratings_data[7:])
    total_all = sum(r["total"] for r in ratings_data)

    labels = [r["rating"] for r in top_7] + ["Other Ratings (8 categories)"]
    counts = [r["total"] for r in top_7] + [other_total]
    shares = [round((c / total_all) * 100, 2) for c in counts]

    palette = [
        NETFLIX_RED,
        TEAL_ACCENT,
        GOLD_ACCENT,
        ORANGE_ACCENT,
        GREEN_ACCENT,
        PURPLE_ACCENT,
        "#4CC9F0",
        SLATE_ACCENT,
    ]

    fig, ax = plt.subplots(figsize=(9.6, 5.8))
    fig.patch.set_facecolor(BG_DARK)

    wedges, _, autotexts = ax.pie(
        counts,
        labels=None,
        autopct=lambda p: f"{p:.1f}%" if p >= 3.2 else "",
        pctdistance=0.72,
        startangle=140,
        colors=palette,
        wedgeprops={"edgecolor": BG_DARK, "linewidth": 2},
        textprops={"color": TEXT_PRIMARY, "fontsize": 9.5, "fontweight": "bold"},
    )
    ax.set_title("Netflix Content Maturity Rating Distribution", pad=14)
    ax.legend(
        wedges,
        [f"{lbl}: {cnt:,} ({pct}%)" for lbl, cnt, pct in zip(labels, counts, shares)],
        title="Maturity Rating",
        title_fontsize=10,
        loc="center left",
        bbox_to_anchor=(0.98, 0.5),
        frameon=False,
        fontsize=9.5,
    )

    fig.tight_layout()
    filename = "07_content_rating_pie.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_08_movie_duration_hist(
    df: pd.DataFrame, content_res: dict[str, Any], output_dir: Path
) -> str:
    """08. Histogram - Movie Duration Distribution."""
    movie_dur = df.loc[df["type"] == "Movie", "movie_duration_min"].dropna().astype(float)
    stats = content_res["movie_duration_stats"]

    fig, ax = plt.subplots(figsize=(10.5, 5.4))
    fig.patch.set_facecolor(BG_DARK)

    sns.histplot(
        movie_dur,
        bins=36,
        kde=True,
        color=NETFLIX_RED,
        edgecolor=BG_DARK,
        alpha=0.78,
        ax=ax,
    )
    ax.axvline(
        stats["mean_min"],
        color=TEAL_ACCENT,
        linestyle="--",
        linewidth=2.2,
        label=f"Mean: {stats['mean_min']:.2f} min",
    )
    ax.axvline(
        stats["median_min"],
        color=GOLD_ACCENT,
        linestyle=":",
        linewidth=2.4,
        label=f"Median: {stats['median_min']:.0f} min",
    )
    ax.set_xlabel("Movie Duration (Minutes)")
    ax.set_ylabel("Number of Movies")
    ax.set_title("Movie Duration Distribution on Netflix (n = 6,126)", pad=14)
    _style_axes(ax, grid_axis="y")
    ax.legend(frameon=False, loc="upper right")

    fig.tight_layout()
    filename = "08_movie_duration_histogram.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_09_tv_seasons_bar(content_res: dict[str, Any], output_dir: Path) -> str:
    """09. Bar Chart - TV Show Season Distribution."""
    seasons = content_res["tv_season_distribution"]
    grouped = {
        "1 Season": sum(s["count"] for s in seasons if s["seasons"] == 1),
        "2 Seasons": sum(s["count"] for s in seasons if s["seasons"] == 2),
        "3 Seasons": sum(s["count"] for s in seasons if s["seasons"] == 3),
        "4 Seasons": sum(s["count"] for s in seasons if s["seasons"] == 4),
        "5 Seasons": sum(s["count"] for s in seasons if s["seasons"] == 5),
        "6+ Seasons": sum(s["count"] for s in seasons if s["seasons"] >= 6),
    }
    labels = list(grouped.keys())
    counts = list(grouped.values())
    total_tv = sum(counts)

    fig, ax = plt.subplots(figsize=(10.2, 5.4))
    fig.patch.set_facecolor(BG_DARK)

    bars = ax.bar(labels, counts, color=TEAL_ACCENT, width=0.58)
    ax.set_xlabel("Number of Seasons")
    ax.set_ylabel("Number of TV Shows")
    ax.set_title("TV Show Season Depth Distribution on Netflix (n = 2,674)", pad=14)
    ax.set_ylim(0, max(counts) * 1.18)
    _style_axes(ax, grid_axis="y")

    for bar, cnt in zip(bars, counts):
        pct = (cnt / total_tv) * 100 if total_tv else 0
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            cnt + 35,
            f"{cnt:,}\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            fontsize=9.2,
            color=TEXT_PRIMARY,
        )

    fig.tight_layout()
    filename = "09_tv_show_seasons_bar.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_10_top_10_directors_bar(eda_res: dict[str, Any], output_dir: Path) -> str:
    """10. Bar Chart - Top 10 Directors."""
    top_dirs = eda_res["top_directors"][:10]
    names = [d["name"] for d in top_dirs]
    counts = [d["title_count"] for d in top_dirs]

    fig, ax = plt.subplots(figsize=(10.8, 5.6))
    fig.patch.set_facecolor(BG_DARK)
    y = np.arange(len(names))

    bars = ax.barh(y, counts, color=NETFLIX_RED, height=0.62)
    ax.set_yticks(y)
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.set_xlabel("Number of Directed Titles")
    ax.set_ylabel("Director")
    ax.set_title("Top 10 Most Prolific Directors on Netflix (Excl. Unknown)", pad=14)
    ax.set_xlim(0, max(counts) * 1.16)
    _style_axes(ax, grid_axis="x")

    for bar, cnt in zip(bars, counts):
        ax.text(cnt + 0.35, bar.get_y() + bar.get_height() / 2, f"{cnt}", va="center", fontsize=9.5, color=TEXT_PRIMARY)

    fig.tight_layout()
    filename = "10_top_10_directors_bar.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_11_release_year_vs_duration_scatter(df: pd.DataFrame, output_dir: Path) -> str:
    """11. Scatter Plot - Release Year vs Movie Duration."""
    movies = df[(df["type"] == "Movie") & df["movie_duration_min"].notna()].copy()
    x = movies["release_year"].astype(float).to_numpy()
    y = movies["movie_duration_min"].astype(float).to_numpy()

    fig, ax = plt.subplots(figsize=(10.8, 5.4))
    fig.patch.set_facecolor(BG_DARK)

    ax.scatter(
        x,
        y,
        alpha=0.28,
        s=18,
        color=NETFLIX_RED,
        edgecolors="none",
        label="Individual Movies (n = 6,126)",
    )

    # Trend line on modern era (>=1960) to avoid sparse 1940s short-film distortion
    modern = movies[movies["release_year"] >= 1960]
    xm = modern["release_year"].astype(float).to_numpy()
    ym = modern["movie_duration_min"].astype(float).to_numpy()
    slope, intercept = np.polyfit(xm, ym, 1)
    x_line = np.linspace(xm.min(), xm.max(), 100)
    ax.plot(
        x_line,
        slope * x_line + intercept,
        color=GOLD_ACCENT,
        linewidth=2.3,
        label=f"Linear Trend (1960–2021): {slope:.2f} min/yr",
    )

    ax.set_xlabel("Release Year")
    ax.set_ylabel("Movie Duration (Minutes)")
    ax.set_title("Release Year vs. Movie Duration Across Netflix Films", pad=14)
    _style_axes(ax, grid_axis="both")
    ax.legend(frameon=False, loc="upper left")

    fig.tight_layout()
    filename = "11_release_year_vs_duration_scatter.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def _plot_12_numeric_correlation_heatmap(df: pd.DataFrame, output_dir: Path) -> str:
    """12. Heatmap - Correlation Between Suitable Movie Numerical Features."""
    movies = df[df["type"] == "Movie"].copy()
    feature_labels = {
        "release_year": "Release Year",
        "year_added": "Year Added",
        "movie_duration_min": "Movie Duration (min)",
        "country_count": "Country Count",
        "genre_count": "Genre Count",
        "cast_count": "Cast Size",
    }
    corr_df = movies[list(feature_labels.keys())].rename(columns=feature_labels).corr()

    fig, ax = plt.subplots(figsize=(9.2, 6.8))
    fig.patch.set_facecolor(BG_DARK)

    sns.heatmap(
        corr_df,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        center=0.0,
        vmin=-1.0,
        vmax=1.0,
        linewidths=0.8,
        linecolor=BG_DARK,
        cbar_kws={"label": "Pearson Correlation (r)"},
        ax=ax,
    )
    ax.set_title("Correlation Heatmap: Movie Numerical Features (n = 6,126)", pad=14)
    plt.xticks(rotation=25, ha="right")
    plt.yticks(rotation=0)

    fig.tight_layout()
    filename = "12_numeric_correlation_heatmap.png"
    save_and_sync_figure(fig, filename, output_dir)
    return filename


def generate_all_charts(
    df: pd.DataFrame,
    analysis_results: dict[str, Any],
    output_dir: Path = BACKEND_CHARTS_DIR,
) -> list[str]:
    """Generate all 12 Milestone 5 charts and synchronize them to Frontend & Report folders.

    Args:
        df: Cleaned and enriched Netflix DataFrame.
        analysis_results: Combined dictionary from the 5 analysis modules.
        output_dir: Primary destination directory for PNG files.

    Returns:
        List of generated chart filenames.
    """
    _configure_theme()
    clear_chart_directories()
    generated = [
        _plot_01_movies_vs_tv_bar(analysis_results["content"], output_dir),
        _plot_02_content_type_pie(analysis_results["content"], output_dir),
        _plot_03_top_10_countries_hbar(analysis_results["country"], output_dir),
        _plot_04_top_10_genres_bar(analysis_results["genre"], output_dir),
        _plot_05_release_trends_line(df, output_dir),
        _plot_06_addition_trends_line(analysis_results["yearly"], output_dir),
        _plot_07_content_rating_pie(analysis_results["content"], output_dir),
        _plot_08_movie_duration_hist(df, analysis_results["content"], output_dir),
        _plot_09_tv_seasons_bar(analysis_results["content"], output_dir),
        _plot_10_top_10_directors_bar(analysis_results["eda"], output_dir),
        _plot_11_release_year_vs_duration_scatter(df, output_dir),
        _plot_12_numeric_correlation_heatmap(df, output_dir),
    ]
    return generated
