"""Проверки Чжунли и отряда Ху Тао / Син Цю / Чжунли / Николь."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build
from gi_damage.core.stats import S
from gi_damage.data.characters.zhongli import (DOMINANCE_OF_EARTH_HP,
                                               EMPYREAN_STELE_HP, HOLD_E_MV,
                                               STELE_MV, ZHONGLI_COMBO_DICT,
                                               ZHONGLI_KIT, ZHONGLI_NAME)
from gi_damage.data.factions import LIYUE
from gi_damage.data.tags import NOBLE
from gi_damage.teams.hutao.hutao_xingqiu_zhongli_nicole import builds as team_mod


class ZhongliTest(unittest.TestCase):
    def test_base_stats_and_faction(self) -> None:
        self.assertEqual(ZHONGLI_KIT.faction, LIYUE)
        stats = Build(character=ZHONGLI_KIT).base_stats()
        self.assertEqual(stats.hp, 14695.0)
        self.assertEqual(stats.atk, 251.0)
        self.assertEqual(stats.defense, 738.0)
        self.assertAlmostEqual(stats.dmg_bonus("geo"), 0.288)

    def test_skill_combo_and_hp_scaling(self) -> None:
        sources = {s.name: s for s in
                   ZHONGLI_COMBO_DICT["hold_e"].sources}
        hold = sources["Долгое нажатие E"]
        self.assertAlmostEqual(hold.mv, HOLD_E_MV)
        self.assertEqual(dict(hold.extra_scaling)["hp"], DOMINANCE_OF_EARTH_HP)

        stele = [s for s in ZHONGLI_COMBO_DICT["hold_e"].sources
                 if s.name.startswith("Каменная стела")]
        self.assertTrue(all(s.mv == STELE_MV for s in stele))
        self.assertEqual(sum(o.count for s in stele for o in s.occurrences),
                         10.0)
        self.assertEqual(
            sum(o.count for s in stele for o in s.occurrences
                if NOBLE in o.state), 6.0)

        c1 = Build(character=ZHONGLI_COMBO_DICT["hold_e"], constellation=1)
        empyrean = next(s for s in c1.all_sources()
                        if s.name == "Стела: Эмпирея")
        self.assertAlmostEqual(empyrean.mv, EMPYREAN_STELE_HP * 1.3)

    def test_resistance_shred(self) -> None:
        team = Team("Чжунли", [Build(character=ZHONGLI_KIT)])
        stats = team.stat_resolver().stats(ZHONGLI_NAME, frozenset())
        self.assertAlmostEqual(stats.res_reduction("pyro"), 0.20)
        self.assertAlmostEqual(stats.res_reduction("hydro"), 0.20)

    def test_two_rotation_team(self) -> None:
        team = next(iter(team_mod.all_teams().values()))
        result = team.compute()
        self.assertAlmostEqual(result.rotation_time, 43.6, places=1)
        self.assertEqual(result.factions, {"Ли Юэ": 3, "Ведьмовство": 1})
        self.assertEqual(result.resonances,
                         ("Ли Юэ — Просветление (2)",))
        self.assertGreater(result.dpr, 0.0)


if __name__ == "__main__":
    unittest.main()
