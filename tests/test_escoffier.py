"""Проверки Эскоффье и отряда с Гань Юй."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build
from gi_damage.data.characters.escoffier import (ESCOFFIER_COMBO_DICT,
                                                  ESCOFFIER_KIT,
                                                  ESCOFFIER_NAME)
from gi_damage.data.tags import VODYA_LEAD_ELEM
from gi_damage.teams.ganyu.ganyu_escoffier_ping_vodya import builds as team_mod


class EscoffierTest(unittest.TestCase):
    def test_base(self) -> None:
        self.assertEqual(ESCOFFIER_KIT.element, "cryo")
        self.assertEqual(ESCOFFIER_KIT.weapon_type, "polearm")
        stats = Build(character=ESCOFFIER_KIT).base_stats()
        self.assertEqual(stats.hp, 13348.0)
        self.assertEqual(stats.atk, 347.0)
        self.assertEqual(stats.defense, 732.0)
        self.assertAlmostEqual(stats.crit_value(), 0.984)

    def test_combo(self) -> None:
        sources = {s.name: s for s in
                   ESCOFFIER_COMBO_DICT["e_no_q"].sources}
        self.assertEqual(sum(o.count for o in sources["Frosty Parfait"].occurrences), 20.0)
        self.assertEqual(sum(o.count for o in sources["Surging Blade"].occurrences), 2.0)
        self.assertEqual(sum(o.count for o in sources["E"].occurrences), 1.0)

        c3 = Build(character=ESCOFFIER_COMBO_DICT["e_no_q"], constellation=3)
        parfait = next(s for s in c3.all_sources()
                       if s.name == "Frosty Parfait")
        self.assertAlmostEqual(parfait.mv, 2.55)

    def test_a4_and_c1(self) -> None:
        team = Team("тест", [Build(character=ESCOFFIER_KIT)])
        stats = team.stat_resolver().stats(ESCOFFIER_NAME, frozenset())
        # Один Крио — 5% RES.
        self.assertAlmostEqual(stats.get("res_reduction.cryo"), 0.05)

    def test_team(self) -> None:
        result = team_mod.make_team().compute()
        self.assertGreater(result.dps, 0.0)
        self.assertEqual(len(result.characters), 4)

    def test_vodya_tags_are_applied(self) -> None:
        escoffier = team_mod.make_team().build(ESCOFFIER_NAME)
        tagged = sum(o.count for s in escoffier.all_sources()
                     for o in s.occurrences
                     if VODYA_LEAD_ELEM in o.state)
        self.assertEqual(tagged, 5.0)


if __name__ == "__main__":
    unittest.main()
