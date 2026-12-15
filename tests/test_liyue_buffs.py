"""Проверки новых баффов Ли Юэ и вариантов отрядов с Мадам Пин."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.characters.hutao import (CA_LIYUE_MULT, CHARGED_MV,
                                             HUTAO_COMBO_DICT, HUTAO_KIT,
                                             NA_LIYUE_MULT, NA_MV)
from gi_damage.data.characters.ping import PING_NAME
from gi_damage.data.characters.yelan import YELAN_COMBO_DICT, YELAN_KIT, YELAN_NAME
from gi_damage.data.characters.zhongli import ZHONGLI_COMBO_DICT, ZHONGLI_NAME
from gi_damage.data.factions import LIYUE
from gi_damage.data.tags import OFF, ON
from gi_damage.teams.catalog import builds_module

PING_TEAMS = (
    "hutao_ping_zhongli_yelan",
    "hutao_xingqiu_zhongli_ping",
    "hutao_ping_citlali_xingqiu",
    "hutao_yelan_citlali_ping",
    "hutao_ping_xilonen_xingqiu",
    "hutao_yelan_xilonen_ping",
)


class HuTaoBuffsTest(unittest.TestCase):
    def test_pyro_and_lunar_multipliers(self) -> None:
        team = Team("Ху Тао", [Build(character=HUTAO_KIT)])
        stats = team.stat_resolver().stats("Ху Тао", frozenset())
        self.assertAlmostEqual(stats.dmg_bonus("pyro"), 0.44)
        sources = {s.name: s for s in HUTAO_COMBO_DICT["c1_q"].sources}
        self.assertAlmostEqual(sources["N1"].mv, NA_MV[1] * NA_LIYUE_MULT)
        self.assertAlmostEqual(sources["Заряженная атака"].mv,
                               CHARGED_MV * CA_LIYUE_MULT)

    def test_crit_rate_for_enlightened(self) -> None:
        ally = Character(name="Е Лань", element="hydro", faction=LIYUE,
                         enlightened=True, stats={})
        team = Team("Ху Тао", [Build(character=HUTAO_KIT),
                               Build(character=ally)])
        stats = team.stat_resolver().stats("Е Лань", frozenset())
        self.assertAlmostEqual(stats.crit_rate(), 0.06)
        self.assertAlmostEqual(stats.get(S.CRIT_VALUE), 0.12)
        hu_tao = team.stat_resolver().stats("Ху Тао", frozenset())
        self.assertAlmostEqual(hu_tao.crit_rate(), 0.12)

    def test_new_constellations(self) -> None:
        c1 = Build(character=HUTAO_COMBO_DICT["c1_q"], constellation=1)
        c1_sources = {s.name: s for s in c1.all_sources()}
        # C1: стаки Умбры получают только первые 3 заряженные атаки.
        self.assertEqual(sum(o.count for o in
                             c1_sources["C1: Умбра (2 стака)"].occurrences), 3.0)
        self.assertNotIn("C1: Умбра (3 стака)", c1_sources)

        c4 = Build(character=HUTAO_COMBO_DICT["c1_q"], constellation=4)
        c4_sources = {s.name: s for s in c4.all_sources()}
        self.assertAlmostEqual(c4_sources["C4: Взрыв — доп. урон"].mv, 4.5)


class YelanBuffsTest(unittest.TestCase):
    def test_a4_on_and_off_field(self) -> None:
        c0 = Team("Е Лань", [Build(character=YELAN_KIT)])
        self.assertAlmostEqual(
            c0.stat_resolver().stats(YELAN_NAME, frozenset({ON})).dmg_bonus(),
            0.30)
        self.assertAlmostEqual(
            c0.stat_resolver().stats(YELAN_NAME, frozenset({OFF})).dmg_bonus(),
            0.18)
        c2 = Team("Е Лань", [Build(character=YELAN_KIT, constellation=2)])
        self.assertAlmostEqual(
            c2.stat_resolver().stats(YELAN_NAME, frozenset({ON})).dmg_bonus(),
            0.70)
        self.assertAlmostEqual(
            c2.stat_resolver().stats(YELAN_NAME, frozenset({OFF})).dmg_bonus(),
            0.42)

    def test_c1_em_and_barb(self) -> None:
        ally = Character(name="Союзник", element="pyro", stats={})
        team = Team("Е Лань", [Build(character=YELAN_KIT, constellation=1),
                               Build(character=ally)])
        self.assertAlmostEqual(
            team.stat_resolver().stats("Союзник", frozenset()).get(S.BASE_EM),
            80.0)
        sources = {s.name: s for s in YELAN_COMBO_DICT["noble_burst"].sources}
        self.assertAlmostEqual(sources["Exquisite Breakthrough Barb"].mv, 0.128)


class ZhongliBuffsTest(unittest.TestCase):
    def test_empyrean_and_constellations(self) -> None:
        ally = Character(name="Ли Юэ", element="pyro", faction=LIYUE,
                         enlightened=True, stats={})
        build = Build(character=ZHONGLI_COMBO_DICT["hold_e"],
                      constellation=6)
        team = Team("Чжунли", [build, Build(character=ally)])
        stats = team.stat_resolver().stats(ZHONGLI_NAME, frozenset())
        self.assertGreater(stats.res_reduction("pyro"), 0.20)
        sources = {s.name: s for s in build.all_sources()}
        self.assertEqual(sum(o.count for o in
                             sources["Стела: Эмпирея"].occurrences), 10.0)
        self.assertEqual(sum(o.count for o in
                             sources["C6: Гео-удар"].occurrences), 5.0)
        self.assertAlmostEqual(sources["C6: Гео-удар"].mv, 0.59)


class PingVariantsTest(unittest.TestCase):
    def test_zhongli_millelith_when_yelan_has_empyrean(self) -> None:
        for folder in ("hutao_xingqiu_zhongli_nicole",):
            module = importlib.import_module(builds_module(folder))
            result = next(iter(module.all_teams().values())).compute()
            self.assertIn("Эмпирейское бытие",
                          result.setup["Чжунли"].artifacts)

        for folder in ("hutao_xingqiu_zhongli_yelan",
                       "hutao_ping_zhongli_yelan",
                       "hutao_xingqiu_zhongli_ping"):
            module = importlib.import_module(builds_module(folder))
            result = next(iter(module.all_teams().values())).compute()
            self.assertNotIn("Эмпирейское бытие",
                             result.setup["Чжунли"].artifacts)
            self.assertIn("Милеллит",
                          result.setup["Чжунли"].artifacts)

    def test_all_eight_variants(self) -> None:
        for folder in PING_TEAMS:
            module = importlib.import_module(builds_module(folder))
            teams = module.all_teams()
            self.assertEqual(len(teams), 1)
            result = next(iter(teams.values())).compute()
            self.assertIn(PING_NAME, result.characters)
            self.assertEqual(len(result.characters), 4)
            self.assertGreater(result.dps, 0.0)


if __name__ == "__main__":
    unittest.main()
