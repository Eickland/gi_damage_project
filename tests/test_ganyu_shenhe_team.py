"""Проверки отряда Гань Юй / Шэнь Хэ / Пин / Водяница."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.tags import SHENHE_Q, SHENHE_QUILL
from gi_damage.teams.ganyu.ganyu_shenhe_ping_vodya import builds as mod


def _count(build, tag):
    return sum(o.count for s in build.all_sources() for o in s.occurrences
               if tag in o.state)


class ShenheTeamTest(unittest.TestCase):
    def test_c0_partial_tags(self) -> None:
        team = mod.make_team()
        ganyu = team.build("Гань Юй")
        ping = team.build("Мадам Пин")
        self.assertGreater(_count(ganyu, SHENHE_Q), 0)
        self.assertGreater(_count(ping, SHENHE_Q), 0)
        self.assertLess(_count(ganyu, SHENHE_Q),
                        sum(o.count for s in ganyu.all_sources()
                            for o in s.occurrences))

    def test_c2_all_tags(self) -> None:
        team = mod.make_team(shenhe_c=2)
        ganyu = team.build("Гань Юй")
        total = sum(o.count for s in ganyu.all_sources()
                    for o in s.occurrences)
        self.assertAlmostEqual(_count(ganyu, SHENHE_Q), total)

    def test_c1_quill_charges_and_c6(self) -> None:
        c1 = mod.make_team(shenhe_c=1).build("Гань Юй")
        self.assertEqual(_count(c1, SHENHE_QUILL), 10.0)
        c6 = mod.make_team(shenhe_c=6).build("Гань Юй")
        self.assertGreater(_count(c6, SHENHE_QUILL),
                           _count(c1, SHENHE_QUILL))

    def test_team(self) -> None:
        result = mod.make_team().compute()
        self.assertAlmostEqual(result.rotation_time, 20.6, places=1)
        self.assertGreater(result.dps, 0.0)


if __name__ == "__main__":
    unittest.main()
