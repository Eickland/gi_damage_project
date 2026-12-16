"""Проверки ДД-комбо Анастасии."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.characters.anastasia import (
    ANASTASIA_COMBO_DICT,
    DD_COMBO_TEXT_14_6,
    DD_TIME_14_6,
)
from gi_damage.teams import catalog


class AnastasiaDdComboTest(unittest.TestCase):
    def setUp(self) -> None:
        combo = ANASTASIA_COMBO_DICT["dd_sc_14_6"]
        self.sources = {source.name: source for source in combo.sources}

    def _count(self, name: str) -> float:
        return sum(o.count for o in self.sources[name].occurrences)

    def test_combo_structure(self) -> None:
        self.assertEqual(
            DD_COMBO_TEXT_14_6,
            "hE N3 Q N3d N3d N3sE N3sE n3Se N1",
        )
        self.assertAlmostEqual(DD_TIME_14_6, 14.6)
        self.assertEqual(
            self._count("Навык удержанием — начальный урон"), 1)
        self.assertEqual(
            self._count("Взрыв «The Evernight Yields to Dawn» (SC)"), 1)
        self.assertEqual(self._count("Копьё 1-й удар — крио"), 7)
        self.assertEqual(self._count("Копьё 2-й удар — крио"), 12)
        self.assertEqual(self._count("Копьё 3-й удар — крио"), 6)
        self.assertNotIn("Копьё 4-й удар — крио", self.sources)
        self.assertNotIn("Копьё 5-й удар — крио", self.sources)
        self.assertEqual(self._count("Копьё 1-й удар — SC"), 7)
        self.assertEqual(self._count("Копьё 2-й удар — SC"), 6)
        self.assertEqual(self._count("Копьё 3-й удар — SC"), 6)
        self.assertEqual(self._count("Annihilation 1 — крио"), 5)
        for stage in range(1, 4):
            self.assertEqual(
                self._count(f"Annihilation {stage} — SC"), 1)

    def test_all_dd_teams_use_new_combo(self) -> None:
        checked = 0
        for entry in catalog.all_entries():
            if entry.dd != "Анастасия":
                continue
            module = importlib.import_module(entry.builds_module)
            for team in module.all_teams().values():
                checked += 1
                self.assertIn(DD_COMBO_TEXT_14_6, team.rotation, entry.slug)
                self.assertAlmostEqual(
                    team.build("Анастасия").time, DD_TIME_14_6,
                    places=6, msg=entry.slug,
                )
                self.assertNotIn(
                    "hE N3 Q N5 N5 N3sE N3sE N3sE", team.rotation,
                    entry.slug,
                )
        self.assertGreater(checked, 0)


if __name__ == "__main__":
    unittest.main()
