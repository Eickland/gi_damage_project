"""Проверки отряда Ху Тао / Син Цю / Сахароза / Николь."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.entities import Build, Character
from gi_damage.core.engine import Team, TeamContext
from gi_damage.data.characters.hutao import HUTAO_COMBO_DICT, NA_MV
from gi_damage.data.characters.nicole import (ARCANE_PROJECTION,
                                              NICOLE_COMBO_DICT, NICOLE_KIT)
from gi_damage.data.characters.sucrose import (SUCROSE_KIT, HEXEREI_TEAM_DMG,
                                               HEXEREI_WITCH_DMG)
from gi_damage.data.characters.xingqiu import (RAIN_SWORD_NAME,
                                               XINGQIU_COMBO_DICT)
from gi_damage.data.tags import (OFF, SUCROSE_PASSIVE, THEOSIS, VV_PYRO)
from gi_damage.teams.hutao.hutao_nicole_sucrose_xingqiu import builds as team_mod


class XingqiuC6Test(unittest.TestCase):
    def test_c6_increases_rain_swords_by_4_3(self) -> None:
        def count(c: int) -> float:
            build = Build(character=XINGQIU_COMBO_DICT["vv_burst_combo"],
                          constellation=c)
            src = [s for s in build.all_sources()
                   if s.name.startswith(RAIN_SWORD_NAME)]
            return sum(o.count for s in src for o in s.occurrences)

        self.assertAlmostEqual(count(0), 36.0)
        self.assertAlmostEqual(count(6), 48.0)


class NicoleBurstTest(unittest.TestCase):
    def test_burst_sources(self) -> None:
        sources = {s.name: s for s in
                   NICOLE_COMBO_DICT["burst_support"].sources}
        self.assertAlmostEqual(sources[
            "Откровение: Лестница Божественного восхождения"].mv, 5.7024)
        projection = sources["Проекция священного таинства"]
        self.assertAlmostEqual(projection.mv, 1.8)
        self.assertIn(ARCANE_PROJECTION, projection.extra_tags)

    def test_passive_flat_damage_needs_witchcraft_resonance(self) -> None:
        from gi_damage.core.buffs import Buff
        from gi_damage.core.engine import Team
        from gi_damage.core.stats import S
        from gi_damage.data.characters.sucrose import SUCROSE_KIT

        nicole = Build(character=NICOLE_COMBO_DICT["burst_support"])
        ally = Build(character=SUCROSE_KIT)
        with_res = Team("ведьмовство", [nicole, ally])
        flat = with_res.stat_resolver().stats(
            "Николь", frozenset({OFF})).flat_base_dmg(ARCANE_PROJECTION)
        self.assertGreater(flat, 0.0)

        # Без второго Ведьмовства резонанса нет, пассивка не работает.
        no_res = Team("без резонанса", [nicole])
        flat2 = no_res.stat_resolver().stats(
            "Николь", frozenset({OFF})).flat_base_dmg(ARCANE_PROJECTION)
        self.assertAlmostEqual(flat2, 0.0)


class SucroseHexereiTest(unittest.TestCase):
    def test_bonus_requires_witchcraft_resonance(self) -> None:
        ally = Character(name="Союзник", element="cryo", stats={})
        with_res = Team("ведьмовство", [
            Build(character=SUCROSE_KIT),
            Build(character=NICOLE_KIT),
            Build(character=ally),
        ])
        resolver = with_res.stat_resolver()
        self.assertAlmostEqual(
            resolver.stats("Союзник", frozenset()).dmg_bonus(),
            HEXEREI_TEAM_DMG)
        self.assertAlmostEqual(
            resolver.stats("Сахароза", frozenset()).dmg_bonus(),
            HEXEREI_TEAM_DMG + HEXEREI_WITCH_DMG)

        without = Team("без резонанса", [
            Build(character=SUCROSE_KIT),
            Build(character=ally),
        ])
        self.assertAlmostEqual(
            without.stat_resolver().stats("Союзник", frozenset()).dmg_bonus(),
            0.0)


class HuTaoComboTest(unittest.TestCase):
    def test_q_and_no_q_combos(self) -> None:
        q = {s.name: s for s in HUTAO_COMBO_DICT["c1_q"].sources}
        no_q = {s.name: s for s in HUTAO_COMBO_DICT["c1_no_q"].sources}
        self.assertIn("Взрыв", q)
        self.assertNotIn("Взрыв", no_q)
        self.assertAlmostEqual(
            sum(o.count for o in q["N1"].occurrences), 11.0)
        self.assertAlmostEqual(
            sum(o.count for o in no_q["Кровавый цветок"].occurrences), 4.0)


class TeamTest(unittest.TestCase):
    def test_no_liyue_resonance_disables_enlightenment(self) -> None:
        team = team_mod.make_team("тест")
        n1 = next(s for s in team.build("Ху Тао").all_sources()
                  if s.name == "N1")
        self.assertAlmostEqual(n1.mv, NA_MV[1])

    def test_no_liyue_resonance_disables_c1_umbra(self) -> None:
        team = team_mod.make_team("тест")
        ctx = TeamContext(0.0, {}, team.stat_resolver())
        for character in (HUTAO_COMBO_DICT["nicole_sucrose_q"],
                          HUTAO_COMBO_DICT["nicole_sucrose_no_q"]):
            sources = [
                src for src in Build(
                    character=character, constellation=1).all_sources()
                if src.name.startswith("C1: Умбра")
            ]
            self.assertTrue(sources)
            for src in sources:
                self.assertAlmostEqual(src.motion_value(ctx), 0.0)

    def test_team_is_two_rotations(self) -> None:
        team = team_mod.make_team("тест")
        result = team.compute()
        self.assertAlmostEqual(result.rotation_time, 42.33, places=2)
        self.assertEqual(result.factions, {"Ли Юэ": 2, "Ведьмовство": 2})
        self.assertIn("Ведьмовство — Шабаш (2)", result.resonances)
        self.assertGreater(result.dpr, 0.0)

    def test_hutao_buff_windows_follow_sample(self) -> None:
        character_a = HUTAO_COMBO_DICT["nicole_sucrose_q"]
        character_b = HUTAO_COMBO_DICT["nicole_sucrose_no_q"]

        def sources(character):
            return Build(character=character, constellation=1).all_sources()

        def states(character):
            return [o.state for s in sources(character)
                    if not s.name.startswith("C1:")
                    for o in s.occurrences]

        a = states(character_a)
        b = states(character_b)
        # В фазе A Сахароза рассеивает только гидро: VV_PYRO и A1
        # (SUCROSE_PASSIVE) у Ху Тао не работают. В фазе B — работают.
        self.assertFalse(any(VV_PYRO in st for st in a))
        self.assertFalse(any(SUCROSE_PASSIVE in st for st in a))
        self.assertTrue(any(VV_PYRO in st for st in b))
        self.assertTrue(any(SUCROSE_PASSIVE in st for st in b))
        # Theosis включается не с первого удара фазы.
        for hits in (a, b):
            self.assertTrue(any(THEOSIS in st for st in hits))
            self.assertTrue(any(THEOSIS not in st for st in hits))
        # Удары после окончания E в sample физические.
        self.assertEqual(
            {s.name for s in sources(character_a)
             if s.element == "physical"},
            {"N2 (вне E)"},
        )
        self.assertEqual(
            {s.name for s in sources(character_b)
             if s.element == "physical"},
            {"N1 (вне E)", "N2 (вне E)"},
        )
        blood_b = next(s for s in sources(character_b)
                       if s.name == "Кровавый цветок")
        self.assertEqual(
            sum(o.count for o in blood_b.occurrences if OFF in o.state), 2.0)


if __name__ == "__main__":
    unittest.main()
