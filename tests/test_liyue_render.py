"""Проверки скрипта рендера отрядов Ли Юэ."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.liyue.render_liyue_teams import discover_liyue_teams
from scripts.liyue.teams import discover_liyue_folders


class LiyueDiscoveryTest(unittest.TestCase):
    def test_finds_teams_and_only_liyue_members(self) -> None:
        teams = discover_liyue_teams()
        self.assertGreaterEqual(len(teams), 4)
        for team, names in teams:
            self.assertTrue(names)
            self.assertTrue(any(b.character.faction == "Ли Юэ"
                                and b.character.enlightened
                                for b in team.builds))
            for build in team.builds:
                if build.name in names:
                    self.assertEqual(build.character.faction, "Ли Юэ")

    def test_non_enlightened_liyue_only_team_is_not_listed(self) -> None:
        # Ци Ци из Ли Юэ, но не просветлена: отряд, где она единственная
        # представительница Ли Юэ, не относится к набору отрядов Ли Юэ.
        folders = discover_liyue_folders()
        self.assertIn("hutao_nicole_sucrose_xingqiu", folders)
        self.assertNotIn("cryo_mc_qiqi_danika_odette", folders)


if __name__ == "__main__":
    unittest.main()
