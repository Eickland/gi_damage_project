#!/usr/bin/env python3
"""Боевые карточки отрядов для сайта gi_web.

    python -m scripts.stellar.render_stellar_cards
    python -m scripts.stellar.render_stellar_cards --list
    python -m scripts.stellar.render_stellar_cards --only mitya
    python -m scripts.stellar.render_stellar_cards --team mitya_diona_sucrose_valera
    python -m scripts.stellar.render_stellar_cards --out C:\\...\\star_teams_combat_cards.json

По умолчанию — все звёздные отряды из gi_damage.teams.catalog. JSON кладётся
в results/star_teams/ — сервер gi_web читает его как страницу kind="squad".
"""

from __future__ import annotations

import argparse
import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.visual.combat_card import build_cards, save_cards
from gi_damage.visual.icons import IconStore
from gi_damage.teams.catalog import builds_module, card_slugs
from scripts.paths import STAR_TEAMS_DIR

#: Все звёздные отряды — плоский список для --team/по умолчанию.
DEFAULT_TEAMS = card_slugs()

DEFAULT_OUT = STAR_TEAMS_DIR / "star_teams_combat_cards.json"


def load_team(folder: str):
    module = importlib.import_module(builds_module(folder))
    if hasattr(module, "all_teams"):
        teams = module.all_teams()
        if not teams:
            raise RuntimeError(f"{folder}: all_teams() вернул пусто")
        return next(iter(teams.values()))
    if hasattr(module, "make_team") and hasattr(module, "team_name"):
        return module.make_team(module.team_name())
    raise RuntimeError(f"{folder}: нет all_teams() или make_team()/team_name()")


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
    parser.add_argument("--out", default=DEFAULT_OUT, help="куда сохранить JSON")
    parser.add_argument("--title", default="Боевые карточки отрядов")
    args = parser.parse_args()

    folders = tuple(
        folder for folder in (args.teams or DEFAULT_TEAMS)
        if not args.only or args.only in folder
    )
    if args.list:
        for folder in folders:
            print(folder)
        return 0
    if not folders:
        print("Нет отрядов под этот фильтр.")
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

    cards = build_cards(items, title=args.title, store=IconStore(), results=results)
    path = save_cards(cards, args.out)
    size = path.stat().st_size
    print(f"JSON: {path.resolve()} ({size / 1024:.0f} КБ, отрядов: {len(cards['teams'])})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
