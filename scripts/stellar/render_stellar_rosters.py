#!/usr/bin/env python3
"""Все ростеры звёздных отрядов в одном HTML.

    python -m scripts.stellar.render_stellar_rosters                  # «ростеры звездных команд.html»
    python -m scripts.stellar.render_stellar_rosters --out my.html
    python -m scripts.stellar.render_stellar_rosters --only sandrone  # только отряды, чьё имя содержит строку

Отряды и разделы берутся из gi_damage.teams.catalog.
Для каждого отряда — стандартные ростеры (созвездия / оружие / артефакты
каждого персонажа, gi_damage/visual/standard_rosters.py) и особые секции из
его rosters.py (функция extra, если есть).

Чтобы файл не раздувался, каждая иконка хранится в нём ОДИН раз (в конце
страницы), а картинки ссылаются на неё по номеру — без этого общий файл
весил бы сотни мегабайт. Отряды свёрнуты: раскрываются по клику, есть
оглавление и кнопки «развернуть/свернуть всё».

Фильтр по персонажам: клик по имени включает персонажа, второй клик
исключает, третий сбрасывает. Состояние хранится в URL (`?inc=…&exc=…`).
"""

from __future__ import annotations

import argparse
import contextlib
import html
import importlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.visual.cards import CSS, SCROLL_JS, fmt
from gi_damage.visual.filters import FILTER_CSS, FILTER_HTML, FILTER_JS
from gi_damage.visual.icons import IconStore
from gi_damage.visual.rosters import ROSTER_CSS, RosterBook, render_roster, render_swaps
from gi_damage.visual.standard_rosters import add_standard_sections
from gi_damage.teams.catalog import builds_module, report_groups, rosters_module
from scripts.stellar.render_stellar_teams_pdf import SharedIconStore
from scripts.paths import STAR_TEAMS_DIR

DEFAULT_OUT = STAR_TEAMS_DIR / "ростеры звездных команд.html"


EXTRA_CSS = """
.toc{margin:8px 20px 18px;columns:3 320px;font-size:13px}
.toc h3{margin:10px 0 4px;color:var(--line);font-size:14px;break-after:avoid}
.toc a{color:var(--ink);text-decoration:none;display:block;padding:1px 0}
.toc a:hover{color:var(--line)}
.toc .d{color:var(--mute);float:right;font-variant-numeric:tabular-nums}
.tools{margin:0 20px 10px}
.tools button{background:#2a2b33;color:var(--ink);border:1px solid #444;border-radius:4px;
  padding:4px 10px;margin-right:6px;cursor:pointer}
h2.grp{margin:28px 20px 6px;font-size:22px;color:var(--line)}
details.team{margin:8px 20px;border:1px solid #33343c;border-radius:6px;background:#141519}
details.team>summary{cursor:pointer;padding:8px 12px;font-weight:700;font-size:15px;list-style:none}
details.team>summary::-webkit-details-marker{display:none}
details.team>summary:before{content:"▸ ";color:var(--line)}
details.team[open]>summary:before{content:"▾ "}
details.team>summary .d{float:right;color:var(--mute);font-weight:400}
details.team .folder{color:var(--mute);font-weight:400;font-size:12px;margin-left:8px}
details.team .rgrid{padding:0 8px 8px;clear:both}
/* DPS в заголовке отряда висит справа (float) — на узком экране отдельной строкой,
   иначе он «свисает» в тело отряда и сужает сетку карточек */
@media(max-width:600px){
  details.team{margin:8px 6px}
  details.team>summary{padding:8px 10px}
  details.team>summary .d{float:none;display:block;margin-top:2px}
  details.team .folder{display:block;margin:2px 0 0}
  details.team .rgrid{padding:0 4px 6px}
  .toc{margin:8px 12px 14px}.tools{margin:0 12px 10px}h2.grp{margin:22px 12px 6px;font-size:19px}
}
.err{color:#f08080;margin:4px 12px 10px}
"""


def team_list(only: str | None):
    for title, entries in report_groups():
        seen = []
        for entry in entries:
            d = entry.slug
            if d not in seen and (not only or only in d):
                seen.append(d)
        if seen:
            yield title, seen


def build_team(d: str):
    """(база TeamResult, RosterBook) для отряда d."""
    builds = importlib.import_module(builds_module(d))
    try:
        rosters = importlib.import_module(rosters_module(d))
    except ImportError:
        rosters = None
    base = next(iter(builds.all_teams().values()))
    book = RosterBook()
    with contextlib.redirect_stdout(io.StringIO()):
        add_standard_sections(book, builds, base, skip=getattr(rosters, "SKIP", ()))
        extra = getattr(rosters, "extra", None)
        if extra is not None:
            extra(book, base)
    return base.compute(), book


def render_book(book: RosterBook, store: IconStore, start: int) -> str:
    cards = []
    for i, sec in enumerate(book.sections):
        title, results, key, ascending = sec[:4]
        notes = sec[4] if len(sec) > 4 else ()
        kind = sec[5] if len(sec) > 5 else "roster"
        if kind == "swap":
            cards.append(render_swaps(results, title, key, ascending, store, start + i, notes))
        else:
            base = sec[6] if len(sec) > 6 else 0
            cards.append(render_roster(results, title, key, ascending, store, start + i,
                                       notes, base))
    return "".join(cards)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--only", default=None, help="фильтр по имени папки отряда")
    ap.add_argument("--columns", type=int, default=2, help="ростеров в ряд внутри отряда")
    args = ap.parse_args()

    store = SharedIconStore()
    toc, body, n_teams, n_sections = [], [], 0, 0
    for gtitle, folders in team_list(args.only):
        toc.append(f"<h3>{html.escape(gtitle)}</h3>")
        body.append(f"<h2 class='grp' id='g{len(toc)}'>{html.escape(gtitle)}</h2>")
        for d in folders:
            print(f"  {d} ...", end="", flush=True)
            try:
                base, book = build_team(d)
            except Exception as exc:
                print(f" ОШИБКА: {type(exc).__name__}: {exc}")
                body.append(f"<details class='team' id='{d}'><summary>{html.escape(d)}</summary>"
                            f"<p class='err'>Не собирается: {html.escape(type(exc).__name__)}: "
                            f"{html.escape(str(exc))}</p></details>")
                continue
            print(f" {len(book.sections)} ростеров")
            n_teams += 1
            n_sections += len(book.sections)
            toc.append(f"<a href='#{d}' onclick=\"document.getElementById('{d}').open=true\">"
                       f"{html.escape(base.team_name)}<span class='d'>{fmt(base.dps)}</span></a>")
            chars = "|".join(html.escape(n, quote=True) for n in base.characters)
            team_attr = html.escape(base.team_name, quote=True)
            body.append(
                f"<details class='team' id='{d}' data-filter-block "
                f"data-chars='{chars}' data-name='{team_attr}'>"
                f"<summary>{html.escape(base.team_name)}"
                f"<span class='folder'>{d}</span><span class='d'>DPS {fmt(base.dps)} · "
                f"{base.rotation_time:g} с</span></summary>"
                f"<div class='rgrid' style='--cols:{max(1, args.columns)}'>"
                f"{render_book(book, store, n_sections)}</div></details>")

    title = "Ростеры звёздных команд"
    page = (f"<!doctype html><html lang='ru'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{title}</title><style>{FILTER_CSS}{CSS}{ROSTER_CSS}{EXTRA_CSS}</style></head><body>"
            f"{FILTER_HTML}<h1>{title}</h1>"
            f"<p class='rot' style='margin:0 20px 8px'>{n_teams} отрядов, {n_sections} ростеров. "
            f"База каждого отряда — первая команда из all_teams(); «% от базы» — к ней.</p>"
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
