"""Проверки Сянь Юнь и падающего комбо Ху Тао."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.entities import Build
from gi_damage.core.stats import S
from gi_damage.data.characters.hutao import HUTAO_COMBO_DICT, HUTAO_NAME
from gi_damage.data.characters.xianyun import (XIANYUN_COMBO_DICT,
                                               XIANYUN_KIT, XIANYUN_NAME)
from gi_damage.data.tags import PLUNGE
from gi_damage.teams.hutao.hutao_xianyun_yelan_ping import builds as team_mod


class XianyunTest(unittest.TestCase):
    def test_base(self) -> None:
        self.assertEqual(XIANYUN_KIT.faction, "Ли Юэ")
        self.assertEqual(XIANYUN_KIT.element, "anemo")
        self.assertEqual(XIANYUN_KIT.weapon_type, "catalyst")
        stats = Build(character=XIANYUN_KIT).base_stats()
        self.assertEqual(stats.hp, 10409.0)
        self.assertAlmostEqual(stats.atk, 335.0 * 1.288)
        self.assertEqual(stats.defense, 573.0)

    def test_combo_counts(self) -> None:
        combo = XIANYUN_COMBO_DICT["support"]
        counts = {s.name: sum(o.count for o in s.occurrences)
                  for s in combo.sources}
        self.assertEqual(counts["E"], 1.0)
        self.assertEqual(counts["Driftcloud Wave"], 1.0)
        self.assertEqual(counts["Q"], 1.0)
        self.assertEqual(counts["Starwicker"], 6.0)

    def test_plunge_buff(self) -> None:
        team = team_mod.make_team()
        plunge = next(s for s in team.build(HUTAO_NAME).all_sources()
                      if s.name == "High Plunge")
        state = plunge.occurrences[0].state
        self.assertIn(PLUNGE, state)
        stats = team.stat_resolver().stats(HUTAO_NAME, state)
        self.assertGreater(stats.flat_dmg(PLUNGE), 0.0)
        self.assertAlmostEqual(stats.get("crit_rate.plunge"), 0.10)

    def test_team_computes(self) -> None:
        result = team_mod.make_team().compute()
        self.assertGreater(result.dps, 0.0)
        self.assertIn(XIANYUN_NAME, result.characters)


if __name__ == "__main__":
    unittest.main()
