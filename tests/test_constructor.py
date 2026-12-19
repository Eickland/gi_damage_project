"""Проверки конструктора: каталог, выбор и пересборка карточки."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.visual.constructor import base_team, build_card, catalog_team
from gi_damage.visual.cards import render_card
from gi_damage.visual.icons import IconStore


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
        self.assertIn("summary_html", result)
        self.assertIn("summary_css", result)

    def test_summary_html_is_exact_render_card_output(self) -> None:
        expected = render_card(base_team(self.TEAM).compute(), IconStore())
        result = build_card(self.TEAM, {})
        self.assertEqual(result["summary_html"], expected)
        css = result["summary_css"]
        self.assertIn(".constructor-summary .card", css)
        self.assertIn(".constructor-summary .body", css)
        self.assertIn(".constructor-summary .info", css)
        self.assertNotIn("\nbody{", css)
        self.assertIn("@media", css)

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
        self.assertIn("Starsealed Edict", result["summary_html"])

    def test_unknown_option_rejected(self) -> None:
        with self.assertRaises(ValueError):
            build_card(self.TEAM, {"c0": {"weapon": "nope"}})


if __name__ == "__main__":
    unittest.main()
