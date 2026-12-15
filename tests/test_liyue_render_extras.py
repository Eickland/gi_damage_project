"""Проверки скриптов расширенных карточек и ростеров Ли Юэ."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.liyue.teams import discover_liyue_folders

ROOT = Path(__file__).resolve().parents[1]


class LiyueRenderExtrasTest(unittest.TestCase):
    def test_combat_cards_json(self) -> None:
        path = ROOT / "results" / "liyue" / "liyue_combat_cards.json"
        self.assertTrue(path.is_file())
        data = json.loads(path.read_text(encoding="utf-8"))
        folders = set(discover_liyue_folders())
        self.assertEqual(len(data["teams"]), len(folders))
        ids = {team["id"] for team in data["teams"]}
        self.assertEqual(ids, folders)

    def test_rosters_html(self) -> None:
        path = ROOT / "results" / "liyue" / "ростеры ли юэ.html"
        self.assertTrue(path.is_file())
        text = path.read_text(encoding="utf-8")
        self.assertIn("Ростеры отрядов Ли Юэ", text)
        self.assertEqual(text.count("<details class='team'"),
                         len(discover_liyue_folders()))


if __name__ == "__main__":
    unittest.main()
