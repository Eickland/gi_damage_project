"""Проверки дополнительных отрядов Сяо с пулом саппортов."""

from __future__ import annotations

import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.artifacts import EMPYREAN, LONG_NIGHT_OATH, MILLELITH, NOBLESSE
from gi_damage.data.characters.xiao import XIAO_NAME
from gi_damage.data.weapons import (
    CODEX_FAVONIUS,
    DEATHMATCH,
    FAV_BOW,
    FAV_LANCE,
    TTDS_CATALYSATOR,
)
from gi_damage.teams import catalog

PING = "Мадам Пин"
QING = "Цин Пин"
FARUZAN = "Фарузан"
XIANYUN = "Сянь Юнь"
ZHONGLI = "Чжунли"

SUPPORT_CONSTELLATION = {
    PING: 0,
    QING: 6,
    FARUZAN: 6,
    XIANYUN: 1,
    ZHONGLI: 0,
}
SUPPORT_WEAPON = {
    PING: FAV_LANCE,
    QING: CODEX_FAVONIUS,
    FARUZAN: FAV_BOW,
    XIANYUN: TTDS_CATALYSATOR,
    ZHONGLI: FAV_LANCE,
}
EXPECTED_ARTIFACTS = {
    "xiao_ping_qingping_faruzan": {PING: EMPYREAN, FARUZAN: MILLELITH,
                                   QING: NOBLESSE},
    "xiao_ping_qingping_xianyun": {PING: EMPYREAN, QING: MILLELITH,
                                   XIANYUN: NOBLESSE},
    "xiao_ping_qingping_zhongli": {PING: EMPYREAN, ZHONGLI: MILLELITH,
                                   QING: NOBLESSE},
    "xiao_ping_faruzan_xianyun": {PING: EMPYREAN, FARUZAN: MILLELITH,
                                  XIANYUN: NOBLESSE},
    "xiao_ping_faruzan_zhongli": {PING: EMPYREAN, ZHONGLI: MILLELITH,
                                  FARUZAN: NOBLESSE},
    "xiao_ping_xianyun_zhongli": {PING: EMPYREAN, ZHONGLI: MILLELITH,
                                  XIANYUN: NOBLESSE},
    "xiao_qingping_faruzan_xianyun": {QING: EMPYREAN, FARUZAN: MILLELITH,
                                      XIANYUN: NOBLESSE},
    "xiao_qingping_faruzan_zhongli": {QING: EMPYREAN, ZHONGLI: MILLELITH,
                                      FARUZAN: NOBLESSE},
    "xiao_qingping_xianyun_zhongli": {QING: EMPYREAN, ZHONGLI: MILLELITH,
                                      XIANYUN: NOBLESSE},
    "xiao_faruzan_xianyun_zhongli": {ZHONGLI: EMPYREAN, FARUZAN: MILLELITH,
                                     XIANYUN: NOBLESSE},
}


class XiaoSupportPoolTest(unittest.TestCase):
    def _teams(self):
        for entry in catalog.all_entries():
            if entry.dd != XIAO_NAME:
                continue
            module = importlib.import_module(entry.builds_module)
            for team in module.all_teams().values():
                yield entry, team

    def test_all_support_combinations_exist(self) -> None:
        slugs = {
            entry.slug
            for entry in catalog.all_entries()
            if entry.dd == XIAO_NAME
        }
        self.assertEqual(slugs, set(EXPECTED_ARTIFACTS))

    def test_sets_order_weapons_and_constellations(self) -> None:
        for entry, team in self._teams():
            expected = EXPECTED_ARTIFACTS[entry.slug]
            supports = [b for b in team.builds if b.name != XIAO_NAME]
            self.assertEqual({b.name for b in supports}, set(expected), entry.slug)

            self.assertEqual(team.builds[-1].name, XIAO_NAME, entry.slug)
            xiao = team.builds[-1]
            self.assertEqual(xiao.constellation, 1, entry.slug)
            self.assertEqual(xiao.weapon.name, DEATHMATCH.name, entry.slug)
            self.assertEqual(xiao.weapon.refinement, 1, entry.slug)
            self.assertEqual(
                [a.name for a in xiao.artifacts], [LONG_NIGHT_OATH.name],
                entry.slug,
            )

            sets = set()
            for build in supports:
                self.assertEqual(
                    build.constellation,
                    SUPPORT_CONSTELLATION[build.name],
                    entry.slug,
                )
                self.assertEqual(
                    build.weapon.name, SUPPORT_WEAPON[build.name].name,
                    entry.slug,
                )
                self.assertEqual(len(build.artifacts), 1, entry.slug)
                artifact = build.artifacts[0]
                self.assertEqual(artifact.name, expected[build.name].name,
                                 entry.slug)
                sets.add(artifact.name)
            self.assertEqual(sets, {EMPYREAN.name, MILLELITH.name,
                                    NOBLESSE.name}, entry.slug)

            last = supports[-1].name
            if any(b.name == XIANYUN for b in supports):
                self.assertEqual(last, XIANYUN, entry.slug)
            else:
                self.assertEqual(
                    expected[last].name, NOBLESSE.name, entry.slug)
            self.assertTrue(
                team.rotation.endswith("Сяо E Q E 10P"), entry.slug)

    def test_teams_compute(self) -> None:
        for entry, team in self._teams():
            result = team.compute()
            self.assertGreater(result.dps, 0.0, entry.slug)
            self.assertAlmostEqual(
                team.rotation_time,
                13.7 + sum(
                    b.time for b in team.builds if b.name != XIAO_NAME),
                places=6, msg=entry.slug,
            )


if __name__ == "__main__":
    unittest.main()
