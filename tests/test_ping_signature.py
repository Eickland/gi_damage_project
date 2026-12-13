"""Проверки сигны Мадам Пин."""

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
from gi_damage.data.weapons import PING_SIGNATURE


class PingSignatureTest(unittest.TestCase):
    def test_base_stats(self) -> None:
        self.assertEqual(PING_SIGNATURE.base_atk, 674.0)
        self.assertAlmostEqual(
            PING_SIGNATURE.at(1).resolved_stats()[S.CRIT_VALUE], 0.442)

    def test_liyue_wearer_buffs_team(self) -> None:
        wearer = Character(name="Пин", element="hydro", faction=LIYUE, stats={})
        ally = Character(name="Союзник", element="pyro", stats={})
        team = Team("тест", [
            Build(character=wearer, weapon=PING_SIGNATURE.at(1)),
            Build(character=ally),
        ])
        stats = team.stat_resolver().stats("Союзник", frozenset({ON}))
        self.assertAlmostEqual(stats.get(S.ATK_PCT), 0.20)
        self.assertAlmostEqual(stats.dmg_bonus(), 0.20)

    def test_non_liyue_wearer_does_not_buff_team(self) -> None:
        wearer = Character(name="Носитель", element="pyro", stats={})
        ally = Character(name="Союзник", element="cryo", stats={})
        team = Team("тест", [
            Build(character=wearer, weapon=PING_SIGNATURE.at(1)),
            Build(character=ally),
        ])
        stats = team.stat_resolver().stats("Союзник", frozenset({ON}))
        self.assertAlmostEqual(stats.get(S.ATK_PCT), 0.0)
        self.assertAlmostEqual(stats.dmg_bonus(), 0.0)

    def test_r5_doubles(self) -> None:
        wearer = Character(name="Пин", element="hydro", faction=LIYUE, stats={})
        ally = Character(name="Союзник", element="pyro", stats={})
        team = Team("тест", [
            Build(character=wearer, weapon=PING_SIGNATURE.at(5)),
            Build(character=ally),
        ])
        stats = team.stat_resolver().stats("Пин", frozenset({ON}))
        self.assertAlmostEqual(stats.get(S.ATK_PCT), 0.40)
        self.assertAlmostEqual(stats.dmg_bonus(), 0.40)

    def test_signature_mapping(self) -> None:
        self.assertEqual(signature_refinement("Мадам Пин", PING_SIGNATURE.at(1)), 1)


if __name__ == "__main__":
    unittest.main()
