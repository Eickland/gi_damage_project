"""Пути к каталогам результатов, общие для скриптов рендера."""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = PROJECT_ROOT / "results"
STAR_TEAMS_DIR = RESULTS_DIR / "star_teams"
LIYUE_DIR = RESULTS_DIR / "liyue"
