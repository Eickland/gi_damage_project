"""Проверки Мадам Пин, Очищения и сета «Эмпирейское бытие»."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.artifacts import EMPYREAN
from gi_damage.data.characters.hutao import HUTAO_COMBO_DICT, HUTAO_NAME
from gi_damage.data.characters.ping import (BURST_MV, BURST_MV_C5, PING_COMBO_DICT,
                                            PING_KIT, PING_NAME, SKILL_MV,
                                            SKILL_MV_C3)
from gi_damage.data.characters.xingqiu import XINGQIU_COMBO_DICT
from gi_damage.data.characters.yelan import YELAN_COMBO_DICT
from gi_damage.data.characters.zhongli import ZHONGLI_COMBO_DICT
from gi_damage.data.factions import LIYUE
from gi_damage.data.tags import (BANEWARD, BANEWARD_OFF, CLEANSING,
                                 CLEANSING_OFF, ON)
from gi_damage.visual import standard_rosters as R


def _ping(c: int = 0, **kw) -> Build:
    return Build(character=PING_KIT, constellation=c, **kw)


class PingTest(unittest.TestCase):
    def test_base_stats_and_faction(self) -> None:
        self.assertEqual(PING_KIT.faction, LIYUE)
        self.assertEqual(PING_KIT.element, "hydro")
        self.assertEqual(PING_KIT.weapon_type, "polearm")
        stats = Build(character=PING_KIT).base_stats()
        self.assertEqual(stats.hp, 12368.0)
        self.assertEqual(stats.atk, 359.0)
        self.assertEqual(stats.defense, 811.0)
        self.assertAlmostEqual(stats.crit_value(), 0.984)

    def test_combo_counts(self) -> None:
        def counts(combo):
            sources = PING_COMBO_DICT[combo].sources
            return sum(o.count for s in sources for o in s.occurrences)
        self.assertEqual(counts("eq"), 18.0)       # E + Q + 16 проявлений
        self.assertEqual(counts("eq_liyue3"), 26.0)  # E + Q + 24 проявления

    def test_c3_and_c5(self) -> None:
        c0 = {s.name: s.mv for s in PING_COMBO_DICT["eq"].sources}
        c5 = Build(character=PING_COMBO_DICT["eq"], constellation=5)
        names = {s.name: s.mv for s in c5.all_sources()}
        self.assertAlmostEqual(c0["Sanctifying Strains"], SKILL_MV)
        self.assertAlmostEqual(c0["Threefold Heart-Strings"], BURST_MV)
        self.assertAlmostEqual(names["Sanctifying Strains"], SKILL_MV_C3)
        self.assertAlmostEqual(names["Threefold Heart-Strings"], BURST_MV_C5)

    def test_cleansing_grows_with_c1_c2_c3(self) -> None:
        def value(c: int) -> float:
            ally = Character(name="Союзник", element="pyro", stats={})
            team = Team("тест", [_ping(c), Build(character=ally)])
            return team.stat_resolver().stats(
                PING_NAME, frozenset({CLEANSING})).flat_dmg(CLEANSING)
        r1, r2, r3 = value(1), value(2), value(3)
        self.assertGreater(r2, r1)
        self.assertGreater(r3, r2)

    def test_panorama_caps_at_40(self) -> None:
        team = Team("тест", [_ping(extra_stats={S.FLAT_ATK: 3000})])
        self.assertAlmostEqual(
            team.stat_resolver().stats(PING_NAME, frozenset()).dmg_bonus(),
            0.40)

    def test_empyrean_requires_two_enlightened(self) -> None:
        wearer = Character(name="Носитель", element="geo", faction=LIYUE,
                           enlightened=True, stats={})
        ally = Character(name="Ли Юэ", element="pyro", faction=LIYUE,
                         enlightened=True, stats={})
        other = Character(name="Другой", element="cryo", stats={})
        team = Team("тест", [
            Build(character=wearer, artifacts=(EMPYREAN,)),
            Build(character=ally),
            Build(character=other),
        ])
        stats = team.stat_resolver().stats("Носитель", frozenset())
        self.assertAlmostEqual(stats.dmg_bonus(), 0.30)
        self.assertAlmostEqual(stats.get("dmg_bonus.skill"), 0.25)
        self.assertAlmostEqual(stats.get("dmg_bonus.burst"), 0.25)
        ally_stats = team.stat_resolver().stats("Ли Юэ", frozenset())
        self.assertAlmostEqual(ally_stats.dmg_bonus(), 0.30)
        other_stats = team.stat_resolver().stats("Другой", frozenset())
        self.assertAlmostEqual(other_stats.dmg_bonus(), 0.0)

        only_one = Team("тест", [
            Build(character=wearer, artifacts=(EMPYREAN,)),
            Build(character=other),
        ])
        self.assertAlmostEqual(
            only_one.stat_resolver().stats("Носитель", frozenset()).dmg_bonus(),
            0.0)

    def test_baneward_tag_and_extra_stacks(self) -> None:
        hu_tao = Character(name="Ху Тао", element="pyro", faction=LIYUE,
                           enlightened=True, stats={})
        one = Team("один", [_ping(0)])
        two = Team("два", [_ping(0), Build(character=hu_tao)])
        one_val = one.stat_resolver().stats(
            PING_NAME, frozenset({BANEWARD})).flat_dmg()
        two_val = two.stat_resolver().stats(
            PING_NAME, frozenset({BANEWARD})).flat_dmg()
        self.assertGreater(two_val, one_val)
        self.assertAlmostEqual(
            two.stat_resolver().stats(PING_NAME, frozenset()).get(S.ATK_PCT),
            0.30)

    def test_baneward_adds_eight_untagged_hits(self) -> None:
        hu_tao = Build(character=HUTAO_COMBO_DICT["c1_no_q"])
        hits = [o for s in hu_tao.all_sources() for o in s.occurrences
                if BANEWARD in o.state]
        self.assertEqual(sum(o.count for o in hits), 8.0)

        yelan = Build(character=YELAN_COMBO_DICT["noble_burst"])
        hits = [o for s in yelan.all_sources() for o in s.occurrences
                if BANEWARD_OFF in o.state]
        self.assertEqual(sum(o.count for o in hits), 8.0)

        zhongli = Build(character=ZHONGLI_COMBO_DICT["hold_e"])
        hits = [o for s in zhongli.all_sources() for o in s.occurrences
                if BANEWARD in o.state]
        self.assertEqual(sum(o.count for o in hits), 8.0)

        ping = Build(character=PING_COMBO_DICT["eq_liyue3"])
        hits = [o for s in ping.all_sources() for o in s.occurrences
                if BANEWARD in o.state]
        self.assertEqual(sum(o.count for o in hits), 8.0)

    def test_c4_and_c6(self) -> None:
        build = Build(character=PING_COMBO_DICT["eq"], constellation=6)
        team = Team("тест", [build])
        stats = team.stat_resolver().stats(PING_NAME, frozenset())
        self.assertAlmostEqual(stats.def_ignore(), 0.30)
        self.assertAlmostEqual(stats.crit_dmg(), 1.0)
        self.assertAlmostEqual(stats.crit_value(), 0.984 + 1.0)
        c6 = [s for s in build.all_sources() if s.name == "C6: Удар посоха"]
        self.assertEqual(sum(o.count for s in c6 for o in s.occurrences), 7.0)

    def test_hutao_cleansing_tag(self) -> None:
        build = Build(character=HUTAO_COMBO_DICT["c1_q"])
        ca = next(s for s in build.all_sources() if s.name == "Заряженная атака (Очищение)")
        tagged = sum(o.count for o in ca.occurrences if CLEANSING in o.state)
        self.assertEqual(tagged, 8.0)

    def test_other_party_members_get_eight_hits(self) -> None:
        yelan = Build(character=YELAN_COMBO_DICT["noble_burst"])
        throw = next(s for s in yelan.all_sources()
                     if s.name == "Изысканный бросок (Очищение)")
        self.assertEqual(sum(o.count for o in throw.occurrences
                             if CLEANSING_OFF in o.state), 8.0)

        xingqiu = Build(character=XINGQIU_COMBO_DICT["burst_combo"])
        rain = next(s for s in xingqiu.all_sources()
                    if s.name == "Гухуа: Радужная стойка — Меч дождя (Очищение)")
        self.assertEqual(sum(o.count for o in rain.occurrences
                             if CLEANSING_OFF in o.state), 8.0)

        zhongli = Build(character=ZHONGLI_COMBO_DICT["hold_e"])
        stele = next(s for s in zhongli.all_sources()
                     if s.name == "Каменная стела (Очищение)")
        self.assertEqual(sum(o.count for o in stele.occurrences
                             if CLEANSING in o.state), 8.0)

        ping = Build(character=PING_COMBO_DICT["eq_liyue3"])
        lake = next(s for s in ping.all_sources()
                    if s.name == "Vista: Lake Lotus (Очищение)")
        self.assertEqual(sum(o.count for o in lake.occurrences
                             if CLEANSING in o.state), 8.0)

    def test_rosters_include_ping(self) -> None:
        self.assertIn("Мадам Пин", R.WEAPONS)
        self.assertIn("Мадам Пин", R.ARTIFACTS)
        self.assertIn(EMPYREAN.name, R.UNIQUE_SETS)


if __name__ == "__main__":
    unittest.main()
