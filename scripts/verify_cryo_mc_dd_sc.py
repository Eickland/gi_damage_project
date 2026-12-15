#!/usr/bin/env python3
"""Проверка сгенерированных отрядов «Крио ГГ (ДД) — SC».

    python -m scripts.verify_cryo_mc_dd_sc
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.characters.yae import YAE_COMBO_DICT
from gi_damage.teams import catalog
from gi_damage.teams._factories.sandrone_dd_sc import UNIQUE_SUPPORT_SETS
from gi_damage.teams._factories.cryo_mc_dd_sc import (
    ELECTRO_SUPPORTS,
    FAMILY,
    REQUIRED_SC_SUPPORTS,
    SUPPORT_COOLDOWN,
    SUPPORT_TIME,
    yae_combo_for_time,
)
from gi_damage.teams._shared.existing import existing_support_sets

TEAMS = tuple(
    entry.supports for entry in catalog.generated_entries()
    if entry.family == FAMILY.key
)
slug = FAMILY.slug

CRYO = {"Одетта", "Анастасия", "Ци Ци", "Диона"}


def _four_piece(build) -> set[str]:
    return {a.name for a in build.artifacts if a.pieces >= 4}


def main() -> int:
    existing = existing_support_sets("Крио ГГ")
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
        expected = ["Крио ГГ", *supports]
        if names != expected:
            errors.append(f"{folder}: состав {names}, ожидался {expected}")
        if team.dd_name() != "Крио ГГ":
            errors.append(f"{folder}: ДД = {team.dd_name()!r}")
        if not (set(supports) & REQUIRED_SC_SUPPORTS):
            errors.append(f"{folder}: нет SC-саппорта/Сахарозы")
        if not (set(supports) & ELECTRO_SUPPORTS):
            errors.append(f"{folder}: нет электро-саппорта")
        if "Сахароза" in names and not (set(supports) & {"Одетта", "Анастасия", "Ци Ци", "Диона"}):
            errors.append(f"{folder}: Сахароза без второго крио")
        if frozenset(supports) in existing:
            errors.append(f"{folder}: такой набор саппортов уже есть")

        has_sucrose = "Сахароза" in names
        if has_sucrose:
            if "Крио ГГ E" not in team.rotation:
                errors.append(f"{folder}: с Сахарозой не отдельное E-комбо")
            if team.rotation.count("Сахароза") < 2:
                errors.append(f"{folder}: Сахароза должна выходить дважды")
        else:
            if "Крио ГГ E" in team.rotation:
                errors.append(f"{folder}: E-комбо без Сахарозы")

        if "Яэ Мико" in names:
            try:
                expected_yae = yae_combo_for_time(team.rotation_time)
            except ValueError as exc:
                errors.append(f"{folder}: {exc}")
            else:
                got = team.build("Яэ Мико").character
                if got is not YAE_COMBO_DICT[expected_yae]:
                    errors.append(f"{folder}: у Яэ не {expected_yae}")
                if expected_yae == "yae_sc_short_combo" and not (
                    18 <= team.rotation_time < 21
                ):
                    errors.append(f"{folder}: короткое комбо Яэ при {team.rotation_time:.2f} с")
        target = max(SUPPORT_COOLDOWN[s] for s in supports)
        if team.rotation_time + 1e-6 < target:
            errors.append(
                f"{folder}: ротация {team.rotation_time:.2f} с < отката {target:g} с"
            )

        cryo_count = 1 + sum(1 for s in supports if s in CRYO)
        if "Одетта" in names:
            odette = team.build("Одетта")
            if cryo_count >= 3:
                if "Одетта EQE" not in team.rotation:
                    errors.append(f"{folder}: 3 крио, но у Одетты нет Q в ротации")
                if abs(odette.time - (SUPPORT_TIME["Одетта"] + 1.5)) > 1e-6:
                    errors.append(f"{folder}: у Одетты нет времени взрыва")
            else:
                if "Одетта EQE" in team.rotation:
                    errors.append(f"{folder}: Q Одетты без 3 крио")

        support_builds = [b for b in team.builds if b.name != "Крио ГГ"]
        cmc_tags: set[str] = set()
        cmc_char = team.build("Крио ГГ").character
        cmc_sources = list(cmc_char.sources)
        for c in cmc_char.constellations.values():
            cmc_sources.extend(c.sources)
        for src in cmc_sources:
            for occ in src.occurrences:
                cmc_tags.update(occ.state)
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
                if b.name == "Водяница" and "vodya_lead_elem" in buff.requires:
                    continue
                vv_tags = {t for t in buff.requires if t.startswith("vv_")}
                if vv_tags and "vv_cryo" not in vv_tags:
                    continue
                missing = set(buff.requires) - cmc_tags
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
    print("\nОшибок нет: комбо, откаты, Q Одетты и правило 10 проходят.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
