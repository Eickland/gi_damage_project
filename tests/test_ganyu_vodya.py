"""Проверки отряда Гань Юй / Цин Пин / Пин / Водяница."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.tags import (BANEWARD_OFF, CLEANSING_OFF,
                                 VODYA_LEAD_ELEM)
from gi_damage.teams.ganyu.ganyu_qingping_ping_vodya import builds as mod


def _tag_count(build, tag: str) -> float:
    return sum(o.count for s in build.all_sources() for o in s.occurrences
               if tag in o.state)


class GanyuVodyaTeamTest(unittest.TestCase):
    def test_stack_counts(self) -> None:
        team = mod.make_team()
        ganyu = team.build("Гань Юй")
        qing = team.build("Цин Пин")
        ping = team.build("Мадам Пин")
        self.assertEqual(_tag_count(ganyu, VODYA_LEAD_ELEM), 25.0)
        self.assertEqual(_tag_count(qing, VODYA_LEAD_ELEM), 10.0)
        self.assertEqual(_tag_count(ping, VODYA_LEAD_ELEM), 10.0)
        self.assertEqual(_tag_count(qing, CLEANSING_OFF), 10.0)
        self.assertEqual(_tag_count(qing, BANEWARD_OFF), 10.0)

    def test_weapon_and_artifact(self) -> None:
        team = mod.make_team()
        ganyu = team.build("Гань Юй")
        self.assertEqual(ganyu.weapon.name, "Мелодия покоя")
        self.assertEqual(ganyu.weapon.refinement, 5)
        self.assertEqual(ganyu.artifacts[0].name, "Заблудший в метели")

    def test_team_compute(self) -> None:
        result = mod.make_team().compute()
        self.assertGreater(result.dps, 0.0)
        self.assertEqual(len(result.characters), 4)


if __name__ == "__main__":
    unittest.main()
