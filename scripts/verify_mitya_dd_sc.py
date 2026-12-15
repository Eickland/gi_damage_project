#!/usr/bin/env python3
"""Проверка сгенерированных отрядов «Митя-ДД».

    python -m scripts.verify_mitya_dd_sc
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.characters.mitya import MITYA_COMBO_DICT
from gi_damage.data.characters.yae import YAE_COMBO_DICT
from gi_damage.teams import catalog
from gi_damage.teams._factories.sandrone_dd_sc import UNIQUE_SUPPORT_SETS
from gi_damage.teams._factories.mitya_dd_sc import FAMILY, yae_combo_for_team
from gi_damage.teams._shared.existing import existing_support_sets

TEAMS = tuple(
    entry.supports for entry in catalog.generated_entries()
    if entry.family == FAMILY.key
)
slug = FAMILY.slug


def _combo_tags(name: str) -> set[str]:
    tags: set[str] = set()
    char = MITYA_COMBO_DICT[name]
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
    existing = existing_support_sets("Митя")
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
        expected = ["Митя", *supports]
        if names != expected:
            errors.append(f"{folder}: состав {names}, ожидался {expected}")
        if team.dd_name() != "Митя":
            errors.append(f"{folder}: ДД = {team.dd_name()!r}, ожидался Митя")
        if frozenset(supports) in existing:
            errors.append(f"{folder}: такой набор саппортов уже есть в репозитории")

        support_builds = [b for b in team.builds if b.name != "Митя"]
        if "Анастасия" in names:
            cryo = {"Одетта", "Анастасия"}
            only_cryo = sum(1 for n in names if n in cryo) == 1
            expected_bow = "Лук фавония" if only_cryo else "Напевы ветра"
            got_bow = team.build("Анастасия").weapon.name
            if got_bow != expected_bow:
                errors.append(
                    f"{folder}: у Анастасии {got_bow}, ожидался {expected_bow} "
                    f"(единственный крио: {only_cryo})"
                )
        has_sucrose = "Сахароза" in names
        expected_combo = "dd_overload_sucrose" if has_sucrose else "dd_overload"
        if team.build("Митя").character is not MITYA_COMBO_DICT[expected_combo]:
            errors.append(f"{folder}: у Мити не {expected_combo}")

        if "Яэ Мико" in names:
            try:
                expected_yae = yae_combo_for_team(supports, team.rotation_time)
            except ValueError as exc:
                errors.append(f"{folder}: {exc}")
            else:
                got = team.build("Яэ Мико").character
                if got is not YAE_COMBO_DICT[expected_yae]:
                    errors.append(
                        f"{folder}: Яэ {expected_yae}, а стоит другой вариант "
                        f"при ротации {team.rotation_time:.2f} с"
                    )

        if has_sucrose:
            for b in support_builds:
                if b.name == "Сахароза":
                    if b.weapon.name != "Церемон":
                        errors.append(
                            f"{folder}: у Сахарозы {b.weapon.name}, "
                            "ожидались Церемониальные мемуары"
                        )
                    if abs(b.time - 2.4) > 1e-9:
                        errors.append(f"{folder}: у Сахарозы время {b.time}, ожидалось 2.4")
                if b.weapon.name == "Эпос":
                    errors.append(f"{folder}: Эпос у {b.name}, а Мите он не нужен")
            if team.rotation.count("Сахароза") < 2:
                errors.append(f"{folder}: в спецротации Сахароза должна выходить дважды")
        else:
            for b in support_builds:
                if b.weapon.name == "Эпос":
                    errors.append(f"{folder}: Эпос у {b.name}, а в dd_overload нет TTDS")

        if "Валера" in names:
            v = team.build("Валера")
            if abs(v.time - 3.5) > 1e-9:
                errors.append(f"{folder}: у Валеры время {v.time}, ожидалось 3.5")

        support_sets = [name for b in support_builds for name in _four_piece(b)]
        dup = {name for name in support_sets if name in UNIQUE_SUPPORT_SETS
               and support_sets.count(name) > 1}
        if dup:
            errors.append(f"{folder}: повторяются саппорт-сеты {sorted(dup)}")
        if "Сердце горна" not in support_sets:
            errors.append(f"{folder}: в отряде нет Сердца горна")

        combo_tags = _combo_tags(expected_combo)
        for b in support_builds:
            for _owner, buff in b.all_buffs():
                if not buff.temporary:
                    continue
                vv_tags = {t for t in buff.requires if t.startswith("vv_")}
                if vv_tags and "vv_electro" not in vv_tags:
                    continue
                missing = set(buff.requires) - combo_tags
                if missing:
                    errors.append(
                        f"{folder}: {b.name}, временный бафф {buff.stat!r} "
                        f"требует {sorted(missing)}, которых нет в {expected_combo}"
                    )

        rows.append((folder, team.compute().dps))

    print(f"Проверено отрядов: {len(rows)} / {len(TEAMS)}")
    for folder, dps in sorted(rows, key=lambda x: -x[1]):
        print(f"  {folder:<44} DPS {dps:>12,.0f}")
    if errors:
        print(f"\nОШИБОК: {len(errors)}")
        for e in errors:
            print(" -", e)
        return 1
    print("\nОшибок нет: сеты и правило 10 проходят.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
