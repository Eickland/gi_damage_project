"""Проверки Фишль, Моны и отряда с ними."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.characters.fischl import (FISCHL_COMBO_DICT, FISCHL_KIT,
                                               FISCHL_NAME)
from gi_damage.data.characters.mona import MONA_COMBO_DICT, MONA_NAME
from gi_damage.teams.hutao.hutao_yelan_mona_fischl import builds as team_mod


class FischlTest(unittest.TestCase):
    def test_base(self) -> None:
        self.assertEqual(FISCHL_KIT.element, "electro")
        self.assertEqual(FISCHL_KIT.weapon_type, "bow")
        self.assertEqual(FISCHL_KIT.faction, "Ведьмовство")

    def test_combo(self) -> None:
        sources = {s.name: s for s in FISCHL_COMBO_DICT["support"].sources}
        self.assertEqual(sum(o.count for o in sources["Oz (E)"].occurrences), 6.0)
        self.assertEqual(
            sum(o.count for o in sources["C6: Coordinated Attack"].occurrences),
            18.5)


class MonaComboTest(unittest.TestCase):
    def test_combo(self) -> None:
        sources = {s.name: s for s in MONA_COMBO_DICT["mona_support"].sources}
        self.assertEqual(sum(o.count for o in sources["E (tick)"].occurrences), 4.0)
        self.assertEqual(sum(o.count for o in sources["Q (initial)"].occurrences), 1.0)


class TeamTest(unittest.TestCase):
    def test_team(self) -> None:
        result = team_mod.make_team().compute()
        self.assertIn(MONA_NAME, result.characters)
        self.assertIn(FISCHL_NAME, result.characters)
        self.assertGreater(result.dps, 0.0)


if __name__ == "__main__":
    unittest.main()
