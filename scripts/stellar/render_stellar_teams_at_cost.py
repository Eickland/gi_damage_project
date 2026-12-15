#!/usr/bin/env python3
"""Все отряды одной карточкой на заданном уровне инвестиций.

    python -m scripts.stellar.render_stellar_teams_at_cost --cost 5
    python -m scripts.stellar.render_stellar_teams_at_cost --cost 5 --html-only
    python -m scripts.stellar.render_stellar_teams_at_cost --cost 5 --only vesna

Модель стоимости:
  * 4★-персонажи и явно бесплатные персонажи — 0 кост, всегда C6:
    Валера, Сахароза, Диона, Ци Ци, Алеша, Фарузан, Крио ГГ;
  * сигнатурное оружие Крио ГГ бесплатно (R5);
  * Мидзуки закреплена на C2;
  * Яэ Мико, Сайно и Ризли начинают с бесплатной C1 (C1R0 стоит 1 кост
    как легендарный персонаж);
  * каждый остальной (легендарный) персонаж стоит 1 кост;
  * созвездие легендарного персонажа — 1 кост;
  * сигнатурное оружие — 1 кост за R1, каждое следующее пробуждение +1;
  * базовое оружие — 0 кост.

Для каждого отряда берётся первая команда из all_teams() и на бюджете
``cost - базовая стоимость`` выбирается лучший DPS (plan_investments).

Фильтр по персонажам — общий для больших отчётов: включение/исключение
кликом, состояние в URL (`?inc=…&exc=…`).
"""

from __future__ import annotations

import argparse
import importlib
import sys
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.search import Investable, SignatureWeapon, plan_investments
from gi_damage.data.baseline import baseline_team
from gi_damage.data.signatures import SIGNATURES
from gi_damage.visual.standard_invest import (
    _BY_NAME,
    _maker,
    anastasia_dd_tweak,
)
from gi_damage.teams.catalog import builds_module, report_groups
from scripts.stellar.render_stellar_teams_pdf import pick_teams, render, to_pdf
from scripts.paths import STAR_TEAMS_DIR

#: 0 кост, всегда C6.
FREE_C6 = {
    "Валера", "Сахароза", "Диона", "Ци Ци", "Алеша", "Фарузан", "Крио ГГ",
}

#: персонажи, у которых C1 уже есть бесплатно.
FREE_C1 = {"Яэ Мико", "Сайно", "Ризли"}

#: закреплённое созвездие, не требующее покупок.
FIXED_CONSTELLATION = {"Мидзуки": 2}


def _base_team(team, locked: dict | None = None):
    """Базовая линия с бесплатными C6, C2 Мидзуки и C0 у остальных."""
    base, _changes = baseline_team(team)
    locked = locked or {}
    builds = []
    for b in base.builds:
        c = (6 if b.name in FREE_C6
             else FIXED_CONSTELLATION.get(b.name, 1 if b.name in FREE_C1 else 0))
        b = replace(b, constellation=c)
        if b.name in locked:
            b = replace(b, weapon=locked[b.name])
        builds.append(b)
    label = ", ".join(
        f"C{b.constellation}R{b.weapon.refinement if b.weapon else 0} {b.name}"
        for b in builds
    )
    return replace(base, builds=tuple(builds), name=label)


def _base_cost(team) -> int:
    return sum(1 for b in team.builds if b.name not in FREE_C6)


def _best_at_cost(team, mod, target_cost: int, beam: int = 200):
    locked = getattr(mod, "LOCKED_WEAPONS", {})
    base = _base_team(team, locked)
    base_cost = _base_cost(base)
    if base_cost > target_cost:
        return None, base_cost, 0

    budget = target_cost - base_cost
    if budget <= 0:
        return base.compute(), base_cost, 0

    inv: list[Investable] = []
    for b in base.builds:
        if b.name in FREE_C6 or b.name in FIXED_CONSTELLATION:
            continue
        inv.append(Investable(
            b.name, b.name, _maker(mod, base, b),
            owned=True, start_constellation=b.constellation,
        ))

    wps: list[SignatureWeapon] = []
    for b in base.builds:
        if b.name in locked:
            continue
        sigs = sorted(SIGNATURES.get(b.name, ()))
        if not sigs:
            continue
        weapon = _BY_NAME.get(sigs[0])
        if weapon is None:
            continue
        r0 = (b.weapon.refinement
              if b.weapon is not None and b.weapon.name == weapon.name else 0)
        if r0 >= 5:
            continue
        wps.append(SignatureWeapon(b.name, weapon))

    if not inv and not wps:
        return base.compute(), base_cost, 0

    plan = plan_investments(base, inv, wps, budget=budget, beam=beam,
                            tweak=anastasia_dd_tweak)
    last = plan.levels[-1]
    state = last.best.state

    # Roster.run() называет команду labels покупок («Алеша: …»), а не
    # составом. Собираем нормальное CxRy-имя по фактическим сборкам.
    builds = list(base.builds)
    for i, it in enumerate(inv):
        c = it.constellation_at(state[i])
        if c is None:
            continue
        for j, b in enumerate(builds):
            if b.name == it.slot:
                builds[j] = it.make(c)
                break
    for j, w in enumerate(wps):
        r = state[len(inv) + j]
        if r <= 0:
            continue
        for k, b in enumerate(builds):
            if b.name == w.slot:
                builds[k] = replace(b, weapon=w.weapon.at(r))
                break
    team = replace(base, builds=tuple(builds))
    result = replace(last.best.result, team_name=team.display_name)
    return result, base_cost, last.cost


def main() -> int:
    ap = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--cost", type=int, default=5,
                    help="итоговый уровень инвестиций всех отрядов (по умолчанию 5)")
    ap.add_argument("--out", default=None,
                    help="HTML/PDF; по умолчанию results/star_teams/инвест-{cost}.html/.pdf")
    ap.add_argument("--html-only", action="store_true", help="не печатать PDF")
    ap.add_argument("--columns", type=int, default=2, help="карточек в ряд")
    ap.add_argument("--only", default=None, help="фильтр по имени папки отряда")
    ap.add_argument("--beam", type=int, default=200, help="ширина луча поиска инвестиций")
    args = ap.parse_args()

    if args.cost < 0:
        ap.error("--cost должен быть >= 0")

    groups = []
    skipped = []
    for gtitle, entries in report_groups():
        items = []
        for entry in entries:
            folder, func = entry.slug, entry.function
            if args.only and args.only not in folder:
                continue
            try:
                mod = importlib.import_module(builds_module(folder))
                teams = pick_teams(getattr(mod, func)(), 0)
                team = next(iter(teams.values()))
                result, base_cost, spent = _best_at_cost(team, mod, args.cost, args.beam)
            except Exception as exc:
                print(f"  {folder}: ПРОПУЩЕН — {type(exc).__name__}: {exc}")
                skipped.append(folder)
                continue
            if result is None:
                print(f"  {folder}: база {base_cost} кост > {args.cost} — пропущен")
                skipped.append(folder)
                continue
            actual = base_cost + spent
            result = replace(
                result,
                team_name=f"{result.team_name} · {actual} кост",
            )
            items.append((folder, [result]))
            print(f"  {folder}: база {base_cost} + {spent} = {actual} кост")
        if items:
            groups.append((gtitle, items))

    if not groups:
        print("Нет отрядов для отображения.")
        return 1

    title = f"Отряды на {args.cost} кост"
    note = (
        "0 кост: Валера, Сахароза, Диона, Ци Ци, Алеша, Фарузан, Крио ГГ "
        f"(C6; сигна Крио ГГ бесплатна), Мидзуки — C2; "
        "Яэ Мико, Сайно и Ризли — с бесплатной C1. "
        "Остальные персонажи — 1 кост, созвездия и сигны — по 1 косту."
    )
    page = render(groups, args.columns, title, note=note)

    html_path = Path(args.out) if args.out else STAR_TEAMS_DIR / f"инвест-{args.cost}.html"
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(page, encoding="utf-8")
    print(f"HTML: {html_path.resolve()}  ({html_path.stat().st_size / 1e6:.2f} МБ)")
    if skipped:
        print(f"Пропущено отрядов: {len(skipped)}")

    if not args.html_only:
        pdf_path = html_path.with_suffix(".pdf")
        to_pdf(html_path, pdf_path)
        print(f"PDF: {pdf_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
