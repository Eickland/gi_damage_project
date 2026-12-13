"""Проверки оружия «Баллада фьордов» и сета «Дар небес»."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.artifacts import CELESTIAL_GIFT
from gi_damage.data.characters.nicole import NICOLE_KIT
from gi_damage.data.characters.sucrose import (HEXEREI_TEAM_DMG,
                                               SUCROSE_KIT)
from gi_damage.data.tags import OFF, ON
from gi_damage.data.weapons import BALLAD_OF_THE_FJORDS


def _char(name: str, element: str) -> Character:
    return Character(name=name, element=element, stats={})


class BalladOfTheFjordsTest(unittest.TestCase):
    def test_base_stats(self) -> None:
        self.assertEqual(BALLAD_OF_THE_FJORDS.base_atk, 510.0)
        self.assertAlmostEqual(
            BALLAD_OF_THE_FJORDS.at(1).resolved_stats()[S.CRIT_VALUE], 0.552)

    def test_em_bonus_needs_three_elements(self) -> None:
        build = Build(character=_char("Носитель", "pyro"),
                      weapon=BALLAD_OF_THE_FJORDS.at(1))
        three = Team("три стихии", [
            build,
            Build(character=_char("Б", "hydro")),
            Build(character=_char("В", "cryo")),
            Build(character=_char("Г", "cryo")),
        ])
        self.assertAlmostEqual(
            three.stat_resolver().stats("Носитель", frozenset()).em, 120.0)

        two = Team("две стихии", [
            build,
            Build(character=_char("Б", "pyro")),
            Build(character=_char("В", "hydro")),
        ])
        self.assertAlmostEqual(
            two.stat_resolver().stats("Носитель", frozenset()).em, 0.0)

    def test_refinement_values(self) -> None:
        for refinement, expected in ((1, 120.0), (5, 240.0)):
            team = Team("три стихии", [
                Build(character=_char("Носитель", "pyro"),
                      weapon=BALLAD_OF_THE_FJORDS.at(refinement)),
                Build(character=_char("Б", "hydro")),
                Build(character=_char("В", "cryo")),
            ])
            self.assertAlmostEqual(
                team.stat_resolver().stats("Носитель", frozenset()).em, expected)


class HeavenlyGiftTest(unittest.TestCase):
    def _team(self, artifact_holder, *others) -> Team:
        return Team("тест", [
            Build(character=artifact_holder, artifacts=(CELESTIAL_GIFT,)),
            *[Build(character=c) for c in others],
        ])

    def test_20_percent_for_witchcraft_wearer(self) -> None:
        ally = _char("Союзник", "cryo")
        team = self._team(SUCROSE_KIT, ally)
        stats = team.stat_resolver().stats("Союзник", frozenset({OFF}))
        self.assertAlmostEqual(stats.dmg_bonus("anemo"), 0.20)
        self.assertAlmostEqual(stats.dmg_bonus("cryo"), 0.0)

    def test_40_percent_with_witchcraft_resonance(self) -> None:
        ally = _char("Союзник", "cryo")
        team = self._team(SUCROSE_KIT, NICOLE_KIT, ally)
        resolver = team.stat_resolver()
        off = resolver.stats("Союзник", frozenset({OFF}))
        # Элемент носителя (анемо) — 40% всему отряду + пассивка Сахарозы.
        self.assertAlmostEqual(off.dmg_bonus("anemo"),
                               0.40 + HEXEREI_TEAM_DMG)
        # Элемент активного персонажа — общий бонус урона ударам на поле.
        on = resolver.stats("Союзник", frozenset({ON}))
        self.assertAlmostEqual(on.dmg_bonus(),
                               0.40 + HEXEREI_TEAM_DMG)

    def test_same_element_bonuses_do_not_stack(self) -> None:
        # Активный персонаж той же стихии, что и носитель: 40%, а не 80%.
        same = _char("Анемо-союзник", "anemo")
        team = self._team(SUCROSE_KIT, NICOLE_KIT, same)
        stats = team.stat_resolver().stats("Анемо-союзник", frozenset({ON}))
        self.assertAlmostEqual(stats.dmg_bonus("anemo"),
                               0.40 + HEXEREI_TEAM_DMG)
        self.assertAlmostEqual(stats.dmg_bonus(), HEXEREI_TEAM_DMG)

    def test_non_witchcraft_wearer_gives_nothing(self) -> None:
        ally = _char("Союзник", "cryo")
        holder = _char("Не ведьма", "pyro")
        team = self._team(holder, SUCROSE_KIT, NICOLE_KIT, ally)
        off = team.stat_resolver().stats("Союзник", frozenset({OFF}))
        self.assertAlmostEqual(off.dmg_bonus("pyro"), HEXEREI_TEAM_DMG)
        self.assertAlmostEqual(off.dmg_bonus(), HEXEREI_TEAM_DMG)


if __name__ == "__main__":
    unittest.main()
