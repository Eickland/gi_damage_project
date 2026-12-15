#!/usr/bin/env python3
"""Ростеры отрядов Ли Юэ в одном HTML.

    python -m scripts.liyue.render_liyue_rosters
    python -m scripts.liyue.render_liyue_rosters --out results/liyue/rosters.html

Для каждого отряда — стандартные ростеры (созвездия / оружие / артефакты
каждого персонажа) и особые секции из его rosters.py, если они есть.
По умолчанию собираются все отряды, где есть просветлённый персонаж Ли Юэ.
"""

from __future__ import annotations

import argparse
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from gi_damage.visual.cards import CSS, SCROLL_JS, fmt
from gi_damage.visual.filters import FILTER_CSS, FILTER_HTML, FILTER_JS
from gi_damage.visual.rosters import ROSTER_CSS
from scripts.liyue.teams import discover_liyue_folders
from scripts.stellar.render_stellar_rosters import EXTRA_CSS, build_team, render_book
from scripts.stellar.render_stellar_teams_pdf import SharedIconStore
from scripts.paths import LIYUE_DIR

DEFAULT_OUT = LIYUE_DIR / "ростеры ли юэ.html"
DEFAULT_TITLE = "Ростеры отрядов Ли Юэ"


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--out", default=DEFAULT_OUT)
    parser.add_argument("--only", default=None,
                        help="фильтр по имени папки отряда")
    parser.add_argument("--columns", type=int, default=2,
                        help="ростеров в ряд внутри отряда")
    args = parser.parse_args()

    folders = [d for d in discover_liyue_folders()
               if not args.only or args.only in d]
    if not folders:
        print("Нет отрядов Ли Юэ под этот фильтр.")
        return 1

    store = SharedIconStore()
    toc, body = [], []
    n_teams, n_sections = 0, 0
    for folder in folders:
        print(f"  {folder} ...", end="", flush=True)
        try:
            base, book = build_team(folder)
        except Exception as exc:
            print(f" ОШИБКА: {type(exc).__name__}: {exc}")
            body.append(
                f"<details class='team' id='{folder}'><summary>{html.escape(folder)}</summary>"
                f"<p class='err'>Не собирается: {html.escape(type(exc).__name__)}: "
                f"{html.escape(str(exc))}</p></details>")
            continue
        print(f" {len(book.sections)} ростеров")
        n_teams += 1
        n_sections += len(book.sections)
        toc.append(
            f"<a href='#{folder}' onclick=\"document.getElementById('{folder}').open=true\">"
            f"{html.escape(base.team_name)}<span class='d'>{fmt(base.dps)}</span></a>")
        chars = "|".join(html.escape(n, quote=True) for n in base.characters)
        team_attr = html.escape(base.team_name, quote=True)
        body.append(
            f"<details class='team' id='{folder}' data-filter-block "
            f"data-chars='{chars}' data-name='{team_attr}'>"
            f"<summary>{html.escape(base.team_name)}"
            f"<span class='folder'>{folder}</span><span class='d'>DPS {fmt(base.dps)} · "
            f"{base.rotation_time:g} с</span></summary>"
            f"<div class='rgrid' style='--cols:{max(1, args.columns)}'>"
            f"{render_book(book, store, n_sections)}</div></details>")

    page = (f"<!doctype html><html lang='ru'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{DEFAULT_TITLE}</title>"
            f"<style>{FILTER_CSS}{CSS}{ROSTER_CSS}{EXTRA_CSS}</style></head><body>"
            f"{FILTER_HTML}<h1>{DEFAULT_TITLE}</h1>"
            f"<p class='rot' style='margin:0 20px 8px'>{n_teams} отрядов, "
            f"{n_sections} ростеров. База каждого отряда — первая команда из "
            f"all_teams(); «% от базы» — к ней.</p>"
            f"<div class='tools'><button onclick=\"document.querySelectorAll('details.team')"
            f".forEach(e=>e.open=true)\">Развернуть всё</button>"
            f"<button onclick=\"document.querySelectorAll('details.team')"
            f".forEach(e=>e.open=false)\">Свернуть всё</button></div>"
            f"<nav class='toc'>{''.join(toc)}</nav>{''.join(body)}"
            f"{store.script()}{FILTER_JS}{SCROLL_JS}</body></html>")
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")
    print(f"HTML: {out.resolve()}  ({out.stat().st_size / 1e6:.1f} МБ, "
          f"иконок: {len(store.uris)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
