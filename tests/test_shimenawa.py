"""Проверки набора артефактов «Воспоминания Симэнавы»."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.artifacts import SHIMENAWA


def _build(pieces: int = 4) -> Build:
    return Build(
        character=Character(name="Тест", element="pyro", stats={}),
        artifacts=(SHIMENAWA.at(pieces),),
        time=1.0,
    )


class ShimenawaTest(unittest.TestCase):
    def test_2p_atk(self) -> None:
        self.assertAlmostEqual(_build(2).base_stats().get(S.ATK_PCT), 0.18)

    def test_4p_attack_bonuses(self) -> None:
        stats = Team("тест", [_build()]).stat_resolver().stats(
            "Тест", frozenset())
        self.assertAlmostEqual(stats.dmg_bonus("normal"), 0.50)
        self.assertAlmostEqual(stats.dmg_bonus("charged"), 0.50)
        self.assertAlmostEqual(stats.dmg_bonus("plunge"), 0.50)
        self.assertAlmostEqual(stats.dmg_bonus("skill"), 0.0)

    def test_2p_does_not_give_4p(self) -> None:
        stats = Team("тест", [_build(2)]).stat_resolver().stats(
            "Тест", frozenset())
        self.assertAlmostEqual(stats.dmg_bonus("normal"), 0.0)


if __name__ == "__main__":
    unittest.main()
