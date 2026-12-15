#!/usr/bin/env python3
"""Боевые карточки отрядов для сайта gi_web.

    python -m scripts.render_combat_cards
    python -m scripts.render_combat_cards --list
    python -m scripts.render_combat_cards --only mitya
    python -m scripts.render_combat_cards --team mitya_diona_sucrose_valera
    python -m scripts.render_combat_cards --out C:\\...\\star_teams_combat_cards.json

По умолчанию — все звёздные отряды (391 папка: 390 из GROUPS в
scripts/render_new_teams_pdf.py + mitya_diona_sucrose_valera). JSON кладётся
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
from scripts.paths import STAR_TEAMS_DIR

#: Все звёздные отряды по разделам — тот же список, что в GROUPS
#: у scripts/render_new_teams_pdf.py. Это только перечень папок:
#: расчёт запускается лишь при вызове скрипта. Список можно править —
#: закомментируйте/удалите строку, и отряд не попадёт в расчёт.
STELLAR_GROUPS = {
    "Сандроне": (
        "sandrone_odette_yae_danika",
        "sandrone_odette_alyosha_danika",
        "sandrone_odette_mitya_danika",
        "sandrone_anastasia_danika_odette",
        "sandrone_yae_danika_anastasia",
        "sandrone_anastasia_danika_mitya",
        "sandrone_anastasia_danika_alyosha",
        "sandrone_odette_yae_anastasia",
        "sandrone_odette_sucrose_alyosha",
        "sandrone_odette_mitya_alyosha",
        "sandrone_odette_qiqi_alyosha",
        "sandrone_yae_alyosha_odette",
        "sandrone_yae_mitya_odette",
        "sandrone_yae_odette_xilonen",
        "sandrone_odette_anastasia_alyosha",
        "sandrone_odette_anastasia_mitya",
        "sandrone_dd_odette_qiqi_mitya",
        "sandrone_dd_odette_qiqi_danika",
        "sandrone_dd_odette_diona_alyosha",
        "sandrone_dd_odette_diona_mitya",
        "sandrone_dd_odette_diona_danika",
        "sandrone_dd_odette_alyosha_vodya",
        "sandrone_dd_odette_mitya_vodya",
        "sandrone_dd_odette_mitya_sucrose",
        "sandrone_dd_odette_danika_vodya",
        "sandrone_dd_odette_danika_sucrose",
        "sandrone_dd_qiqi_diona_alyosha",
        "sandrone_dd_qiqi_diona_mitya",
        "sandrone_dd_qiqi_diona_danika",
        "sandrone_dd_qiqi_anastasia_alyosha",
        "sandrone_dd_qiqi_anastasia_mitya",
        "sandrone_dd_qiqi_anastasia_danika",
        "sandrone_dd_qiqi_alyosha_mitya",
        "sandrone_dd_qiqi_alyosha_danika",
        "sandrone_dd_qiqi_alyosha_vodya",
        "sandrone_dd_qiqi_alyosha_sucrose",
        "sandrone_dd_qiqi_mitya_danika",
        "sandrone_dd_qiqi_mitya_vodya",
        "sandrone_dd_qiqi_mitya_sucrose",
        "sandrone_dd_qiqi_danika_vodya",
        "sandrone_dd_qiqi_danika_sucrose",
        "sandrone_dd_diona_anastasia_alyosha",
        "sandrone_dd_diona_anastasia_mitya",
        "sandrone_dd_diona_anastasia_danika",
        "sandrone_dd_diona_alyosha_mitya",
        "sandrone_dd_diona_alyosha_danika",
        "sandrone_dd_diona_alyosha_vodya",
        "sandrone_dd_diona_alyosha_sucrose",
        "sandrone_dd_diona_mitya_danika",
        "sandrone_dd_diona_mitya_vodya",
        "sandrone_dd_diona_mitya_sucrose",
        "sandrone_dd_diona_danika_vodya",
        "sandrone_dd_diona_danika_sucrose",
        "sandrone_dd_anastasia_alyosha_mitya",
        "sandrone_dd_anastasia_alyosha_vodya",
        "sandrone_dd_anastasia_alyosha_sucrose",
        "sandrone_dd_anastasia_mitya_vodya",
        "sandrone_dd_anastasia_mitya_sucrose",
        "sandrone_dd_anastasia_danika_vodya",
        "sandrone_dd_anastasia_danika_sucrose",
        "sandrone_dd_odette_qiqi_yae",
        "sandrone_dd_odette_diona_yae",
        "sandrone_dd_odette_yae_vodya",
        "sandrone_dd_odette_yae_sucrose",
        "sandrone_dd_qiqi_diona_yae",
        "sandrone_dd_qiqi_anastasia_yae",
        "sandrone_dd_qiqi_alyosha_yae",
        "sandrone_dd_qiqi_mitya_yae",
        "sandrone_dd_qiqi_danika_yae",
        "sandrone_dd_qiqi_yae_vodya",
        "sandrone_dd_qiqi_yae_sucrose",
        "sandrone_dd_diona_anastasia_yae",
        "sandrone_dd_diona_alyosha_yae",
        "sandrone_dd_diona_mitya_yae",
        "sandrone_dd_diona_danika_yae",
        "sandrone_dd_diona_yae_vodya",
        "sandrone_dd_diona_yae_sucrose",
        "sandrone_dd_anastasia_alyosha_yae",
        "sandrone_dd_anastasia_mitya_yae",
        "sandrone_dd_anastasia_yae_vodya",
        "sandrone_dd_anastasia_yae_sucrose",
        "sandrone_custom_tidal_odette_alyosha_diona",
        "sandrone_custom_tidal_odette_alyosha_anastasia",
    ),
    "Даника (ДД)": (
        "danika_dd_odette_anastasia_mitya",
        "danika_dd_odette_anastasia_yae",
        "danika_dd_odette_anastasia_alyosha",
        "danika_dd_odette_anastasia_valera",
        "danika_dd_odette_qiqi_mitya",
        "danika_dd_odette_qiqi_yae",
        "danika_dd_odette_qiqi_alyosha",
        "danika_dd_odette_qiqi_valera",
        "danika_dd_odette_diona_mitya",
        "danika_dd_odette_diona_yae",
        "danika_dd_odette_diona_alyosha",
        "danika_dd_odette_diona_valera",
        "danika_dd_odette_mitya_yae",
        "danika_dd_odette_mitya_alyosha",
        "danika_dd_odette_mitya_valera",
        "danika_dd_odette_yae_alyosha",
        "danika_dd_odette_yae_valera",
        "danika_dd_odette_alyosha_valera",
        "danika_dd_anastasia_qiqi_mitya",
        "danika_dd_anastasia_qiqi_yae",
        "danika_dd_anastasia_qiqi_alyosha",
        "danika_dd_anastasia_qiqi_valera",
        "danika_dd_anastasia_diona_mitya",
        "danika_dd_anastasia_diona_yae",
        "danika_dd_anastasia_diona_alyosha",
        "danika_dd_anastasia_diona_valera",
        "danika_dd_anastasia_mitya_yae",
        "danika_dd_anastasia_mitya_alyosha",
        "danika_dd_anastasia_mitya_valera",
        "danika_dd_anastasia_yae_alyosha",
        "danika_dd_anastasia_yae_valera",
        "danika_dd_anastasia_alyosha_valera",
        "danika_dd_qiqi_diona_mitya",
        "danika_dd_qiqi_diona_yae",
        "danika_dd_qiqi_diona_alyosha",
        "danika_dd_qiqi_diona_valera",
        "danika_dd_qiqi_mitya_yae",
        "danika_dd_qiqi_mitya_alyosha",
        "danika_dd_qiqi_mitya_valera",
        "danika_dd_qiqi_yae_alyosha",
        "danika_dd_qiqi_yae_valera",
        "danika_dd_qiqi_alyosha_valera",
        "danika_dd_diona_mitya_yae",
        "danika_dd_diona_mitya_alyosha",
        "danika_dd_diona_mitya_valera",
        "danika_dd_diona_yae_alyosha",
        "danika_dd_diona_yae_valera",
        "danika_dd_diona_alyosha_valera",
        "danika_dd_mitya_yae_alyosha",
        "danika_dd_mitya_yae_valera",
        "danika_dd_mitya_alyosha_valera",
        "danika_dd_yae_alyosha_valera",
    ),
    "Сайно": (
        "cyno_danika_yae_odette",
        "cyno_anastasia_danika_odette",
        "cyno_yae_danika_anastasia",
        "cyno_odette_alyosha_diona",
        "cyno_odette_yae_alyosha",
        "cyno_odette_yae_diona",
        "cyno_yae_odette_valera",
        "cyno_yae_mitya_odette",
        "cyno_dd_odette_anastasia_mitya",
        "cyno_dd_odette_anastasia_yae",
        "cyno_dd_odette_anastasia_alyosha",
        "cyno_dd_odette_anastasia_valera",
        "cyno_dd_odette_qiqi_mitya",
        "cyno_dd_odette_qiqi_danika",
        "cyno_dd_odette_qiqi_yae",
        "cyno_dd_odette_qiqi_alyosha",
        "cyno_dd_odette_qiqi_valera",
        "cyno_dd_odette_diona_mitya",
        "cyno_dd_odette_diona_danika",
        "cyno_dd_odette_diona_valera",
        "cyno_dd_odette_mitya_danika",
        "cyno_dd_odette_mitya_alyosha",
        "cyno_dd_odette_mitya_valera",
        "cyno_dd_odette_danika_alyosha",
        "cyno_dd_odette_danika_valera",
        "cyno_dd_odette_alyosha_valera",
        "cyno_dd_anastasia_qiqi_mitya",
        "cyno_dd_anastasia_qiqi_danika",
        "cyno_dd_anastasia_qiqi_yae",
        "cyno_dd_anastasia_qiqi_alyosha",
        "cyno_dd_anastasia_qiqi_valera",
        "cyno_dd_anastasia_diona_mitya",
        "cyno_dd_anastasia_diona_danika",
        "cyno_dd_anastasia_diona_yae",
        "cyno_dd_anastasia_diona_alyosha",
        "cyno_dd_anastasia_diona_valera",
        "cyno_dd_anastasia_mitya_danika",
        "cyno_dd_anastasia_mitya_yae",
        "cyno_dd_anastasia_mitya_alyosha",
        "cyno_dd_anastasia_mitya_valera",
        "cyno_dd_anastasia_danika_alyosha",
        "cyno_dd_anastasia_danika_valera",
        "cyno_dd_anastasia_yae_alyosha",
        "cyno_dd_anastasia_yae_valera",
        "cyno_dd_anastasia_alyosha_valera",
        "cyno_dd_qiqi_diona_mitya",
        "cyno_dd_qiqi_diona_danika",
        "cyno_dd_qiqi_diona_yae",
        "cyno_dd_qiqi_diona_alyosha",
        "cyno_dd_qiqi_diona_valera",
        "cyno_dd_qiqi_mitya_danika",
        "cyno_dd_qiqi_mitya_yae",
        "cyno_dd_qiqi_mitya_alyosha",
        "cyno_dd_qiqi_mitya_valera",
        "cyno_dd_qiqi_danika_yae",
        "cyno_dd_qiqi_danika_alyosha",
        "cyno_dd_qiqi_danika_valera",
        "cyno_dd_qiqi_yae_alyosha",
        "cyno_dd_qiqi_yae_valera",
        "cyno_dd_qiqi_alyosha_valera",
        "cyno_dd_diona_mitya_danika",
        "cyno_dd_diona_mitya_yae",
        "cyno_dd_diona_mitya_alyosha",
        "cyno_dd_diona_mitya_valera",
        "cyno_dd_diona_danika_yae",
        "cyno_dd_diona_danika_alyosha",
        "cyno_dd_diona_danika_valera",
        "cyno_dd_diona_yae_alyosha",
        "cyno_dd_diona_yae_valera",
        "cyno_dd_diona_alyosha_valera",
    ),
    "Митя (ДД)": (
        "mitya_danika_yae_odette",
        "mitya_anastasia_danika_odette",
        "mitya_anastasia_yae_odette",
        "mitya_odette_sucrose_valera",
        "mitya_diona_sucrose_valera",
        "mitya_odette_yae_valera",
        "mitya_odette_anastasia_valera",
        "mitya_odette_danika_valera",
        "mitya_anastasia_yae_valera",
        "mitya_dd_odette_danika_sucrose",
        "mitya_dd_odette_yae_sucrose",
        "mitya_dd_anastasia_danika_yae",
        "mitya_dd_anastasia_danika_valera",
        "mitya_dd_anastasia_danika_sucrose",
        "mitya_dd_anastasia_yae_sucrose",
        "mitya_dd_anastasia_valera_sucrose",
    ),
    "Крио ГГ (ДД)": (
        "cryo_mc_yae_danika_odette",
        "cryo_mc_anastasia_danika_odette",
        "cryo_mc_anastasia_mitya_odette",
        "cryo_mc_anastasia_mitya_danika",
        "cryo_mc_anastasia_yae_odette",
        "cryo_mc_odette_sucrose_alyosha",
        "cryo_mc_anastasia_odette_alyosha",
        "cryo_mc_qiqi_danika_odette",
        "cryo_mc_anastasia_danika_qiqi",
        "cryo_mc_dd_odette_qiqi_mitya",
        "cryo_mc_dd_odette_qiqi_yae",
        "cryo_mc_dd_odette_qiqi_alyosha",
        "cryo_mc_dd_odette_diona_mitya",
        "cryo_mc_dd_odette_diona_danika",
        "cryo_mc_dd_odette_diona_yae",
        "cryo_mc_dd_odette_diona_alyosha",
        "cryo_mc_dd_odette_mitya_danika",
        "cryo_mc_dd_odette_mitya_yae",
        "cryo_mc_dd_odette_mitya_alyosha",
        "cryo_mc_dd_odette_mitya_vodya",
        "cryo_mc_dd_odette_mitya_sucrose",
        "cryo_mc_dd_odette_danika_alyosha",
        "cryo_mc_dd_odette_danika_vodya",
        "cryo_mc_dd_odette_danika_sucrose",
        "cryo_mc_dd_odette_yae_alyosha",
        "cryo_mc_dd_odette_yae_vodya",
        "cryo_mc_dd_odette_yae_sucrose",
        "cryo_mc_dd_odette_alyosha_vodya",
        "cryo_mc_dd_anastasia_qiqi_mitya",
        "cryo_mc_dd_anastasia_qiqi_yae",
        "cryo_mc_dd_anastasia_qiqi_alyosha",
        "cryo_mc_dd_anastasia_diona_mitya",
        "cryo_mc_dd_anastasia_diona_danika",
        "cryo_mc_dd_anastasia_diona_yae",
        "cryo_mc_dd_anastasia_diona_alyosha",
        "cryo_mc_dd_anastasia_mitya_yae",
        "cryo_mc_dd_anastasia_mitya_alyosha",
        "cryo_mc_dd_anastasia_mitya_vodya",
        "cryo_mc_dd_anastasia_mitya_sucrose",
        "cryo_mc_dd_anastasia_danika_yae",
        "cryo_mc_dd_anastasia_danika_alyosha",
        "cryo_mc_dd_anastasia_danika_vodya",
        "cryo_mc_dd_anastasia_danika_sucrose",
        "cryo_mc_dd_anastasia_yae_alyosha",
        "cryo_mc_dd_anastasia_yae_vodya",
        "cryo_mc_dd_anastasia_yae_sucrose",
        "cryo_mc_dd_anastasia_alyosha_vodya",
        "cryo_mc_dd_anastasia_alyosha_sucrose",
        "cryo_mc_dd_qiqi_diona_mitya",
        "cryo_mc_dd_qiqi_diona_yae",
        "cryo_mc_dd_qiqi_mitya_danika",
        "cryo_mc_dd_qiqi_mitya_yae",
        "cryo_mc_dd_qiqi_mitya_alyosha",
        "cryo_mc_dd_qiqi_mitya_vodya",
        "cryo_mc_dd_qiqi_mitya_sucrose",
        "cryo_mc_dd_qiqi_danika_yae",
        "cryo_mc_dd_qiqi_danika_sucrose",
        "cryo_mc_dd_qiqi_yae_alyosha",
        "cryo_mc_dd_qiqi_yae_vodya",
        "cryo_mc_dd_qiqi_yae_sucrose",
        "cryo_mc_dd_qiqi_alyosha_sucrose",
        "cryo_mc_dd_diona_mitya_danika",
        "cryo_mc_dd_diona_mitya_yae",
        "cryo_mc_dd_diona_mitya_alyosha",
        "cryo_mc_dd_diona_mitya_vodya",
        "cryo_mc_dd_diona_mitya_sucrose",
        "cryo_mc_dd_diona_danika_yae",
        "cryo_mc_dd_diona_danika_sucrose",
        "cryo_mc_dd_diona_yae_alyosha",
        "cryo_mc_dd_diona_yae_vodya",
        "cryo_mc_dd_diona_yae_sucrose",
        "cryo_mc_dd_diona_alyosha_sucrose",
        "cryo_mc_dd_mitya_danika_yae",
        "cryo_mc_dd_mitya_danika_alyosha",
        "cryo_mc_dd_mitya_danika_vodya",
        "cryo_mc_dd_mitya_yae_alyosha",
        "cryo_mc_dd_mitya_yae_vodya",
        "cryo_mc_dd_mitya_alyosha_vodya",
        "cryo_mc_dd_danika_yae_alyosha",
        "cryo_mc_dd_danika_yae_vodya",
        "cryo_mc_dd_yae_alyosha_vodya",
    ),
    "Анастасия (ДД)": (
        "anastasia_dd_danika_mitya_odette",
        "anastasia_dd_danika_yae_odette",
        "anastasia_dd_danika_alyosha_odette",
        "anastasia_dd_sucrose_alyosha_diona",
        "anastasia_dd_qiqi_sucrose_alyosha",
        "anastasia_dd_qiqi_odette_alyosha",
        "anastasia_dd_diona_odette_alyosha",
        "anastasia_dd_odette_qiqi_mitya",
        "anastasia_dd_odette_qiqi_danika",
        "anastasia_dd_odette_diona_mitya",
        "anastasia_dd_odette_diona_danika",
        "anastasia_dd_odette_alyosha_mitya",
        "anastasia_dd_odette_alyosha_vodya",
        "anastasia_dd_odette_mitya_vodya",
        "anastasia_dd_odette_danika_vodya",
        "anastasia_dd_qiqi_diona_alyosha",
        "anastasia_dd_qiqi_diona_mitya",
        "anastasia_dd_qiqi_diona_danika",
        "anastasia_dd_qiqi_alyosha_mitya",
        "anastasia_dd_qiqi_alyosha_danika",
        "anastasia_dd_qiqi_alyosha_vodya",
        "anastasia_dd_qiqi_mitya_danika",
        "anastasia_dd_qiqi_mitya_vodya",
        "anastasia_dd_qiqi_danika_vodya",
        "anastasia_dd_diona_alyosha_mitya",
        "anastasia_dd_diona_alyosha_danika",
        "anastasia_dd_diona_alyosha_vodya",
        "anastasia_dd_diona_mitya_danika",
        "anastasia_dd_diona_mitya_vodya",
        "anastasia_dd_diona_danika_vodya",
        "anastasia_dd_odette_sucrose_alyosha",
        "anastasia_dd_odette_sucrose_mitya",
        "anastasia_dd_odette_sucrose_danika",
        "anastasia_dd_qiqi_sucrose_mitya",
        "anastasia_dd_qiqi_sucrose_danika",
        "anastasia_dd_diona_sucrose_mitya",
        "anastasia_dd_diona_sucrose_danika",
        "anastasia_dd_odette_qiqi_yae",
        "anastasia_dd_odette_diona_yae",
        "anastasia_dd_odette_alyosha_yae",
        "anastasia_dd_odette_sucrose_yae",
        "anastasia_dd_odette_yae_vodya",
        "anastasia_dd_qiqi_diona_yae",
        "anastasia_dd_qiqi_alyosha_yae",
        "anastasia_dd_qiqi_mitya_yae",
        "anastasia_dd_qiqi_danika_yae",
        "anastasia_dd_qiqi_sucrose_yae",
        "anastasia_dd_qiqi_yae_vodya",
        "anastasia_dd_diona_alyosha_yae",
        "anastasia_dd_diona_mitya_yae",
        "anastasia_dd_diona_danika_yae",
        "anastasia_dd_diona_sucrose_yae",
        "anastasia_dd_diona_yae_vodya",
    ),
    "Ризли": (
        "wriothesley_anastasia_danika_odette",
        "wriothesley_yae_danika_odette",
        "wriothesley_anastasia_odette_mitya",
        "wriothesley_odette_mitya_nicole",
        "wriothesley_odette_yae_nicole",
        "wriothesley_dd_odette_anastasia_yae",
        "wriothesley_dd_odette_mitya_danika",
        "wriothesley_dd_odette_mitya_sucrose",
        "wriothesley_dd_odette_mitya_yae",
        "wriothesley_dd_odette_danika_sucrose",
        "wriothesley_dd_odette_yae_sucrose",
        "wriothesley_dd_anastasia_mitya_danika",
        "wriothesley_dd_anastasia_mitya_sucrose",
        "wriothesley_dd_anastasia_mitya_yae",
        "wriothesley_dd_anastasia_danika_sucrose",
        "wriothesley_dd_anastasia_danika_yae",
        "wriothesley_dd_anastasia_yae_sucrose",
    ),
    "Весна": (
        "vesna_anastasia_vodya_odette",
        "vesna_anastasia_odette_faruzan",
        "vesna_anastasia_cmc_vodya",
        "vesna_faruzan_diona_cmc",
        "vesna_faruzan_odette_cmc",
        "vesna_faruzan_odette_vodya",
        "vesna_vodya_odette_cmc",
    ),
    "Мидзуки": (
        "mizuki_anastasia_vodya_odette",
        "mizuki_anastasia_vodya_cmc",
        "mizuki_anastasia_odette_faruzan_sacfrag",
        "mizuki_diona_cmc_faruzan",
        "mizuki_faruzan_cmc_odette",
        "mizuki_faruzan_cmc_odette_sacfrag",
        "mizuki_faruzan_diona_odette",
        "mizuki_faruzan_diona_odette_sacfrag",
        "mizuki_faruzan_qiqi_odette",
        "mizuki_qiqi_cmc_faruzan",
        "mizuki_sucrose_cmc_odette",
        "mizuki_vodya_odette_cmc",
    ),
}

#: Все звёздные отряды — плоский список для --team/по умолчанию.
DEFAULT_TEAMS = tuple(
    folder for folders in STELLAR_GROUPS.values() for folder in folders
)

DEFAULT_OUT = STAR_TEAMS_DIR / "star_teams_combat_cards.json"


def load_team(folder: str):
    module = importlib.import_module(f"gi_damage.teams.{folder}.builds")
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
                        help="папка в gi_damage/teams (можно несколько раз)")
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
