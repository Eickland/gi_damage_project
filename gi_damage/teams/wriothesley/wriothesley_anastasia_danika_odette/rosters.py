#!/usr/bin/env python3
"""
Ростеры отряда wriothesley_anastasia_danika_odette: созвездия, оружие и артефакты каждого
персонажа (gi_damage/visual/standard_rosters.py).

Запуск:  python -m gi_damage.teams.wriothesley.wriothesley_anastasia_danika_odette.rosters
         python -m gi_damage.teams.wriothesley.wriothesley_anastasia_danika_odette.rosters --details
         python -m gi_damage.teams.wriothesley.wriothesley_anastasia_danika_odette.rosters --out файл.html
HTML по умолчанию — rosters.html в папке отряда.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))

from gi_damage.teams.wriothesley.wriothesley_anastasia_danika_odette import builds
from gi_damage.visual.standard_rosters import run_standard


def main(argv: list[str]) -> int:
    return run_standard(builds, argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
