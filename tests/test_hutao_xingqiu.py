"""Проверки новых персонажей: Ху Тао и Син Цю."""

from __future__ import annotations

import sys
import unittest
from dataclasses import replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Weapon
from gi_damage.core.sources import elemental, occ
from gi_damage.core.stats import S
from gi_damage.data.characters.hutao import (C0_COST as HUTAO_C0_COST,
                                             HUTAO_KIT, HUTAO_NAME,
                                             RARITY as HUTAO_RARITY,
                                             BURST_LOW_HP_MV,
                                             BLOOD_BLOSSOM_MV)
from gi_damage.data.characters.xingqiu import (C0_COST as XINGQIU_C0_COST,
                                               RAIN_SWORD_NAME,
                                               SKILL_HIT_1_NAME,
                                               SKILL_HIT_2_NAME,
                                               XINGQIU_KIT, XINGQIU_NAME,
                                               RARITY as XINGQIU_RARITY)
from gi_damage.data.factions import LIYUE, resolve_factions
from gi_damage.data.tags import (ENLIGHTENED, ENLIGHTENED_RESONANCE,
                                 FACTION_LIYUE, OFF, ON, PARAMITA)


class HuTaoTest(unittest.TestCase):
    def test_base_and_faction(self) -> None:
        self.assertEqual(HUTAO_KIT.faction, LIYUE)
        self.assertTrue(HUTAO_KIT.enlightened)
        self.assertEqual(HUTAO_KIT.element, "pyro")
        self.assertEqual(HUTAO_KIT.weapon_type, "polearm")
        self.assertEqual(HUTAO_RARITY, 5)
        self.assertEqual(HUTAO_C0_COST, 1)
        stats = Build(character=HUTAO_KIT).base_stats()
        self.assertEqual(stats.hp, 15552.0)
        self.assertEqual(stats.atk, 106.0)
        self.assertEqual(stats.defense, 876.0)
        self.assertAlmostEqual(stats.crit_value(), 0.984)

    def test_e_atk_bonus_is_capped_at_400_base_atk(self) -> None:
        team = Team("Ху Тао", [Build(character=HUTAO_KIT, time=1.0)])
        resolver = team.stat_resolver()
        self.assertAlmostEqual(
            resolver.stats(HUTAO_NAME, frozenset({ON})).get(S.FLAT_ATK), 0.0)
        # 6.26% от 15 552 = 973.5, но предел — 400% от 106 = 424.
        self.assertAlmostEqual(
            resolver.stats(HUTAO_NAME, frozenset({ON, PARAMITA})).get(S.FLAT_ATK),
            424.0)

    def test_e_cap_includes_weapon_base_atk(self) -> None:
        build = Build(character=HUTAO_KIT, weapon=Weapon(name="Тест",
                                                         base_atk=500.0),
                      time=1.0)
        resolver = Team("Ху Тао", [build]).stat_resolver()
        # База с оружием 606 → предел 2424; 6.26% HP = 973.5, значит уже не режется.
        self.assertAlmostEqual(
            resolver.stats(HUTAO_NAME, frozenset({ON, PARAMITA})).get(S.FLAT_ATK),
            0.0626 * 15552.0)

    def test_pyro_passive_and_multipliers(self) -> None:
        team = Team("Ху Тао", [Build(character=HUTAO_KIT, time=1.0)])
        stats = team.stat_resolver().stats(HUTAO_NAME, frozenset({ON}))
        self.assertAlmostEqual(stats.dmg_bonus("pyro"), 0.44)
        self.assertAlmostEqual(BLOOD_BLOSSOM_MV, 1.152)
        self.assertAlmostEqual(BURST_LOW_HP_MV, 6.1744)


class XingqiuTest(unittest.TestCase):
    def test_base_and_faction(self) -> None:
        self.assertEqual(XINGQIU_KIT.faction, LIYUE)
        self.assertFalse(XINGQIU_KIT.enlightened)
        self.assertEqual(XINGQIU_KIT.element, "hydro")
        self.assertEqual(XINGQIU_KIT.weapon_type, "sword")
        self.assertEqual(XINGQIU_RARITY, 4)
        self.assertEqual(XINGQIU_C0_COST, 0)
        stats = Build(character=XINGQIU_KIT).base_stats()
        self.assertEqual(stats.hp, 10222.0)
        self.assertEqual(stats.atk, 202.0 * 1.24)
        self.assertEqual(stats.defense, 758.0)
        self.assertAlmostEqual(stats.crit_value(), 0.6)

    def test_passive_and_constellations(self) -> None:
        team = Team("Син Цю", [Build(character=XINGQIU_KIT, time=1.0)])
        stats = team.stat_resolver().stats(XINGQIU_NAME, frozenset({ON}))
        self.assertAlmostEqual(stats.dmg_bonus("hydro"), 0.20)

        c2 = Team("Син Цю", [Build(character=XINGQIU_KIT, constellation=2,
                                   time=1.0)])
        self.assertAlmostEqual(
            c2.stat_resolver().stats(XINGQIU_NAME, frozenset()).res_reduction("hydro"),
            0.15)

        c4 = Team("Син Цю", [Build(character=XINGQIU_KIT, constellation=4,
                                   time=1.0)])
        self.assertAlmostEqual(
            c4.stat_resolver().stats(XINGQIU_NAME, frozenset({ON})).dmg_bonus(
                "hydro", "skill"),
            0.20 + 0.50)

    def test_c3_and_c5_patch_sources(self) -> None:
        sources = (
            elemental(SKILL_HIT_1_NAME, "atk", 3.024, "hydro", "skill",
                      [occ(1, ON)]),
            elemental(SKILL_HIT_2_NAME, "atk", 3.4416, "hydro", "skill",
                      [occ(1, ON)]),
            elemental(RAIN_SWORD_NAME, "atk", 0.9769, "hydro", "burst",
                      [occ(1, OFF)]),
        )
        character = replace(XINGQIU_KIT, sources=sources)
        c3 = {s.name: s.mv for s in Build(character=character,
                                          constellation=3).all_sources()}
        self.assertAlmostEqual(c3[RAIN_SWORD_NAME], 1.1533)

        c5 = {s.name: s.mv for s in Build(character=character,
                                          constellation=5).all_sources()}
        self.assertAlmostEqual(c5[SKILL_HIT_1_NAME], 3.57)
        self.assertAlmostEqual(c5[SKILL_HIT_2_NAME], 4.063)


class LiyueFactionTest(unittest.TestCase):
    def test_xingqiu_is_liyue_but_not_enlightened(self) -> None:
        state = resolve_factions(
            {"Ху Тао": LIYUE, "Син Цю": LIYUE},
            {"Ху Тао": True, "Син Цю": False},
        )
        self.assertEqual(state.counts, {LIYUE: 2})
        self.assertEqual(state.team_tags, frozenset())
        self.assertEqual(state.labels(), ())
        self.assertIn(ENLIGHTENED, state.member_tags["Ху Тао"])
        self.assertIn(FACTION_LIYUE, state.member_tags["Ху Тао"])
        self.assertEqual(state.member_tags["Син Цю"],
                         frozenset({FACTION_LIYUE}))

    def test_two_enlightened_enable_liyue_resonance(self) -> None:
        state = resolve_factions(
            {"Ху Тао": LIYUE, "Е Лань": LIYUE},
            {"Ху Тао": True, "Е Лань": True},
        )
        self.assertEqual(state.counts, {LIYUE: 2})
        self.assertIn(ENLIGHTENED_RESONANCE, state.team_tags)
        self.assertEqual(state.labels(), ("Ли Юэ — Просветление (2)",))


if __name__ == "__main__":
    unittest.main()
