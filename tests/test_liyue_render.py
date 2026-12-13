"""Проверки скрипта рендера отрядов Ли Юэ."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.liyue.render_liyue_teams import discover_liyue_teams


class LiyueDiscoveryTest(unittest.TestCase):
    def test_finds_teams_and_only_liyue_members(self) -> None:
        teams = discover_liyue_teams()
        self.assertGreaterEqual(len(teams), 4)
        for team, names in teams:
            self.assertTrue(names)
            for build in team.builds:
                if build.name in names:
                    self.assertEqual(build.character.faction, "Ли Юэ")


if __name__ == "__main__":
    unittest.main()
