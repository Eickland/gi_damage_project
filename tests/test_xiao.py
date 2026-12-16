"""Проверки Сяо и отряда Сяо / Мадам Пин / Фарузан / Сянь Юнь."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.characters.xiao import (XIAO_COMBO_DICT, XIAO_NAME,
                                            XIAO_ROTATION_TIMES)
from gi_damage.data.tags import NOBLE, PLUNGE
from gi_damage.teams import catalog
from gi_damage.teams.xiao.xiao_ping_faruzan_xianyun import builds as team_mod


class XiaoTest(unittest.TestCase):
    def test_combo_counts(self) -> None:
        sources = XIAO_COMBO_DICT["2e_10p_accord"].sources
        counts = {s.name: sum(o.count for o in s.occurrences)
                  for s in sources}
        self.assertEqual(counts["Lemniscatic"], 2.0)
        self.assertEqual(counts["Whirlwind Plunge"], 10.0)
        self.assertEqual(counts["Whirlwind Plunge collision"], 10.0)
        self.assertEqual(counts["Feathered Fight"], 3.0)
        self.assertAlmostEqual(team_mod.XIAO_TIME, 13.7)
        self.assertEqual(XIAO_ROTATION_TIMES["2e_10p_accord"], team_mod.XIAO_TIME)

    def test_team(self) -> None:
        entry = next(e for e in catalog.all_entries()
                     if e.slug == "xiao_ping_faruzan_xianyun")
        self.assertEqual(entry.dd_folder, "xiao")
        self.assertIn(entry.slug, catalog.liyue_slugs())
        team = team_mod.make_team()
        self.assertEqual(team.dd_name(), XIAO_NAME)
        result = team.compute()
        self.assertGreater(result.dps, 0.0)
        self.assertEqual(result.rotation_time, 21.5)

    def test_plunge_buffs(self) -> None:
        team = team_mod.make_team()
        xiao = team.build(XIAO_NAME)
        plunges = [s for s in xiao.all_sources() if s.kind == "plunge"]
        self.assertTrue(plunges)
        for source in plunges:
            for occurrence in source.occurrences:
                self.assertIn(PLUNGE, occurrence.state)
        for source in xiao.all_sources():
            for occurrence in source.occurrences:
                self.assertIn(NOBLE, occurrence.state)
        stats = team.stat_resolver().stats(XIAO_NAME, frozenset({PLUNGE}))
        self.assertGreater(stats.flat_dmg(PLUNGE), 0.0)
        self.assertAlmostEqual(stats.get("crit_rate.plunge"), 0.10)


if __name__ == "__main__":
    unittest.main()
