#!/usr/bin/env python3
"""Рендер обычных карточек отрядов с просветлёнными персонажами Ли Юэ.

Скрипт сам находит отряды в ``gi_damage/teams/*/builds.py``, оставляет те,
где есть хотя бы один просветлённый персонаж фракции ``Ли Юэ``, считает их
и кладёт HTML-страницу в отдельную папку.

    python -m scripts.liyue.render_liyue_teams
    python -m scripts.liyue.render_liyue_teams --out results/liyue/teams.html
"""

from __future__ import annotations

import argparse
import html
import importlib
import pkgutil
import sys
from pathlib import Path
from typing import List, Sequence, Tuple

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import gi_damage.teams as TEAMS
from gi_damage.core.engine import Team
from gi_damage.data.factions import LIYUE
from gi_damage.visual import IconStore
from gi_damage.visual.cards import render_page
from scripts.paths import LIYUE_DIR

DEFAULT_OUT = LIYUE_DIR / "liyue_teams.html"
DEFAULT_TITLE = "Отряды Ли Юэ"


def discover_liyue_teams() -> List[Tuple[Team, List[str]]]:
    """(отряд, имена персонажей Ли Юэ) для всех подходящих отрядов."""
    found: List[Tuple[Team, List[str]]] = []
    for module_info in pkgutil.iter_modules(TEAMS.__path__):
        try:
            module = importlib.import_module(
                f"gi_damage.teams.{module_info.name}.builds")
        except ModuleNotFoundError:
            continue
        all_teams = getattr(module, "all_teams", None)
        if all_teams is None:
            continue
        for team in all_teams().values():
            liyue = [b.name for b in team.builds
                     if b.character.faction == LIYUE]
            if any(b.character.faction == LIYUE and b.character.enlightened
                   for b in team.builds):
                found.append((team, liyue))
    # Сначала отряды с большим числом персонажей Ли Юэ, затем по имени.
    found.sort(key=lambda item: (-len(item[1]), item[0].name))
    return found


def summary_html(results: Sequence) -> str:
    """Таблица ``class='summary'``, которую читает gi_web."""
    best = max((r.dps for r in results), default=1.0) or 1.0
    groups: dict[str, list] = {}
    for result in results:
        dd_name = max(result.characters,
                      key=lambda name: result.characters[name].total)
        groups.setdefault(dd_name, []).append(result)

    rows = []
    for dd_name in sorted(groups, key=lambda n: -max(r.dps for r in groups[n])):
        rows.append(f"<tr><td class='g' colspan='4'>{html.escape(dd_name)}</td></tr>")
        for result in sorted(groups[dd_name], key=lambda r: -r.dps):
            width = result.dps / best * 100
            rows.append(
                f"<tr><td>{html.escape(result.team_name)}</td>"
                f"<td class='bar'><i style='width:{width:.1f}%'></i></td>"
                f"<td class='dps'>{result.dps:.0f}</td>"
                f"<td class='t'>{result.rotation_time:g} с</td></tr>")

    return (
        "<details class='summary-box' open><summary>"
        f"Таблица DPS — {len(results)} отрядов</summary>"
        "<table class='summary'><thead><tr><th>Отряд</th><th></th>"
        "<th style='text-align:right'>DPS</th>"
        "<th style='text-align:right'>Ротация</th></tr></thead>"
        f"<tbody>{''.join(rows)}</tbody></table></details>"
        "<style>"
        ".summary-box{margin:18px 0 24px;border:1px solid #2a2b33;border-radius:10px;padding:12px 14px}"
        ".summary-box>summary{cursor:pointer;font-weight:700;color:#e6d7a3;margin-bottom:10px}"
        ".summary{width:100%;border-collapse:collapse;font-size:14px}"
        ".summary th,.summary td{padding:6px 8px;border-bottom:1px solid #26272e;text-align:left}"
        ".summary th{color:#9a9aa6;font-weight:500}"
        ".summary td.g{padding-top:14px;color:#e6d7a3;font-weight:700;border-bottom-color:#4a4b55}"
        ".summary td.dps,.summary td.t{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}"
        ".summary td.bar{width:34%}.summary td.bar i{display:block;height:8px;background:#c8a96b;border-radius:3px}"
        "</style>"
    )


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--out", default=str(DEFAULT_OUT),
                        help=f"путь к HTML (по умолчанию {DEFAULT_OUT})")
    parser.add_argument("--title", default=DEFAULT_TITLE,
                        help="заголовок страницы")
    parser.add_argument("--columns", type=int, default=2,
                        help="колонок в сетке карточек")
    args = parser.parse_args()

    teams = discover_liyue_teams()
    if not teams:
        raise SystemExit("Отряды с персонажами Ли Юэ не найдены")

    store = IconStore()
    results = []
    for team, _liyue in teams:
        result = team.compute()
        results.append(result)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    page = render_page(results, title=args.title, columns=args.columns,
                       store=store)
    summary = summary_html(results)
    marker = '<div class="grid"'
    if marker in page:
        page = page.replace(marker, summary + marker, 1)
    else:
        page = page.replace("</main>", summary + "</main>", 1)
    out.write_text(page, encoding="utf-8")

    print(f"Найдено отрядов Ли Юэ: {len(results)}")
    for result in results:
        print(f"  {result.team_name}")
    print(f"HTML: {out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
