"""Мадам Пин и Е Лань не должны одновременно носить Эмпирейское бытие."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.artifacts import EMPYREAN
from gi_damage.teams import catalog


def _has_empyrean(build) -> bool:
    return any(a.name == EMPYREAN.name and a.pieces >= 4
               for a in build.artifacts)


class PingYelanSetTest(unittest.TestCase):
    def test_ping_and_yelan_do_not_share_empyrean(self) -> None:
        teams = []
        for entry in catalog.all_entries():
            module = importlib.import_module(entry.builds_module)
            for team in module.all_teams().values():
                names = [b.name for b in team.builds]
                if "Мадам Пин" not in names or "Е Лань" not in names:
                    continue
                teams.append(entry.slug)
                self.assertFalse(
                    _has_empyrean(team.build("Мадам Пин"))
                    and _has_empyrean(team.build("Е Лань")),
                    entry.slug,
                )
        self.assertEqual(
            {
                "hutao_ping_qingping_yelan",
                "hutao_ping_zhongli_yelan",
                "hutao_xianyun_yelan_ping",
                "hutao_yelan_citlali_ping",
                "hutao_yelan_xilonen_ping",
            },
            set(teams),
        )


if __name__ == "__main__":
    unittest.main()
