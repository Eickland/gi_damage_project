#!/usr/bin/env python3
"""Боевые (расширенные) карточки отрядов Ли Юэ для gi_web.

    python -m scripts.liyue.render_liyue_combat_cards
    python -m scripts.liyue.render_liyue_combat_cards --only hutao
    python -m scripts.liyue.render_liyue_combat_cards --team hutao_yelan_xilonen_xingqiu

По умолчанию собирает все отряды, где есть просветлённый персонаж Ли Юэ,
и сохраняет ``liyue_combat_cards.json`` в results/liyue/ — его читает
gi_web как страницу kind="squad".
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from gi_damage.visual.combat_card import build_cards, save_cards
from gi_damage.visual.icons import IconStore
from gi_damage.teams.catalog import builds_module
from scripts.liyue.teams import discover_liyue_folders
from scripts.paths import LIYUE_DIR

DEFAULT_OUT = LIYUE_DIR / "liyue_combat_cards.json"


def load_team(folder: str):
    module = importlib.import_module(builds_module(folder))
    teams = module.all_teams() if hasattr(module, "all_teams") else {}
    if not teams:
        raise RuntimeError(f"{folder}: all_teams() вернул пусто")
    return next(iter(teams.values()))


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--team", action="append", dest="teams",
                        help="слаг отряда в gi_damage/teams/<dd>/ "
                             "(можно несколько раз)")
    parser.add_argument("--only", default=None,
                        help="только отряды, в имени папки которых есть подстрока")
    parser.add_argument("--list", action="store_true",
                        help="только вывести список отрядов и выйти")
    parser.add_argument("--out", default=DEFAULT_OUT,
                        help="куда сохранить JSON")
    parser.add_argument("--title", default="Боевые карточки отрядов Ли Юэ")
    args = parser.parse_args()

    folders = tuple(
        folder for folder in (args.teams or discover_liyue_folders())
        if not args.only or args.only in folder
    )
    if args.list:
        for folder in folders:
            print(folder)
        return 0
    if not folders:
        print("Нет отрядов Ли Юэ под этот фильтр.")
        return 1

    print(f"Отрядов к расчёту: {len(folders)}")
    items = []
    results = {}
    for folder in folders:
        print(f"{folder}: считаю...", end="", flush=True)
        team = load_team(folder)
        result = team.compute()
        items.append((folder, team))
        results[folder] = result
        print(f" DPS {result.dps:,.0f}".replace(",", " "))

    cards = build_cards(items, title=args.title, store=IconStore(),
                        results=results)
    path = save_cards(cards, args.out)
    size = path.stat().st_size
    print(f"JSON: {path.resolve()} ({size / 1024:.0f} КБ, "
          f"отрядов: {len(cards['teams'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
