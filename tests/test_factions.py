"""Проверки механики фракций: счётчики, резонансы и гейтинг эффектов."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.artifacts import NIGHT_SKY, SERENADE
from gi_damage.data.characters.columbina import COLUMBINA_COMBO_DICT
from gi_damage.data.characters.illuga import ILLUGA_COMBO_DICT
from gi_damage.data.characters.lauma import LAUMA_COMBO_DICT
from gi_damage.data.characters.linnea import LINNEA_COMBO_DICT
from gi_damage.data.characters.nefer import NEFER_COMBO_DICT
from gi_damage.data.characters.nicole import NICOLE_COMBO_DICT
from gi_damage.data.characters.sucrose import SUCROSE_COMBO_DICT
from gi_damage.data.characters.zibai import ZIBAI_COMBO_DICT
from gi_damage.data.factions import (LIYUE, NODKRAI, WITCHCRAFT,
                                     resolve_factions)
from gi_damage.data.tags import (ENLIGHTENED, ENLIGHTENED_RESONANCE,
                                 FACTION_NODKRAI, MOON_OMEN, MOONSIGN, ON,
                                 WITCHCRAFT_COVEN)
from gi_damage.data.team_buffs import lunar_outsider_buff
from gi_damage.data.weapons import BLACKMARROW
from gi_damage.teams.zibai.zibai_linnea_columbina_illuga import builds as zibai_team


def _build(name: str, faction: str = "", **kwargs) -> Build:
    """Минимальная сборка без источников урона — только для проверки статов."""
    character = Character(name=name, element="hydro", faction=faction,
                          stats=kwargs.pop("stats", {}))
    return Build(character=character, time=1.0, **kwargs)


class FactionRegistryTest(unittest.TestCase):
    def test_one_nodkrai_gives_nascent_not_omen(self) -> None:
        st = resolve_factions({"А": NODKRAI})
        self.assertEqual(st.counts, {NODKRAI: 1})
        self.assertIn(MOONSIGN, st.team_tags)
        self.assertNotIn(MOON_OMEN, st.team_tags)
        self.assertEqual(st.labels(), ("Нодкрай — Зарождающееся сияние (1)",))

    def test_two_nodkrai_give_omen(self) -> None:
        st = resolve_factions({"А": NODKRAI, "Б": NODKRAI, "В": ""})
        self.assertEqual(st.counts, {NODKRAI: 2})
        # Накопительно: в «Лунном знамении» есть и тег Зарождающегося сияния.
        self.assertIn(MOONSIGN, st.team_tags)
        self.assertIn(MOON_OMEN, st.team_tags)
        self.assertIn("Нодкрай — Лунное знамение (2)", st.labels())

    def test_membership_tags_are_per_character(self) -> None:
        st = resolve_factions({"А": NODKRAI, "Б": NODKRAI, "В": WITCHCRAFT})
        self.assertEqual(st.member_tags["А"], frozenset({FACTION_NODKRAI}))
        self.assertEqual(st.member_tags["Б"], frozenset({FACTION_NODKRAI}))
        self.assertEqual(st.member_tags["В"], frozenset({"faction_witchcraft"}))

    def test_witchcraft_resonance_is_reserved(self) -> None:
        st = resolve_factions({"А": WITCHCRAFT, "Б": WITCHCRAFT})
        self.assertEqual(st.counts, {WITCHCRAFT: 2})
        self.assertIn(WITCHCRAFT_COVEN, st.team_tags)
        self.assertIn("Ведьмовство — Шабаш (2)", st.labels())

    def test_unknown_faction_counts_without_resonance(self) -> None:
        st = resolve_factions({"А": "Неизвестная фракция"})
        self.assertEqual(st.counts, {"Неизвестная фракция": 1})
        self.assertEqual(st.team_tags, frozenset())
        self.assertEqual(st.labels(), ())

    def test_liyue_resonance_counts_enlightened_not_faction(self) -> None:
        members = {"Ху Тао": LIYUE, "Е Лань": LIYUE,
                   "Син Цю": LIYUE, "Ци Ци": LIYUE}
        one = resolve_factions(members, {"Ху Тао": True})
        self.assertEqual(one.counts, {LIYUE: 4})
        self.assertNotIn(ENLIGHTENED_RESONANCE, one.team_tags)
        self.assertNotIn(ENLIGHTENED, one.member_tags["Син Цю"])
        self.assertNotIn(ENLIGHTENED, one.member_tags["Ци Ци"])
        self.assertEqual(one.labels(), ())

        two = resolve_factions(
            members,
            {"Ху Тао": True, "Е Лань": True,
             "Син Цю": False, "Ци Ци": False},
        )
        self.assertEqual(two.counts, {LIYUE: 4})
        self.assertIn(ENLIGHTENED_RESONANCE, two.team_tags)
        self.assertEqual(two.labels(), ("Ли Юэ — Просветление (2)",))


class FactionGatingTest(unittest.TestCase):
    def test_artifact_4p_requires_omen(self) -> None:
        one = Team("один", [_build("А", NODKRAI, artifacts=(NIGHT_SKY,))])
        two = Team("два", [_build("А", NODKRAI, artifacts=(NIGHT_SKY,)),
                           _build("Б", NODKRAI, artifacts=(NIGHT_SKY,))])
        self.assertAlmostEqual(
            one.stat_resolver().stats("А", frozenset()).crit_value(), 0.0)
        self.assertAlmostEqual(
            two.stat_resolver().stats("А", frozenset()).crit_value(), 0.6)

    def test_serenade_4p_requires_omen(self) -> None:
        one = Team("один", [_build("А", NODKRAI, artifacts=(SERENADE,))])
        # Носит его только один персонаж: эффекты Gleaming Moon не складываются.
        two = Team("два", [_build("А", NODKRAI, artifacts=(SERENADE,)),
                           _build("Б", NODKRAI)])
        self.assertAlmostEqual(
            one.stat_resolver().stats("А", frozenset()).em, 0.0)
        self.assertAlmostEqual(
            two.stat_resolver().stats("А", frozenset()).em, 120.0)

    def test_weapon_ascendant_bonus_requires_omen(self) -> None:
        one = Team("один", [_build("А", NODKRAI, weapon=BLACKMARROW.at(5))])
        two = Team("два", [_build("А", NODKRAI, weapon=BLACKMARROW.at(5)),
                           _build("Б", NODKRAI)])
        self.assertAlmostEqual(
            one.stat_resolver().stats("А", frozenset()).lunar_bonus("lunar_bloom"),
            0.24)
        self.assertAlmostEqual(
            two.stat_resolver().stats("А", frozenset()).lunar_bonus("lunar_bloom"),
            0.48)

    def test_moonsign_talent_requires_omen(self) -> None:
        # «Moonsign Benediction» Цзы Бай: +0.7% базового урона LC за 100 ЗЩ.
        zibai = Build(character=ZIBAI_COMBO_DICT["lc_combo"], time=1.0)
        one = Team("один", [zibai])
        two = Team("два", [zibai, _build("Союзник", NODKRAI)])
        self.assertAlmostEqual(
            one.stat_resolver().stats("Цзы Бай", frozenset()).lunar_base_inc(
                "lunar_crystallize"), 0.0)
        self.assertGreater(
            two.stat_resolver().stats("Цзы Бай", frozenset()).lunar_base_inc(
                "lunar_crystallize"), 0.0)

    def test_outsider_lunar_resonance_requires_omen(self) -> None:
        outsider = _build("В", "", stats={S.BASE_HP: 10000.0})
        one = Team("один", [_build("А", NODKRAI), outsider],
                   buffs=(lunar_outsider_buff("В", "hydro"),))
        two = Team("два", [_build("А", NODKRAI), _build("Б", NODKRAI), outsider],
                   buffs=(lunar_outsider_buff("В", "hydro"),))
        self.assertAlmostEqual(
            one.stat_resolver().stats("А", frozenset()).lunar_bonus(), 0.0)
        self.assertAlmostEqual(
            two.stat_resolver().stats("А", frozenset()).lunar_bonus(), 0.06)

    def test_result_reports_factions(self) -> None:
        team = Team("два", [_build("А", NODKRAI), _build("Б", NODKRAI)])
        result = team.compute()
        self.assertEqual(result.factions, {NODKRAI: 2})
        self.assertIn("Нодкрай — Лунное знамение (2)", result.resonances)


class CharacterFactionTest(unittest.TestCase):
    def test_qiqi_is_liyue_but_not_enlightened(self) -> None:
        from gi_damage.data.characters.qiqi import QIQI_KIT
        self.assertEqual(QIQI_KIT.faction, LIYUE)
        self.assertFalse(QIQI_KIT.enlightened)

    def test_nodkrai_members(self) -> None:
        for combo, key in (
            (COLUMBINA_COMBO_DICT, "lc_support"),
            (ILLUGA_COMBO_DICT, "eq"),
            (LINNEA_COMBO_DICT, "super_power"),
            (NEFER_COMBO_DICT, "lb_combo"),
            (LAUMA_COMBO_DICT, "hold_eq"),
            (ZIBAI_COMBO_DICT, "lc_combo"),
        ):
            self.assertEqual(combo[key].faction, NODKRAI)

    def test_witchcraft_members(self) -> None:
        self.assertEqual(SUCROSE_COMBO_DICT["no_burst_combo"].faction, WITCHCRAFT)
        self.assertEqual(NICOLE_COMBO_DICT["support_e"].faction, WITCHCRAFT)

    def test_linnea_a4_only_for_nodkrai_members(self) -> None:
        linnea = Build(character=LINNEA_COMBO_DICT["super_power"], time=1.0)
        ally = _build("Союзник Нодкрая", NODKRAI, stats={S.BASE_DEF: 1000.0})
        outsider = _build("Посторонний", "", stats={S.BASE_DEF: 1000.0})
        team = Team("т", [linnea, ally, outsider])
        resolver = team.stat_resolver()
        member_em = resolver.stats("Союзник Нодкрая", frozenset({ON})).get(S.FLAT_EM)
        outsider_em = resolver.stats("Посторонний", frozenset({ON})).get(S.FLAT_EM)
        self.assertGreater(member_em, 0.0)
        self.assertAlmostEqual(outsider_em, 0.0)


class ExistingTeamRegressionTest(unittest.TestCase):
    def test_zibai_team_has_lunar_omen(self) -> None:
        team = next(iter(zibai_team.all_teams().values()))
        state = team.faction_state()
        self.assertEqual(state.counts[NODKRAI], 4)
        self.assertIn(MOON_OMEN, state.team_tags)
        self.assertIn("Нодкрай — Лунное знамение (4)", state.labels())


if __name__ == "__main__":
    unittest.main()
