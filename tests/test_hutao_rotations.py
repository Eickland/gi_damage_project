"""Проверки реестра ротаций Ху Тао."""

from __future__ import annotations

import importlib
import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.characters.hutao import (
    HUTAO_COMBO_DICT,
    HUTAO_ROTATIONS,
    HUTAO_ROTATION_TIMES,
    HUTAO_TEAM_ROTATIONS,
    HutaoRotation,
    available_rotations,
)
from gi_damage.teams._shared.builders import (
    hutao_xingqiu_zhongli_yelan as builder,
)
from gi_damage.teams.hutao.hutao_nicole_sucrose_xingqiu import (
    builds as nicole_builder,
)
from gi_damage.teams.hutao.hutao_ping_qingping_yelan import (
    builds as qingping_builder,
)
from gi_damage.teams import catalog


class HutaoRotationRegistryTest(unittest.TestCase):
    def test_profiles_and_times_are_consistent(self) -> None:
        self.assertEqual(set(HUTAO_ROTATIONS), set(HUTAO_ROTATION_TIMES))
        for name, rotation in HUTAO_ROTATIONS.items():
            times = HUTAO_ROTATION_TIMES[name]
            self.assertEqual(len(rotation.phases), len(times), name)
            self.assertEqual(rotation.phase_count, len(rotation.phases), name)
            self.assertGreater(len(rotation.phases), 0, name)
            for phase in rotation.phases:
                self.assertIn(phase.combo, HUTAO_COMBO_DICT, name)
                self.assertIsInstance(phase.tags, tuple, name)
            for phase_times in times:
                self.assertTrue(phase_times, name)
                self.assertTrue(all(value > 0 for value in phase_times.values()),
                                name)

    def test_team_defaults_point_to_known_profiles(self) -> None:
        for family, profile in HUTAO_TEAM_ROTATIONS.items():
            self.assertIn(profile, HUTAO_ROTATIONS, family)

    def test_available_rotations_filters_by_composition(self) -> None:
        members = ("Ху Тао", "Син Цю", "Чжунли", "Е Лань")
        self.assertIn("xingqiu_zhongli_yelan",
                      available_rotations(members, phases=2))
        self.assertNotIn("xianyun_yelan_ping",
                         available_rotations(members, phases=2))

    def test_builder_uses_selected_profile(self) -> None:
        base_name = "xingqiu_zhongli_yelan"
        alt_name = f"{base_name}_test_alt"
        base = HUTAO_ROTATIONS[base_name]
        alt = HutaoRotation(phases=(
            replace(base.phases[0], name="Тестовая фаза 1"),
            replace(base.phases[1], name="Тестовая фаза 2"),
        ))
        HUTAO_ROTATIONS[alt_name] = alt
        HUTAO_ROTATION_TIMES[alt_name] = HUTAO_ROTATION_TIMES[base_name]
        self.addCleanup(HUTAO_ROTATIONS.pop, alt_name, None)
        self.addCleanup(HUTAO_ROTATION_TIMES.pop, alt_name, None)

        team = builder.make_team("тест", rotation=alt_name)
        self.assertEqual([phase.name for phase in team.phases],
                         ["Тестовая фаза 1", "Тестовая фаза 2"])
        self.assertEqual(team.rotation, base.phases[0].rotation)

        with self.assertRaises(ValueError):
            builder.make_team("тест", rotation="xianyun_yelan_ping")

    def test_team_mapping_can_switch_rotation(self) -> None:
        family = "xingqiu_zhongli_yelan"
        alt_name = f"{family}_test_alt"
        base = HUTAO_ROTATIONS[family]
        HUTAO_ROTATIONS[alt_name] = HutaoRotation(phases=(
            replace(base.phases[0], name="Тестовая фаза 1"),
            replace(base.phases[1], name="Тестовая фаза 2"),
        ))
        HUTAO_ROTATION_TIMES[alt_name] = HUTAO_ROTATION_TIMES[family]
        old_value = HUTAO_TEAM_ROTATIONS[family]
        HUTAO_TEAM_ROTATIONS[family] = alt_name
        self.addCleanup(HUTAO_ROTATIONS.pop, alt_name, None)
        self.addCleanup(HUTAO_ROTATION_TIMES.pop, alt_name, None)
        self.addCleanup(HUTAO_TEAM_ROTATIONS.__setitem__, family, old_value)

        team = builder.make_team("тест")
        self.assertEqual([phase.name for phase in team.phases],
                         ["Тестовая фаза 1", "Тестовая фаза 2"])

    def test_builders_take_phase_count_from_profile(self) -> None:
        def add_one_phase(name: str) -> str:
            alt = f"{name}_one_phase_test"
            base = HUTAO_ROTATIONS[name]
            HUTAO_ROTATIONS[alt] = HutaoRotation(phases=(base.phases[0],))
            HUTAO_ROTATION_TIMES[alt] = HUTAO_ROTATION_TIMES[name][:1]
            self.addCleanup(HUTAO_ROTATIONS.pop, alt, None)
            self.addCleanup(HUTAO_ROTATION_TIMES.pop, alt, None)
            return alt

        shared_alt = add_one_phase("xingqiu_zhongli_yelan")
        shared_team = builder.make_team("тест", rotation=shared_alt)
        self.assertEqual(len(shared_team.phases), 1)

        qingping_alt = add_one_phase("qingping_yelan")
        qingping_team = next(iter(
            qingping_builder.all_teams(rotation=qingping_alt).values()))
        self.assertEqual(len(qingping_team.phases), 1)

        nicole_alt = add_one_phase("nicole_sucrose_xingqiu")
        nicole_team = nicole_builder.make_team("тест", rotation=nicole_alt)
        self.assertEqual(len(nicole_team.phases), 1)

    def test_two_hydro_teams_use_n2w_combos(self) -> None:
        combo_names = {id(character): name
                       for name, character in HUTAO_COMBO_DICT.items()}
        for entry in catalog.all_entries():
            if "hutao" not in entry.slug:
                continue
            module = importlib.import_module(entry.builds_module)
            for team in module.all_teams().values():
                hydro = [build for build in team.builds
                         if build.character.element == "hydro"]
                if len(hydro) < 2:
                    continue
                names = {build.name for build in team.builds}
                combo = combo_names[id(team.build("Ху Тао").character)]
                if "Сянь Юнь" in names:
                    self.assertEqual(combo, "xianyun_plunge", entry.slug)
                    continue
                expected = (
                    "n2w_n2c"
                    if ({"Син Цю", "Е Лань"} <= names
                        or {"Е Лань", "Мона"} <= names)
                    else "n2w_n2c_less_vape"
                )
                self.assertEqual(combo, expected, entry.slug)


if __name__ == "__main__":
    unittest.main()
