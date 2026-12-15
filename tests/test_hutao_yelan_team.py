"""Проверки отряда Ху Тао / Е Лань / Шилонен / Син Цю."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.teams.hutao.hutao_yelan_xilonen_xingqiu import builds as team_mod


class TeamTest(unittest.TestCase):
    def test_two_rotation_team(self) -> None:
        team = team_mod.make_team("тест")
        result = team.compute()
        self.assertAlmostEqual(result.rotation_time, 19.4, places=1)
        self.assertEqual(result.factions, {"Ли Юэ": 3, "Натлан": 1})
        self.assertEqual(result.resonances,
                         ("Ли Юэ — Просветление (2)",))
        self.assertGreater(result.dpr, 0.0)

    def test_yelan_hits_in_team(self) -> None:
        team = team_mod.make_team("тест")
        yelan = team.build("Е Лань")
        sources = {s.name: s for s in yelan.all_sources()}
        self.assertEqual(
            sum(o.count for s in yelan.all_sources()
                if s.name.startswith("Изысканный бросок")
                for o in s.occurrences),
            45.0)
        self.assertEqual(
            sum(o.count for o in sources["Переплетённая нить жизни"].occurrences),
            1.0)


if __name__ == "__main__":
    unittest.main()
