"""Проверки Ситлали и отряда Ху Тао / Е Лань / Ситлали / Син Цю."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build
from gi_damage.core.stats import S
from gi_damage.data.artifacts_presets import SUPPORT_SUBSTAT_PRESET
from gi_damage.data.characters.citlali import (CITLALI_COMBO_DICT,
                                               CITLALI_KIT, CITLALI_NAME,
                                               FROST_HURRICANE_EM)
from gi_damage.data.factions import NATLAN
from gi_damage.teams.hutao.hutao_yelan_citlali_xingqiu import builds as team_mod


class CitlaliTest(unittest.TestCase):
    def test_base_stats_and_faction(self) -> None:
        self.assertEqual(CITLALI_KIT.faction, NATLAN)
        self.assertEqual(CITLALI_KIT.element, "cryo")
        self.assertEqual(CITLALI_KIT.weapon_type, "catalyst")
        stats = Build(character=CITLALI_KIT).base_stats()
        self.assertEqual(stats.hp, 11634.0)
        self.assertEqual(stats.atk, 127.0)
        self.assertEqual(stats.defense, 763.0)
        self.assertEqual(stats.em, 115.0)

    def test_combo_sources(self) -> None:
        sources = {s.name: s for s in CITLALI_COMBO_DICT["eq"].sources}
        self.assertEqual(
            sum(o.count for o in sources["Обсидиановый цицимитль"].occurrences),
            1.0)
        hurricane = sources["Морозный ураган Ицпапы"]
        self.assertEqual(sum(o.count for o in hurricane.occurrences), 8.0)
        self.assertAlmostEqual(dict(hurricane.extra_scaling)["em"],
                               FROST_HURRICANE_EM)
        self.assertEqual(
            sum(o.count for o in sources["Ледяной шторм"].occurrences), 1.0)

    def test_pyro_hydro_res_shred(self) -> None:
        team = Team("Ситлали", [Build(character=CITLALI_KIT)])
        stats = team.stat_resolver().stats(CITLALI_NAME, frozenset())
        self.assertAlmostEqual(stats.res_reduction("pyro"), 0.20)
        self.assertAlmostEqual(stats.res_reduction("hydro"), 0.20)
        self.assertAlmostEqual(stats.res_reduction("cryo"), 0.0)

    def test_support_preset_has_no_crit(self) -> None:
        self.assertNotIn(S.CRIT_VALUE, SUPPORT_SUBSTAT_PRESET)
        self.assertNotIn(S.CRIT_RATE, SUPPORT_SUBSTAT_PRESET)
        self.assertNotIn(S.CRIT_DMG, SUPPORT_SUBSTAT_PRESET)

    def test_two_rotation_team(self) -> None:
        team = next(iter(team_mod.all_teams().values()))
        result = team.compute()
        self.assertAlmostEqual(result.rotation_time, 20.9, places=1)
        self.assertEqual(result.factions, {"Ли Юэ": 3, "Натлан": 1})
        self.assertEqual(result.resonances,
                         ("Ли Юэ — Просветление (2)",))
        self.assertGreater(result.dpr, 0.0)


if __name__ == "__main__":
    unittest.main()
