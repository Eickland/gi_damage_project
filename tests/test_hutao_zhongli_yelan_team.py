"""Проверки отряда Ху Тао / Син Цю / Чжунли / Е Лань."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.teams.hutao.hutao_xingqiu_zhongli_yelan import builds as team_mod


class TeamTest(unittest.TestCase):
    def test_liyue_team(self) -> None:
        team = team_mod.make_team("тест")
        result = team.compute()
        self.assertAlmostEqual(result.rotation_time, 20.9, places=1)
        self.assertEqual(result.factions, {"Ли Юэ": 4})
        self.assertEqual(result.resonances,
                         ("Ли Юэ — Просветление (3)",))
        self.assertGreater(result.dpr, 0.0)


if __name__ == "__main__":
    unittest.main()
