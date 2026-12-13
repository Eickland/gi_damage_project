"""Проверки сигны Чжунли."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.factions import LIYUE
from gi_damage.data.signatures import signature_refinement
from gi_damage.data.tags import ON
from gi_damage.data.weapons import ZHONGLI_SIGNATURE


def _team(wearer_faction: str = LIYUE):
    wearer = Character(name="Чжунли", element="geo", faction=wearer_faction,
                       stats={S.BASE_HP: 20000.0})
    ally = Character(name="Союзник", element="pyro", stats={})
    team = Team("тест", [
        Build(character=wearer, weapon=ZHONGLI_SIGNATURE.at(1)),
        Build(character=ally),
    ])
    return team, wearer, ally


class ZhongliSignatureTest(unittest.TestCase):
    def test_base_stats(self) -> None:
        self.assertEqual(ZHONGLI_SIGNATURE.base_atk, 476.0)
        self.assertAlmostEqual(
            ZHONGLI_SIGNATURE.at(1).resolved_stats()[S.CRIT_VALUE], 1.103)

    def test_r1_bonus(self) -> None:
        team, wearer, ally = _team()
        resolver = team.stat_resolver()
        wearer_stats = resolver.stats(wearer.name, frozenset())
        ally_stats = resolver.stats(ally.name, frozenset({ON}))
        self.assertAlmostEqual(wearer_stats.get(S.HP_PCT), 0.16)
        # 20000 HP × 1.16 = 23200; 0.7% × 1.5 × 23.2 = 24.36%.
        self.assertAlmostEqual(wearer_stats.dmg_bonus(), 0.2436)
        self.assertAlmostEqual(ally_stats.dmg_bonus(), 0.2436)

    def test_r5_doubles(self) -> None:
        wearer = Character(name="Чжунли", element="geo", faction=LIYUE,
                           stats={S.BASE_HP: 20000.0})
        team = Team("тест", [
            Build(character=wearer, weapon=ZHONGLI_SIGNATURE.at(5)),
        ])
        stats = team.stat_resolver().stats(wearer.name, frozenset())
        self.assertAlmostEqual(stats.get(S.HP_PCT), 0.32)
        self.assertAlmostEqual(stats.dmg_bonus(), 0.5544)

    def test_signature_mapping(self) -> None:
        self.assertEqual(
            signature_refinement("Чжунли", ZHONGLI_SIGNATURE.at(1)), 1)


if __name__ == "__main__":
    unittest.main()
