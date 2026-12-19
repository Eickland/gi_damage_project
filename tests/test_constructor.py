"""Проверки конструктора: каталог, выбор и пересборка карточки."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.visual.constructor import base_team, build_card, catalog_team


class ConstructorTest(unittest.TestCase):
    TEAM = "mitya_diona_sucrose_valera"

    def test_catalog_has_options(self) -> None:
        catalog = catalog_team(self.TEAM)
        self.assertEqual(len(catalog["characters"]), 4)
        mitya = catalog["characters"][0]
        self.assertEqual(mitya["name"], "Митя")
        self.assertGreaterEqual(len(mitya["options"]["weapons"]), 2)
        self.assertGreaterEqual(len(mitya["options"]["artifacts"]), 2)
        self.assertIn("standard", [p["id"] for p in mitya["options"]["presets"]])

    def test_base_card_matches_base_team(self) -> None:
        base = base_team(self.TEAM)
        expected = base.compute().dps
        result = build_card(self.TEAM, {})
        self.assertAlmostEqual(result["card"]["dps"], expected, places=3)
        self.assertAlmostEqual(result["summary"]["dps"], expected, places=3)

    def test_summary_contains_regular_card_data(self) -> None:
        result = build_card(self.TEAM, {})
        summary = result["summary"]
        card = result["card"]
        self.assertEqual(summary["name"], card["name"])
        self.assertEqual(summary["rotation"], card["rotation"])
        self.assertAlmostEqual(summary["dpr"], card["dpr"], places=3)
        self.assertEqual(len(summary["characters"]), 4)
        self.assertEqual(len(summary["characters"]), len(card["characters"]))
        for brief, full in zip(summary["characters"], card["characters"]):
            self.assertEqual(brief["name"], full["name"])
            self.assertEqual(brief["constellation"], full["constellation"])
            self.assertEqual(brief["weapon"], full["weapon"])
            self.assertEqual(brief["refinement"], full["refinement"])
            self.assertEqual(brief["artifacts"], full["artifacts"])
            self.assertAlmostEqual(brief["damage"], full["damage"], places=3)
            self.assertAlmostEqual(brief["share"], full["share"], places=6)
            self.assertGreater(brief["time"], 0.0)
            self.assertTrue(brief["portrait"].startswith("data:image/"))
        self.assertTrue(summary["top_sources"])
        self.assertGreater(summary["top_sources"][0]["damage"], 0.0)

    def test_custom_selection(self) -> None:
        result = build_card(self.TEAM, {
            "c0": {"constellation": "2", "weapon": "w1",
                   "artifacts": "a1", "preset": "crit"},
        })
        mitya = result["card"]["characters"][0]
        self.assertEqual(mitya["constellation"], 2)
        self.assertEqual(mitya["weapon"], "Starsealed Edict")
        self.assertIn("Милеллит", mitya["artifacts"])
        self.assertGreater(mitya["substats"]["total"], 0)
        brief = result["summary"]["characters"][0]
        self.assertEqual(brief["name"], mitya["name"])
        self.assertEqual(brief["constellation"], 2)
        self.assertEqual(brief["weapon"], mitya["weapon"])
        self.assertEqual(brief["artifacts"], mitya["artifacts"])

    def test_unknown_option_rejected(self) -> None:
        with self.assertRaises(ValueError):
            build_card(self.TEAM, {"c0": {"weapon": "nope"}})


if __name__ == "__main__":
    unittest.main()
