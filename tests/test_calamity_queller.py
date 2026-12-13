"""Проверки оружия «Усмиритель бед»."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.tags import OFF, ON
from gi_damage.data.weapons import CALAMITY_QUELLER


def _resolver(refinement: int = 1):
    character = Character(name="Носитель", element="cryo",
                          stats={S.BASE_ATK: 100.0})
    build = Build(character=character,
                  weapon=CALAMITY_QUELLER.at(refinement))
    return Team("тест", [build]).stat_resolver()


class CalamityQuellerTest(unittest.TestCase):
    def test_base_stats(self) -> None:
        self.assertEqual(CALAMITY_QUELLER.base_atk, 741.0)
        self.assertAlmostEqual(
            CALAMITY_QUELLER.at(1).resolved_stats()[S.ATK_PCT], 0.165)

    def test_r1_passive(self) -> None:
        resolver = _resolver(1)
        on = resolver.stats("Носитель", frozenset({ON}))
        off = resolver.stats("Носитель", frozenset({OFF}))
        self.assertAlmostEqual(on.get(S.ATK_PCT), 0.165 + 0.18)
        self.assertAlmostEqual(off.get(S.ATK_PCT), 0.165 + 0.18 + 0.18)
        self.assertAlmostEqual(on.dmg_bonus(), 0.12)

    def test_r5_doubles_passive(self) -> None:
        resolver = _resolver(5)
        on = resolver.stats("Носитель", frozenset({ON}))
        off = resolver.stats("Носитель", frozenset({OFF}))
        self.assertAlmostEqual(on.get(S.ATK_PCT), 0.165 + 0.36)
        self.assertAlmostEqual(off.get(S.ATK_PCT), 0.165 + 0.36 + 0.36)
        self.assertAlmostEqual(on.dmg_bonus(), 0.24)


if __name__ == "__main__":
    unittest.main()
