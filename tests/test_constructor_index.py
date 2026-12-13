"""Проверки объединённого каталога конструктора (звёздные + Ли Юэ)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.constructor_server import load_team_index


class ConstructorIndexTest(unittest.TestCase):
    def test_merges_multiple_catalogs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            first = Path(tmp) / "a.json"
            second = Path(tmp) / "b.json"
            first.write_text(json.dumps({"teams": [
                {"id": "a", "name": "Отряд A", "characters": [{"name": "А"}]},
            ]}), encoding="utf-8")
            second.write_text(json.dumps({"teams": [
                {"id": "b", "name": "Отряд B", "characters": [{"name": "Б"}]},
                {"id": "a", "name": "Дубль A"},
            ]}), encoding="utf-8")
            rows = load_team_index([first, second])
            self.assertEqual([row["id"] for row in rows], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
