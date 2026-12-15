"""Проверки Гань Юй и комбо 2+ Крио."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.data.characters.ganyu import (GANYU_COMBO_DICT, GANYU_KIT,
                                              GANYU_NAME)
from gi_damage.data.factions import LIYUE
from gi_damage.data.tags import BLOOM, FROSTFLAKE


class GanyuTest(unittest.TestCase):
    def test_base(self) -> None:
        self.assertEqual(GANYU_KIT.faction, LIYUE)
        self.assertEqual(GANYU_KIT.element, "cryo")
        self.assertEqual(GANYU_KIT.weapon_type, "bow")
        stats = Build(character=GANYU_KIT).base_stats()
        self.assertEqual(stats.hp, 9797.0)
        self.assertEqual(stats.atk, 335.0)
        self.assertEqual(stats.defense, 630.0)
        self.assertAlmostEqual(stats.crit_value(), 0.984)

    def test_combo_counts(self) -> None:
        combo = GANYU_COMBO_DICT["cryo2_c6"]
        counts = {s.name: sum(o.count for o in s.occurrences)
                  for s in combo.sources}
        self.assertEqual(counts["Ice Lotus"], 4.0)
        self.assertEqual(counts["Q"], 19.0)
        self.assertEqual(counts["Frostflake Arrow"], 7.75)
        self.assertEqual(counts["Frostflake Bloom"], 7.75)
        self.assertEqual(counts["Canon Bloom"], 2.0)

        c5 = GANYU_COMBO_DICT["cryo2_c5"]
        counts5 = {s.name: sum(o.count for o in s.occurrences)
                   for s in c5.sources}
        self.assertEqual(counts5["Q"], 18.0)
        self.assertEqual(counts5["Frostflake Arrow"], 6.0)
        self.assertEqual(counts5["Frostflake Bloom"], 6.0)
        self.assertEqual(counts5["Canon Bloom"], 2.0)

    def test_constellations(self) -> None:
        c2 = Build(character=GANYU_KIT, constellation=2)
        ally = Character(name="Цин Пин", element="cryo", faction=LIYUE,
                         enlightened=True, stats={})
        c2team = Team("c2", [c2, Build(character=ally)])
        self.assertAlmostEqual(
            c2team.stat_resolver().stats(GANYU_NAME, frozenset()).get(
                "atk_pct"), 0.50)

        c3 = Build(character=GANYU_COMBO_DICT["cryo2_c6"], constellation=3)
        q = next(s for s in c3.all_sources() if s.name == "Q")
        self.assertAlmostEqual(q.mv, 1.264896 * 1.14)

        c5 = Build(character=GANYU_COMBO_DICT["cryo2_c6"], constellation=5)
        lotus = next(s for s in c5.all_sources() if s.name == "Ice Lotus")
        self.assertAlmostEqual(lotus.mv, 2.376 * 1.14)

        c6 = Build(character=GANYU_COMBO_DICT["cryo2_c6"], constellation=6)
        arrow = next(s for s in c6.all_sources()
                     if s.name == "Frostflake Arrow")
        self.assertAlmostEqual(arrow.occurrences[0].count, 4.0)
        self.assertIn("c6", arrow.occurrences[0].state)
        stats = Team("c6", [c6]).stat_resolver().stats(
            GANYU_NAME, arrow.occurrences[0].state)
        self.assertAlmostEqual(stats.crit_dmg(), 0.60)

    def test_flags_and_great_unity(self) -> None:
        team = Team("тест", [Build(character=GANYU_KIT, constellation=4)])
        stats = team.stat_resolver().stats(
            GANYU_NAME, frozenset({FROSTFLAKE, BLOOM}))
        self.assertAlmostEqual(stats.get("crit_rate"), 0.20)
        self.assertAlmostEqual(stats.dmg_bonus("cryo", BLOOM), 0.32 + 0.60)
        self.assertAlmostEqual(stats.get("res_reduction.cryo"), 0.15)

        burst = team.stat_resolver().stats(GANYU_NAME, frozenset({"burst"}))
        self.assertAlmostEqual(burst.dmg_bonus("cryo", "burst"), 0.32 + 0.20)

        c0 = Team("c0", [Build(character=GANYU_KIT)])
        c0stats = c0.stat_resolver().stats(
            GANYU_NAME, frozenset({FROSTFLAKE, BLOOM}))
        self.assertAlmostEqual(c0stats.dmg_bonus("cryo", BLOOM), 0.0)

        ally = Character(name="Ху Тао", element="pyro", faction=LIYUE,
                         enlightened=True, stats={})
        duo = Team("два", [Build(character=GANYU_KIT),
                           Build(character=ally)])
        stats2 = duo.stat_resolver().stats(GANYU_NAME, frozenset())
        self.assertAlmostEqual(stats2.crit_dmg(), 0.40)


if __name__ == "__main__":
    unittest.main()
