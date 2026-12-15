"""Проверки созвездий Ху Тао C1/C2/C3/C5."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team, TeamContext
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.characters.hutao import (BLOOD_BLOSSOM_C2_HP,
                                             BLOOD_BLOSSOM_MV,
                                             BLOOD_BLOSSOM_MV_C3,
                                             BURST_LOW_HP_MV,
                                             BURST_LOW_HP_MV_C5,
                                             HUTAO_COMBO_DICT, HUTAO_KIT,
                                             HUTAO_NAME)
from gi_damage.data.factions import LIYUE
from gi_damage.data.tags import ENLIGHTENED_RESONANCE, ON, PARAMITA
from gi_damage.data.weapons import STAFF_OF_HOMA


def _blood(constellation: int):
    build = Build(character=HUTAO_COMBO_DICT["c1_q"],
                  constellation=constellation)
    return next(s for s in build.all_sources() if s.name == "Кровавый цветок")


def _burst(constellation: int):
    build = Build(character=HUTAO_COMBO_DICT["c1_q"],
                  constellation=constellation)
    return next(s for s in build.all_sources() if s.name == "Взрыв")


class HutaoConstellationsTest(unittest.TestCase):
    def test_c2_adds_hp_scaling_to_blood_blossom(self) -> None:
        self.assertAlmostEqual(_blood(1).mv, BLOOD_BLOSSOM_MV)
        blood = _blood(2)
        self.assertAlmostEqual(blood.mv, BLOOD_BLOSSOM_MV)
        self.assertIn(("hp", BLOOD_BLOSSOM_C2_HP), blood.extra_scaling)

    def test_c3_raises_blood_blossom_and_e_atk(self) -> None:
        self.assertAlmostEqual(_blood(3).mv, BLOOD_BLOSSOM_MV_C3)
        # Для проверки E нужен запас по капу 400% базовой АТК — берём Хому.
        def flat_atk(c: int) -> float:
            build = Build(character=HUTAO_COMBO_DICT["c1_q"],
                          constellation=c, weapon=STAFF_OF_HOMA.at(1))
            return Team("тест", [build]).stat_resolver().stats(
                HUTAO_NAME, frozenset({ON, PARAMITA})).get(S.FLAT_ATK)
        self.assertGreater(flat_atk(3), flat_atk(1))

    def test_c5_raises_burst(self) -> None:
        self.assertAlmostEqual(_burst(1).mv, BURST_LOW_HP_MV)
        self.assertAlmostEqual(_burst(5).mv, BURST_LOW_HP_MV_C5)

    def test_c2_and_c3_combine(self) -> None:
        build = Build(character=HUTAO_COMBO_DICT["c1_q"], constellation=3)
        blood = next(s for s in build.all_sources() if s.name == "Кровавый цветок")
        self.assertAlmostEqual(blood.mv, BLOOD_BLOSSOM_MV_C3)
        self.assertIn(("hp", BLOOD_BLOSSOM_C2_HP), blood.extra_scaling)

    def test_c1_umbra_requires_liyue_resonance(self) -> None:
        def make_team(character, ally_enlightened: bool) -> Team:
            ally = Character(name="Союзник", element="hydro", faction=LIYUE,
                             enlightened=ally_enlightened, stats={})
            return Team("тест", [
                Build(character=character, constellation=1),
                Build(character=ally),
            ])

        for character in (HUTAO_KIT, *HUTAO_COMBO_DICT.values()):
            c1_sources = [
                src for src in Build(
                    character=character, constellation=1).all_sources()
                if src.name.startswith("C1: Умбра")
            ]
            self.assertTrue(c1_sources)

            no_res = make_team(character, False)
            self.assertNotIn(
                ENLIGHTENED_RESONANCE, no_res.faction_state().team_tags)
            no_stats = no_res.stat_resolver().stats(
                HUTAO_NAME, frozenset({ON, PARAMITA}))
            self.assertAlmostEqual(no_stats.dmg_bonus("normal"), 0.0)
            self.assertAlmostEqual(no_stats.dmg_bonus("charged"), 0.0)
            no_ctx = TeamContext(0.0, {}, no_res.stat_resolver())
            for src in c1_sources:
                self.assertAlmostEqual(src.motion_value(no_ctx), 0.0)

            with_res = make_team(character, True)
            self.assertIn(
                ENLIGHTENED_RESONANCE, with_res.faction_state().team_tags)
            with_stats = with_res.stat_resolver().stats(
                HUTAO_NAME, frozenset({ON, PARAMITA}))
            self.assertAlmostEqual(with_stats.dmg_bonus("normal"), 0.33)
            self.assertAlmostEqual(with_stats.dmg_bonus("charged"), 0.33)
            with_ctx = TeamContext(0.0, {}, with_res.stat_resolver())
            for src in c1_sources:
                self.assertGreater(src.motion_value(with_ctx), 0.0)

        outside = make_team(HUTAO_KIT, True).stat_resolver().stats(
            HUTAO_NAME, frozenset({ON}))
        self.assertAlmostEqual(outside.dmg_bonus("normal"), 0.0)
        self.assertAlmostEqual(outside.dmg_bonus("charged"), 0.0)


if __name__ == "__main__":
    unittest.main()
