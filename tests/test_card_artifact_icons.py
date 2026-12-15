"""Проверки размера иконок двойных сетов в карточках."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.teams.wriothesley.wriothesley_odette_mitya_nicole import (
    builds as team_mod,
)
from gi_damage.visual.cards import CSS, _character_column
from gi_damage.visual.icons import IconStore


class CardArtifactIconsTest(unittest.TestCase):
    def test_double_set_gets_smaller_icons(self) -> None:
        team = next(iter(team_mod.all_teams().values()))
        setup = team.compute().setup
        store = IconStore()
        double = _character_column("Николь", setup["Николь"], store)
        single = _character_column("Ризли", setup["Ризли"], store)
        self.assertIn('class="arts double"', double)
        self.assertNotIn('class="arts double"', single)
        self.assertIn(".arts.double .ic.art{width:36px;height:36px}", CSS)


if __name__ == "__main__":
    unittest.main()
