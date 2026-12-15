"""Три отряда Гань Юй с саппортами."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.teams.catalog import builds_module

TEAMS = (
    "ganyu_zhongli_ping_vodya",
    "ganyu_zhongli_ping_qingping",
    "ganyu_escoffier_ping_qingping",
)


class GanyuSupportTeamsTest(unittest.TestCase):
    def test_teams(self) -> None:
        for folder in TEAMS:
            mod = importlib.import_module(builds_module(folder))
            team = next(iter(mod.all_teams().values()))
            result = team.compute()
            self.assertEqual(len(result.characters), 4)
            self.assertGreater(result.dps, 0.0)
            self.assertIn("Гань Юй", result.characters)


if __name__ == "__main__":
    unittest.main()
