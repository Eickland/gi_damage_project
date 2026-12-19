"""Lead Vocal Водяницы должен работать на активных ударах в обычных отрядах."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.tags import VODYA_LEAD_ELEM
from gi_damage.teams.catalog import builds_module

TEAMS = (
    ("ganyu_escoffier_ping_vodya", "Гань Юй"),
    ("ganyu_qingping_ping_vodya", "Гань Юй"),
    ("ganyu_shenhe_ping_vodya", "Гань Юй"),
    ("ganyu_zhongli_ping_vodya", "Гань Юй"),
    ("chongyun_ping_vodya_qingping", "Чун Юнь"),
)


class VodyaLeadVocalTest(unittest.TestCase):
    def test_flat_damage_is_active_on_tagged_main_dps_hits(self) -> None:
        for folder, character in TEAMS:
            with self.subTest(team=folder):
                mod = importlib.import_module(builds_module(folder))
                team = next(iter(mod.all_teams().values()))
                build = team.build(character)
                state = next(o.state for s in build.all_sources()
                             for o in s.occurrences
                             if VODYA_LEAD_ELEM in o.state)
                stats = team.stat_resolver().stats(character, state)
                self.assertGreater(stats.flat_dmg(build.element), 0.0)

    def test_pocket_dps_share_ten_stacks_per_team(self) -> None:
        for folder, main_dps in TEAMS:
            with self.subTest(team=folder):
                mod = importlib.import_module(builds_module(folder))
                team = next(iter(mod.all_teams().values()))
                pocket_tags = sum(
                    o.count
                    for build in team.builds if build.name != main_dps
                    for source in build.all_sources()
                    for o in source.occurrences
                    if VODYA_LEAD_ELEM in o.state
                )
                self.assertEqual(pocket_tags, 10.0)


if __name__ == "__main__":
    unittest.main()
