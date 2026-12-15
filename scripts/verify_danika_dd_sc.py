#!/usr/bin/env python3
"""Проверка сгенерированных отрядов «Даника-ДД».

    python -m scripts.verify_danika_dd_sc
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.characters.danika import DANIKA_COMBO_DICT
from gi_damage.data.characters.yae import YAE_COMBO_DICT
from gi_damage.teams import catalog
from gi_damage.teams._factories.sandrone_dd_sc import UNIQUE_SUPPORT_SETS
from gi_damage.teams._factories.danika_dd_sc import (
    ELECTRO_SUPPORTS,
    FAMILY,
    yae_combo_for_time,
)
from gi_damage.teams._shared.existing import existing_support_sets

TEAMS = tuple(
    entry.supports for entry in catalog.generated_entries()
    if entry.family == FAMILY.key
)
slug = FAMILY.slug


def _four_piece(build) -> set[str]:
    return {a.name for a in build.artifacts if a.pieces >= 4}


def _character_tags(char) -> set[str]:
    sources = list(char.sources)
    for c in char.constellations.values():
        sources.extend(c.sources)
    return {tag for src in sources for occ in src.occurrences for tag in occ.state}


def main() -> int:
    existing = existing_support_sets("Даника")
    errors: list[str] = []
    rows: list[tuple[str, float]] = []

    for supports in TEAMS:
        folder = slug(supports)
        try:
            mod = importlib.import_module(f"gi_damage.teams.{folder}.builds")
            teams = mod.all_teams()
            if len(teams) != 1:
                errors.append(f"{folder}: all_teams() вернул {len(teams)} команд")
                continue
            team = next(iter(teams.values()))
            team.compute()
        except Exception as exc:
            errors.append(f"{folder}: {type(exc).__name__}: {exc}")
            continue

        names = [b.name for b in team.builds]
        expected = ["Даника", *supports]
        if names != expected:
            errors.append(f"{folder}: состав {names}, ожидался {expected}")
        if team.dd_name() != "Даника":
            errors.append(f"{folder}: ДД = {team.dd_name()!r}")
        if not (set(supports) & ELECTRO_SUPPORTS):
            errors.append(f"{folder}: нет второго электро")
        if "Сахароза" in names:
            errors.append(f"{folder}: Сахароза запрещена")
        if "Водяница" in names:
            errors.append(f"{folder}: Водяница запрещена")
        if frozenset(supports) in existing:
            errors.append(f"{folder}: такой набор саппортов уже есть")

        danika = team.build("Даника")
        if danika.character is not DANIKA_COMBO_DICT["dd_combo"]:
            errors.append(f"{folder}: у Даники не dd_combo")
        if danika.weapon.name != "Клинок искупления":
            errors.append(f"{folder}: у Даники не Клинок искупления")
        if abs(danika.time - 13.5) > 1e-9:
            errors.append(f"{folder}: у Даники время {danika.time}")
        expected_set = (
            "Сердце горна" if ({"Одетта", "Яэ Мико"} & set(supports))
            else "Разочарование"
        )
        if expected_set not in _four_piece(danika):
            errors.append(f"{folder}: у Даники {expected_set} не стоит")

        if "Яэ Мико" in names:
            try:
                expected_yae = yae_combo_for_time(team.rotation_time)
            except ValueError as exc:
                errors.append(f"{folder}: {exc}")
            else:
                got = team.build("Яэ Мико").character
                if got is not YAE_COMBO_DICT[expected_yae]:
                    errors.append(f"{folder}: у Яэ не {expected_yae}")

        support_builds = [b for b in team.builds if b.name != "Даника"]
        danika_tags = _character_tags(danika.character)
        support_sets = [name for b in support_builds for name in _four_piece(b)]
        dup = {name for name in support_sets if name in UNIQUE_SUPPORT_SETS
               and support_sets.count(name) > 1}
        if dup:
            errors.append(f"{folder}: повторяются саппорт-сеты {sorted(dup)}")
        if {"Одетта", "Яэ Мико"} & set(supports):
            if "Сердце горна" in support_sets:
                errors.append(f"{folder}: Сердце и у Даники, и у саппорта")
        elif "Сердце горна" not in support_sets:
            errors.append(f"{folder}: у саппортов нет Сердца горна")

        for b in support_builds:
            for _owner, buff in b.all_buffs():
                if not buff.temporary:
                    continue
                if b.name == "Водяница" and "vodya_lead_elem" in buff.requires:
                    continue
                vv_tags = {t for t in buff.requires if t.startswith("vv_")}
                if vv_tags and "vv_electro" not in vv_tags:
                    continue
                # Окна временных баффов проверяем по комбо Даники.
                missing = set(buff.requires) - danika_tags
                if missing:
                    errors.append(
                        f"{folder}: {b.name}, временный бафф {buff.stat!r} "
                        f"требует {sorted(missing)}"
                    )

        rows.append((folder, team.compute().dps))

    print(f"Проверено отрядов: {len(rows)} / {len(TEAMS)}")
    for folder, dps in sorted(rows, key=lambda x: -x[1])[:10]:
        print(f"  {folder:<48} DPS {dps:>12,.0f}")
    if errors:
        print(f"\nОШИБОК: {len(errors)}")
        for e in errors[:30]:
            print(" -", e)
        if len(errors) > 30:
            print(f" ... ещё {len(errors) - 30}")
        return 1
    print("\nОшибок нет: составы, сеты и правило 10 проходят.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
