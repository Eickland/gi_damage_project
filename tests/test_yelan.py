"""Проверки Е Лань."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.characters.yelan import (BURST_MV, BURST_MV_C3,
                                             SKILL_MV, SKILL_MV_C5,
                                             THROW_MV, THROW_MV_C3,
                                             YELAN_COMBO_DICT, YELAN_KIT,
                                             YELAN_NAME)
from gi_damage.data.factions import LIYUE
from gi_damage.data.tags import NOBLE, OFF, ON


class YelanTest(unittest.TestCase):
    def test_base_stats_and_faction(self) -> None:
        self.assertEqual(YELAN_KIT.faction, LIYUE)
        self.assertEqual(YELAN_KIT.element, "hydro")
        self.assertEqual(YELAN_KIT.weapon_type, "bow")
        stats = Build(character=YELAN_KIT).base_stats()
        self.assertEqual(stats.hp, 14450.0)
        self.assertEqual(stats.atk, 244.0)
        self.assertEqual(stats.defense, 548.0)
        self.assertAlmostEqual(stats.crit_value(), 0.984)

    def test_hp_bonus_by_unique_elements(self) -> None:
        def hp_pct(*elements: str) -> float:
            builds = [Build(character=YELAN_KIT)]
            builds += [Build(character=Character(name=f"Союзник {i}",
                                                 element=el, stats={}))
                       for i, el in enumerate(elements)]
            return Team("Е Лань", builds).stat_resolver().stats(
                YELAN_NAME, frozenset()).get(S.HP_PCT)

        self.assertAlmostEqual(hp_pct("pyro", "cryo", "anemo"), 0.30)
        self.assertAlmostEqual(hp_pct("pyro", "pyro", "pyro"), 0.12)
        self.assertAlmostEqual(hp_pct(), 0.06)

    def test_skill_and_burst_sources(self) -> None:
        sources = {s.name: s for s in
                   YELAN_COMBO_DICT["burst_wave"].sources}
        self.assertAlmostEqual(sources["Переплетённая нить жизни"].mv, SKILL_MV)
        self.assertAlmostEqual(sources["Изысканные игральные кости"].mv, BURST_MV)
        self.assertAlmostEqual(sources["Изысканный бросок"].mv, THROW_MV)
        self.assertEqual(sum(o.count for o in
                             sources["Изысканный бросок"].occurrences), 3.0)

    def test_constellations(self) -> None:
        def mv(c: int, name: str) -> float:
            build = Build(character=YELAN_COMBO_DICT["burst_wave"],
                          constellation=c)
            return next(s.mv for s in build.all_sources() if s.name == name)

        self.assertAlmostEqual(mv(3, "Изысканные игральные кости"), BURST_MV_C3)
        self.assertAlmostEqual(mv(3, "Изысканный бросок"), THROW_MV_C3)
        self.assertAlmostEqual(mv(5, "Переплетённая нить жизни"), SKILL_MV_C5)

        c1 = Build(character=YELAN_COMBO_DICT["burst_wave"], constellation=1)
        skill = next(s for s in c1.all_sources()
                     if s.name == "Переплетённая нить жизни")
        self.assertEqual(sum(o.count for o in skill.occurrences), 2.0)

        c2 = Build(character=YELAN_COMBO_DICT["burst_wave"], constellation=2)
        arrow = next(s for s in c2.all_sources()
                     if s.name == "C2: Водяная стрела")
        self.assertAlmostEqual(arrow.mv, 0.14)
        self.assertEqual(sum(o.count for o in arrow.occurrences), 3.0)

    def test_a4_buffs_on_field_damage(self) -> None:
        ally = Character(name="Союзник", element="cryo", stats={})
        team = Team("Е Лань", [
            Build(character=YELAN_KIT),
            Build(character=ally),
        ])
        resolver = team.stat_resolver()
        self.assertAlmostEqual(
            resolver.stats("Союзник", frozenset({ON})).dmg_bonus(), 0.30)
        self.assertAlmostEqual(
            resolver.stats("Союзник", frozenset({OFF})).dmg_bonus(), 0.18)

    def test_noble_combo_covers_60_percent(self) -> None:
        sources = [s for s in YELAN_COMBO_DICT["noble_burst"].sources
                   if s.name != "Exquisite Breakthrough Barb"]
        total = sum(o.count for s in sources for o in s.occurrences)
        noble = sum(o.count for s in sources for o in s.occurrences
                    if NOBLE in o.state)
        self.assertAlmostEqual(noble / total, 0.60)
        self.assertIn("Exquisite Breakthrough Barb",
                      {s.name for s in YELAN_COMBO_DICT["noble_burst"].sources})

    def test_c6_five_breakthrough_barbs(self) -> None:
        c0 = Build(character=YELAN_COMBO_DICT["noble_burst"])
        self.assertFalse(any(s.name == "C6: Breakthrough Barb"
                             for s in c0.all_sources()))
        c6 = Build(character=YELAN_COMBO_DICT["c6_burst"], constellation=6)
        barb = next(s for s in c6.all_sources()
                    if s.name == "C6: Breakthrough Barb")
        self.assertEqual(sum(o.count for o in barb.occurrences), 5.0)
        self.assertAlmostEqual(barb.mv, 0.128 * 1.56)
        self.assertEqual(barb.kind, "charged")

        off_field = Build(character=YELAN_COMBO_DICT["noble_burst"],
                          constellation=6)
        self.assertFalse(any(s.name == "C6: Breakthrough Barb"
                             for s in off_field.all_sources()))

    def test_c4_team_hp(self) -> None:
        ally = Character(name="Союзник", element="pyro", stats={})
        team = Team("Е Лань", [
            Build(character=YELAN_COMBO_DICT["burst_wave"], constellation=4),
            Build(character=ally),
        ])
        self.assertAlmostEqual(
            team.stat_resolver().stats("Союзник", frozenset()).get(S.HP_PCT),
            0.10)


if __name__ == "__main__":
    unittest.main()
