"""Проверки сигнатур: Посох Хомы и Аква симулякрум."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.weapons import AQUA_SIMULACRA, STAFF_OF_HOMA


def _stats(weapon, refinement: int = 1):
    character = Character(name="Носитель", element="pyro",
                          stats={S.BASE_HP: 10000.0, S.BASE_ATK: 100.0})
    build = Build(character=character, weapon=weapon.at(refinement))
    return Team("тест", [build]).stat_resolver().stats(
        "Носитель", frozenset())


class HomaTest(unittest.TestCase):
    def test_base_stats(self) -> None:
        self.assertEqual(STAFF_OF_HOMA.base_atk, 608.0)
        self.assertAlmostEqual(
            STAFF_OF_HOMA.at(1).resolved_stats()[S.CRIT_VALUE], 0.662)

    def test_hp_and_atk_bonus(self) -> None:
        r1 = _stats(STAFF_OF_HOMA, 1)
        self.assertAlmostEqual(r1.hp, 12000.0)
        self.assertAlmostEqual(r1.get(S.FLAT_ATK), 0.018 * 12000.0)

        r5 = _stats(STAFF_OF_HOMA, 5)
        self.assertAlmostEqual(r5.hp, 14000.0)
        self.assertAlmostEqual(r5.get(S.FLAT_ATK), 0.034 * 14000.0)


class AquaTest(unittest.TestCase):
    def test_base_stats(self) -> None:
        self.assertEqual(AQUA_SIMULACRA.base_atk, 542.0)
        self.assertAlmostEqual(
            AQUA_SIMULACRA.at(1).resolved_stats()[S.CRIT_VALUE], 0.882)

    def test_hp_and_dmg_bonus(self) -> None:
        r1 = _stats(AQUA_SIMULACRA, 1)
        self.assertAlmostEqual(r1.hp, 11600.0)
        self.assertAlmostEqual(r1.dmg_bonus(), 0.20)

        r5 = _stats(AQUA_SIMULACRA, 5)
        self.assertAlmostEqual(r5.hp, 13200.0)
        self.assertAlmostEqual(r5.dmg_bonus(), 0.40)


if __name__ == "__main__":
    unittest.main()
