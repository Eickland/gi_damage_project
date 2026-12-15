"""Новое комбо Ху Тао: 3[N2W N2C] 5N2C + N1."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team, TeamContext
from gi_damage.core.entities import Build, Character
from gi_damage.data.characters.hutao import HUTAO_COMBO_DICT
from gi_damage.data.factions import LIYUE
from gi_damage.data.tags import CLEANSING


class NewComboTest(unittest.TestCase):
    def test_counts(self) -> None:
        build = Build(character=HUTAO_COMBO_DICT["n2w_n2c"],
                      constellation=1)
        sources = build.all_sources()
        n1 = next(s for s in sources if s.name == "N1")
        n2 = next(s for s in sources if s.name == "N2")
        ca = next(s for s in sources if s.name == "Заряженная атака (Очищение)")
        self.assertEqual(sum(o.count for o in n1.occurrences), 23.0)
        self.assertEqual(sum(o.count for o in n2.occurrences), 22.0)
        self.assertEqual(sum(o.count for o in ca.occurrences), 8.0)
        self.assertFalse(any(s.name == "N3" for s in sources))
        self.assertEqual(sum(o.count for o in ca.occurrences
                             if CLEANSING in o.state), 8.0)

    def test_c1_umbra_uses_four_stacks(self) -> None:
        build = Build(character=HUTAO_COMBO_DICT["n2w_n2c"],
                      constellation=1)
        four = next(s for s in build.all_sources()
                    if s.name == "C1: Умбра (4 стака)")
        two = next(s for s in build.all_sources()
                   if s.name == "C1: Умбра (2 стака)")
        self.assertEqual(sum(o.count for o in four.occurrences), 3.0)
        self.assertEqual(sum(o.count for o in two.occurrences), 5.0)
        ally = Character(name="Союзник", element="hydro", faction=LIYUE,
                         enlightened=True, stats={})
        team = Team("тест", [build, Build(character=ally)])
        ctx = TeamContext(0.0, {}, team.stat_resolver())
        self.assertAlmostEqual(four.motion_value(ctx), 5.0)
        self.assertAlmostEqual(two.motion_value(ctx), 0.60)


if __name__ == "__main__":
    unittest.main()
