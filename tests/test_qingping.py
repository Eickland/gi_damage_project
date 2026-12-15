"""Проверки Цин Пин и отрядов с ней."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.characters.qingping import (QING_COMBO_DICT, QING_KIT,
                                                QING_NAME)
from gi_damage.data.factions import LIYUE
from gi_damage.data.tags import ENLIGHTENED
from gi_damage.teams.catalog import builds_module

TEAMS = (
    "hutao_ping_qingping_yelan",
    "hutao_ping_qingping_xingqiu",
)


class QingPingTest(unittest.TestCase):
    def test_base(self) -> None:
        self.assertEqual(QING_KIT.faction, LIYUE)
        self.assertEqual(QING_KIT.element, "cryo")
        self.assertEqual(QING_KIT.weapon_type, "catalyst")
        stats = Build(character=QING_KIT).base_stats()
        self.assertEqual(stats.hp, 9081.0)
        self.assertAlmostEqual(stats.atk, 268.0 * 1.24)
        self.assertEqual(stats.defense, 570.0)
        self.assertAlmostEqual(stats.crit_value(), 0.6)

    def test_avg_buffs_and_c1(self) -> None:
        ally = Character(name="Ху Тао", element="pyro", faction=LIYUE,
                         enlightened=True, stats={})
        team = Team("тест", [Build(character=QING_KIT),
                             Build(character=ally)])
        stats = team.stat_resolver().stats(QING_NAME, frozenset())
        self.assertAlmostEqual(stats.dmg_bonus(), 0.188)
        self.assertAlmostEqual(stats.crit_rate(), 0.188)
        self.assertAlmostEqual(stats.get(S.CRIT_VALUE), 0.6 + 2 * 0.188)

        c1 = Build(character=QING_COMBO_DICT["eq"], constellation=1)
        c1_stats = Team("тест", [c1, Build(character=ally)]).stat_resolver().stats(
            QING_NAME, frozenset())
        self.assertAlmostEqual(c1_stats.dmg_bonus(), 0.209)
        self.assertEqual(
            sum(o.count for s in c1.all_sources()
                if s.name == "Воодушевление (C1)"
                for o in s.occurrences), 4.0)

    def test_enlightened_and_c6(self) -> None:
        ally = Character(name="Ху Тао", element="pyro", faction=LIYUE,
                         enlightened=True, stats={})
        state = Team("тест", [Build(character=QING_KIT)]).faction_state()
        self.assertIn(ENLIGHTENED, state.member_tags[QING_NAME])
        c6 = Build(character=QING_KIT, constellation=6)
        stats = Team("тест", [c6, Build(character=ally)]).stat_resolver().stats(
            QING_NAME, frozenset())
        self.assertAlmostEqual(stats.dmg_bonus(), 0.209 * 1.5)


class QingPingTeamsTest(unittest.TestCase):
    def test_four_teams(self) -> None:
        for folder in TEAMS:
            module = importlib.import_module(builds_module(folder))
            team = next(iter(module.all_teams().values()))
            result = team.compute()
            self.assertIn(QING_NAME, result.characters)
            self.assertEqual(len(result.characters), 4)
            self.assertGreater(result.dps, 0.0)


if __name__ == "__main__":
    unittest.main()
