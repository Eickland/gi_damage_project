#!/usr/bin/env python3
"""Проверка сгенерированных отрядов «Ризли (ДД) — SC».

    python -m scripts.verify_wriothesley_dd_sc

Проверяется: ограничения Ризли, комбо ``sc_4n5ca_n3``, Сердце горна,
уникальность саппорт-сетов, правило 10, Эпос у Сахарозы и выбор комбо Яэ.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.characters.wriothesley import WRIO_COMBO_DICT
from gi_damage.data.characters.yae import YAE_COMBO_DICT
from gi_damage.teams import catalog
from gi_damage.teams._factories.sandrone_dd_sc import UNIQUE_SUPPORT_SETS
from gi_damage.teams._factories.wriothesley_dd_sc import (
    FAMILY,
    yae_combo_for_time,
)
from gi_damage.teams._shared.existing import existing_support_sets

TEAMS = tuple(
    entry.supports for entry in catalog.generated_entries()
    if entry.family == FAMILY.key
)
slug = FAMILY.slug

FORBIDDEN = {"Алеша", "Ци Ци", "Диона", "Водяница"}


def _combo_tags() -> set[str]:
    tags: set[str] = set()
    char = WRIO_COMBO_DICT["sc_4n5ca_n3"]
    sources = list(char.sources)
    for c in char.constellations.values():
        sources.extend(c.sources)
    for src in sources:
        for occ in src.occurrences:
            tags.update(occ.state)
    return tags


def _four_piece(build) -> set[str]:
    return {a.name for a in build.artifacts if a.pieces >= 4}


def main() -> int:
    existing = existing_support_sets("Ризли")
    combo_tags = _combo_tags()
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
        expected = ["Ризли", *supports]
        if names != expected:
            errors.append(f"{folder}: состав {names}, ожидался {expected}")
        if team.dd_name() != "Ризли":
            errors.append(f"{folder}: ДД = {team.dd_name()!r}, ожидался Ризли")
        if team.build("Ризли").character is not WRIO_COMBO_DICT["sc_4n5ca_n3"]:
            errors.append(f"{folder}: у Ризли не комбо sc_4n5ca_n3")

        bad = sorted(set(names) & FORBIDDEN)
        if bad:
            errors.append(f"{folder}: запрещённые для Ризли персонажи {bad}")
        if frozenset(supports) in existing:
            errors.append(f"{folder}: такой набор саппортов уже есть в репозитории")

        support_builds = [b for b in team.builds if b.name != "Ризли"]
        if "Яэ Мико" in names:
            try:
                expected_yae = yae_combo_for_time(team.rotation_time)
            except ValueError as exc:
                errors.append(f"{folder}: {exc}")
            else:
                got = team.build("Яэ Мико").character
                if got is not YAE_COMBO_DICT[expected_yae]:
                    errors.append(
                        f"{folder}: Яэ {expected_yae}, а стоит другой вариант "
                        f"при ротации {team.rotation_time:.2f} с"
                    )

        if "Сахароза" in names:
            for b in support_builds:
                if b.name == "Сахароза" and b.weapon.name != "Эпос":
                    errors.append(f"{folder}: у Сахарозы не Эпос, а {b.weapon.name}")
                if b.name != "Сахароза" and b.weapon.name == "Эпос":
                    errors.append(f"{folder}: второй Эпос у {b.name} вместе с Сахарозой")

        electro = [b for b in support_builds if b.name in {"Митя", "Даника", "Яэ Мико"}]
        for b in support_builds:
            if b.name == "Даника" and len(electro) == 1 and b.weapon.name != "Двуручный меч фавония":
                errors.append(f"{folder}: Даника — единственный электро, но оружие {b.weapon.name}")
            if b.name == "Митя" and abs(b.time - 1.2) > 1e-9:
                errors.append(f"{folder}: у Мити время {b.time}, ожидалось 1.2")
            if b.name not in {"Митя"} and any(a.pieces != 4 for a in b.artifacts):
                errors.append(
                    f"{folder}: {b.name} — не 4-шт. набор: "
                    f"{[a.name + ':' + str(a.pieces) for a in b.artifacts]}"
                )

        support_sets = [name for b in support_builds for name in _four_piece(b)]
        dup = {name for name in support_sets if name in UNIQUE_SUPPORT_SETS
               and support_sets.count(name) > 1}
        if dup:
            errors.append(f"{folder}: повторяются саппорт-сеты {sorted(dup)}")
        if "Сердце горна" not in support_sets:
            errors.append(f"{folder}: в отряде нет Сердца горна")

        for b in support_builds:
            for _owner, buff in b.all_buffs():
                if not buff.temporary:
                    continue
                vv_tags = {t for t in buff.requires if t.startswith("vv_")}
                if vv_tags and "vv_cryo" not in vv_tags:
                    continue
                missing = set(buff.requires) - combo_tags
                if missing:
                    errors.append(
                        f"{folder}: {b.name}, временный бафф {buff.stat!r} "
                        f"требует {sorted(missing)}, которых нет в sc_4n5ca_n3"
                    )

        rows.append((folder, team.compute().dps))

    print(f"Проверено отрядов: {len(rows)} / {len(TEAMS)}")
    for folder, dps in sorted(rows, key=lambda x: -x[1]):
        print(f"  {folder:<48} DPS {dps:>12,.0f}")
    if errors:
        print(f"\nОШИБОК: {len(errors)}")
        for e in errors:
            print(" -", e)
        return 1
    print("\nОшибок нет: ограничения Ризли соблюдены, сеты и правило 10 проходят.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
