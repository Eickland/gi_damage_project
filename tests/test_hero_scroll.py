"""Проверки фракции Натлан и сета «Свиток героя»."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.data.artifacts import HERO_SCROLL
from gi_damage.data.characters.xilonen import XILONEN_KIT
from gi_damage.data.factions import NATLAN, resolve_factions


def _char(name: str, element: str, faction: str = "") -> Character:
    return Character(name=name, element=element, faction=faction, stats={})


def _team(holder: Character, *others: Character, times=None) -> Team:
    times = times or {}
    builds = [Build(character=holder, artifacts=(HERO_SCROLL,),
                    time=times.get(holder.name, 1.0))]
    builds += [Build(character=c, time=times.get(c.name, 1.0)) for c in others]
    return Team("тест", builds)


class NatlanFactionTest(unittest.TestCase):
    def test_xilonen_is_natlan(self) -> None:
        self.assertEqual(XILONEN_KIT.faction, NATLAN)
        state = resolve_factions({XILONEN_KIT.name: XILONEN_KIT.faction})
        self.assertEqual(state.counts, {NATLAN: 1})
        self.assertEqual(state.labels(), ())


class HeroScrollTest(unittest.TestCase):
    def test_owner_and_majority_elements(self) -> None:
        owner = _char("Носитель", "geo")
        team = _team(owner,
                     _char("Пиро 1", "pyro"), _char("Пиро 2", "pyro"),
                     _char("Гидро", "hydro"))
        resolver = team.stat_resolver()
        self.assertAlmostEqual(resolver.stats("Носитель", frozenset()).dmg_bonus("geo"), 0.12)
        self.assertAlmostEqual(resolver.stats("Носитель", frozenset()).dmg_bonus("pyro"), 0.12)
        self.assertAlmostEqual(resolver.stats("Носитель", frozenset()).dmg_bonus("hydro"), 0.0)

    def test_same_element_does_not_stack(self) -> None:
        owner = _char("Пиро-носитель", "pyro")
        team = _team(owner, _char("Пиро", "pyro"), _char("Гидро", "hydro"))
        self.assertAlmostEqual(
            team.stat_resolver().stats("Пиро-носитель", frozenset()).dmg_bonus("pyro"),
            0.12)

    def test_natlan_wearer_gets_40(self) -> None:
        team = _team(XILONEN_KIT,
                     _char("Пиро 1", "pyro"), _char("Пиро 2", "pyro"),
                     _char("Гидро", "hydro"))
        stats = team.stat_resolver().stats(XILONEN_KIT.name, frozenset())
        self.assertAlmostEqual(stats.dmg_bonus("geo"), 0.40)
        self.assertAlmostEqual(stats.dmg_bonus("pyro"), 0.40)

    def test_tie_uses_dd_element_by_field_time(self) -> None:
        owner = _char("Носитель", "geo")
        pyro = _char("Пиро-ДД", "pyro")
        team = _team(owner, pyro, _char("Гидро", "hydro"),
                     _char("Крио", "cryo"),
                     times={"Носитель": 1.0, "Пиро-ДД": 5.0})
        resolver = team.stat_resolver()
        self.assertAlmostEqual(resolver.stats("Носитель", frozenset()).dmg_bonus("geo"), 0.12)
        self.assertAlmostEqual(resolver.stats("Носитель", frozenset()).dmg_bonus("pyro"), 0.12)
        self.assertAlmostEqual(resolver.stats("Носитель", frozenset()).dmg_bonus("hydro"), 0.0)


if __name__ == "__main__":
    unittest.main()
