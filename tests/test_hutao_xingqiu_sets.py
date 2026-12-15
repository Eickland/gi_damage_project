"""Проверки саппорт-сетов Син Цю в отрядах Ху Тао."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.teams import catalog
from gi_damage.visual.standard_rosters import UNIQUE_SETS


EXPECTED_XINGQIU_SETS = {
    "hutao_nicole_sucrose_xingqiu": "Знать",
    "hutao_ping_citlali_xingqiu": "Милеллит",
    "hutao_ping_qingping_xingqiu": "Милеллит",
    "hutao_ping_xilonen_xingqiu": "Милеллит",
    "hutao_xingqiu_zhongli_nicole": "Знать",
    "hutao_xingqiu_zhongli_ping": "Знать",
    "hutao_xingqiu_zhongli_yelan": "Милеллит",
    "hutao_yelan_citlali_xingqiu": "Эмпирейское бытие",
    "hutao_yelan_xilonen_xingqiu": "Эмпирейское бытие",
}


class XingqiuSupportSetTest(unittest.TestCase):
    def test_xingqiu_wears_unique_support_set(self) -> None:
        seen: set[str] = set()
        for entry in catalog.all_entries():
            module = importlib.import_module(entry.builds_module)
            for team in module.all_teams().values():
                if not any(b.name == "Син Цю" for b in team.builds):
                    continue
                seen.add(entry.slug)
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
                expected = EXPECTED_XINGQIU_SETS.get(entry.slug)
                if expected is None:
                    continue
                xingqiu = team.build("Син Цю")
                self.assertIn(
                    (expected, 4),
                    [(a.name, a.pieces) for a in xingqiu.artifacts],
                    entry.slug,
                )
        self.assertEqual(set(EXPECTED_XINGQIU_SETS), seen)


if __name__ == "__main__":
    unittest.main()
