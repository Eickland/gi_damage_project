"""Проверки саппорт-сетов Син Цю в отрядах Ху Тао."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.teams import catalog
from gi_damage.visual.standard_rosters import UNIQUE_SETS


class XingqiuSupportSetTest(unittest.TestCase):
    def test_xingqiu_wears_unique_support_set(self) -> None:
        for entry in catalog.all_entries():
            module = importlib.import_module(entry.builds_module)
            for team in module.all_teams().values():
                if not any(b.name == "Син Цю" for b in team.builds):
                    continue
                support_sets = [
                    artifact.name
                    for b in team.builds
                    for artifact in b.artifacts
                    if artifact.pieces >= 4 and artifact.name in UNIQUE_SETS
                ]
                self.assertEqual(
                    len(support_sets), len(set(support_sets)),
                    entry.slug,
                )
                xingqiu = team.build("Син Цю")
                self.assertTrue(
                    any(a.pieces >= 4 and a.name in UNIQUE_SETS
                        for a in xingqiu.artifacts),
                    entry.slug,
                )


if __name__ == "__main__":
    unittest.main()
