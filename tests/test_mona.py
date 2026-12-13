"""Проверки Моны."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.data.characters.mona import MONA_KIT, MONA_NAME
from gi_damage.data.factions import WITCHCRAFT


class MonaTest(unittest.TestCase):
    def test_base(self) -> None:
        self.assertEqual(MONA_KIT.faction, WITCHCRAFT)
        self.assertEqual(MONA_KIT.element, "hydro")
        self.assertEqual(MONA_KIT.weapon_type, "catalyst")
        stats = Build(character=MONA_KIT).base_stats()
        self.assertEqual(stats.hp, 10409.0)
        self.assertEqual(stats.atk, 335.0)
        self.assertEqual(stats.defense, 653.0)

    def test_omen_team_buff(self) -> None:
        ally = Character(name="Гань Юй", element="cryo", faction="",
                         stats={})
        team = Team("тест", [Build(character=MONA_KIT),
                             Build(character=ally)])
        st = team.stat_resolver().stats("Гань Юй", frozenset())
        self.assertAlmostEqual(st.dmg_bonus(), 0.60)


if __name__ == "__main__":
    unittest.main()
