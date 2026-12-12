"""Chart persistence and multi-directory synchronization utilities."""

from __future__ import annotations

import shutil
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

PROJECT_ROOT = Path(__file__).resolve().parents[2]
BACKEND_CHARTS_DIR = PROJECT_ROOT / "Backend" / "outputs" / "charts"
FRONTEND_CHARTS_DIR = PROJECT_ROOT / "Frontend" / "assets" / "charts"
REPORT_CHARTS_DIR = PROJECT_ROOT / "Report" / "charts"

ALL_CHART_DIRS = (BACKEND_CHARTS_DIR, FRONTEND_CHARTS_DIR, REPORT_CHARTS_DIR)


def clear_chart_directories(directories: tuple[Path, ...] = ALL_CHART_DIRS) -> None:
    """Remove stale PNG files across chart output directories before a fresh batch run."""
    for directory in directories:
        if directory.exists():
            for existing_png in directory.glob("*.png"):
                existing_png.unlink()


def save_and_sync_figure(
    fig: Figure,
    filename: str,
    primary_dir: Path = BACKEND_CHARTS_DIR,
    dpi: int = 200,
) -> Path:
    """Save a Matplotlib figure to disk, close it, and copy it to Frontend & Report dirs.

    Args:
        fig: Matplotlib Figure instance.
        filename: Output filename (e.g., '01_movies_vs_tv_shows_bar.png').
        primary_dir: Primary output directory (defaults to Backend/outputs/charts).
        dpi: Image resolution in dots per inch.

    Returns:
        Path to the saved primary image file.
    """
    primary_dir.mkdir(parents=True, exist_ok=True)
    primary_path = primary_dir / filename
    fig.savefig(
        primary_path,
        dpi=dpi,
        bbox_inches="tight",
        facecolor=fig.get_facecolor(),
        edgecolor="none",
    )
    plt.close(fig)

    for target_dir in (FRONTEND_CHARTS_DIR, REPORT_CHARTS_DIR):
        if target_dir.resolve() != primary_dir.resolve():
            target_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(primary_path, target_dir / filename)

    return primary_path


def sync_chart_directories(source_dir: Path = BACKEND_CHARTS_DIR) -> list[str]:
    """Copy all PNG charts from `source_dir` to Frontend and Report chart directories.

    Args:
        source_dir: Directory containing generated PNG charts.

    Returns:
        Sorted list of synchronized chart filenames.
    """
    if not source_dir.exists():
        return []

    chart_files = sorted(source_dir.glob("*.png"))
    for target_dir in (FRONTEND_CHARTS_DIR, REPORT_CHARTS_DIR):
        target_dir.mkdir(parents=True, exist_ok=True)
        for chart_path in chart_files:
            shutil.copy2(chart_path, target_dir / chart_path.name)

    return [p.name for p in chart_files]
