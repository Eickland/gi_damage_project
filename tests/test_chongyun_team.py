"""Проверки отряда Чун Юнь / Водяница / Мадам Пин / Цин Пин."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.tags import NOBLE, VODYA_LEAD_ELEM
from gi_damage.teams.chongyun.chongyun_ping_vodya_qingping import builds as mod


def _tag_count(build, tag: str) -> float:
    return sum(o.count for s in build.all_sources() for o in s.occurrences
               if tag in o.state)


class ChongyunTeamTest(unittest.TestCase):
    def test_tags_are_applied_to_full_c6_rotation(self) -> None:
        chongyun = mod.make_team().build("Чун Юнь")
        self.assertEqual(_tag_count(chongyun, VODYA_LEAD_ELEM), 25.0)
        self.assertEqual(_tag_count(chongyun, NOBLE), 8.0)

    def test_c1_and_c6_sources_are_preserved(self) -> None:
        chongyun = mod.make_team().build("Чун Юнь")
        sources = {s.name: s for s in chongyun.all_sources()}
        self.assertEqual(
            sum(o.count for o in sources["Ice Unleashed"].occurrences), 12.0)
        self.assertEqual(
            sum(o.count for o in sources["Cloud-Parting Star"].occurrences),
            2.0)

    def test_vodya_lead_applies_to_on_field_hits(self) -> None:
        team = mod.make_team()
        chongyun = team.build("Чун Юнь")
        state = next(o.state for s in chongyun.all_sources()
                     for o in s.occurrences
                     if VODYA_LEAD_ELEM in o.state)
        stats = team.stat_resolver().stats("Чун Юнь", state)
        self.assertGreater(stats.flat_dmg("cryo"), 0.0)

    def test_team_compute(self) -> None:
        result = mod.make_team().compute()
        self.assertGreater(result.dps, 0.0)
        self.assertEqual(len(result.characters), 4)


if __name__ == "__main__":
    unittest.main()
