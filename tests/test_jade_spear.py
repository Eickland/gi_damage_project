"""Проверки оружия «Нефритовый коршун»."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.tags import OFF, ON
from gi_damage.data.weapons import JADE_WINGED_SPEAR


def _stats(refinement: int = 1):
    character = Character(name="Носитель", element="pyro",
                          stats={S.BASE_ATK: 100.0})
    build = Build(character=character,
                  weapon=JADE_WINGED_SPEAR.at(refinement))
    return Team("тест", [build]).stat_resolver()


class JadeWingedSpearTest(unittest.TestCase):
    def test_base_stats(self) -> None:
        self.assertEqual(JADE_WINGED_SPEAR.base_atk, 674.0)
        self.assertAlmostEqual(
            JADE_WINGED_SPEAR.at(1).resolved_stats()[S.CRIT_VALUE], 0.442)

    def test_on_field_atk(self) -> None:
        resolver = _stats(1)
        on = resolver.stats("Носитель", frozenset({ON}))
        off = resolver.stats("Носитель", frozenset({OFF}))
        self.assertAlmostEqual(on.get(S.ATK_PCT), 0.30)
        self.assertAlmostEqual(_stats(5).stats(
            "Носитель", frozenset({ON})).get(S.ATK_PCT), 0.60)
        self.assertAlmostEqual(off.get(S.ATK_PCT), 0.0)


if __name__ == "__main__":
    unittest.main()
