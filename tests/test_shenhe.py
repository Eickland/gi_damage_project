"""Проверки Шэнь Хэ."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.data.characters.shenhe import (SHENHE_COMBO_DICT, SHENHE_KIT,
                                               SHENHE_NAME)
from gi_damage.data.factions import LIYUE
from gi_damage.data.tags import SHENHE_QUILL


class ShenheTest(unittest.TestCase):
    def test_base(self) -> None:
        self.assertEqual(SHENHE_KIT.faction, LIYUE)
        self.assertEqual(SHENHE_KIT.element, "cryo")
        self.assertEqual(SHENHE_KIT.weapon_type, "polearm")
        stats = Build(character=SHENHE_KIT).base_stats()
        self.assertEqual(stats.hp, 12993.0)
        self.assertAlmostEqual(stats.atk, 304.0 * 1.288)
        self.assertEqual(stats.defense, 830.0)

    def test_combo(self) -> None:
        sources = {s.name: s for s in SHENHE_COMBO_DICT["support"].sources}
        self.assertEqual(sum(o.count for o in sources["Q (periodic)"].occurrences), 12.0)
        self.assertEqual(sum(o.count for o in sources["E (tap)"].occurrences), 1.0)

    def test_quill_and_atk(self) -> None:
        ally = Character(name="Гань Юй", element="cryo", faction=LIYUE,
                         enlightened=True, stats={})
        team = Team("тест", [Build(character=SHENHE_KIT),
                             Build(character=ally)])
        st = team.stat_resolver().stats(
            SHENHE_NAME, frozenset({"on_field", SHENHE_QUILL}))
        self.assertAlmostEqual(st.get("atk_pct"), 0.288 + 0.30)
        self.assertGreater(st.flat_dmg("cryo"), 0.0)


if __name__ == "__main__":
    unittest.main()
