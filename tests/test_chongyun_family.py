"""Проверки отрядов Чун Юня: полный пул саппортов и шаблоны Гань Юй."""

from __future__ import annotations

import importlib
import inspect
import sys
import unittest
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.characters.chongyun import CHONGYUN_NAME
from gi_damage.data.characters.ganyu import GANYU_NAME
from gi_damage.core.entities import Build
from gi_damage.data.characters.chongyun import (
    BURST_MV,
    BURST_MV_C5,
    CHONGYUN_COMBO_DICT,
    SKILL_MV,
    SKILL_MV_C3,
)
from gi_damage.data.weapons import SERPENT_SPINE
from gi_damage.teams import catalog
from gi_damage.teams._factories.chongyun_dd import FAMILY
from gi_damage.visual.standard_rosters import KEYS

P = "Мадам Пин"
Q = "Цин Пин"
V = "Водяница"
Z = "Чжунли"
S = "Шэнь Хэ"
E = "Эскоффье"
N = "Николь"
POOL = (P, Q, V, Z, S, E, N)
CRYO_HYDRO = frozenset((P, Q, V, S, E))

GANYU_PAIRS = (
    ("ganyu_escoffier_ping_qingping", "chongyun_ping_qingping_escoffier"),
    ("ganyu_escoffier_ping_vodya", "chongyun_ping_vodya_escoffier"),
    ("ganyu_qingping_ping_vodya", "chongyun_ping_vodya_qingping"),
    ("ganyu_shenhe_ping_vodya", "chongyun_ping_vodya_shenhe"),
    ("ganyu_zhongli_ping_qingping", "chongyun_ping_qingping_zhongli"),
    ("ganyu_zhongli_ping_vodya", "chongyun_ping_vodya_zhongli"),
)


def _valid_support_sets() -> set[frozenset[str]]:
    result = set()
    for trio in combinations(POOL, 3):
        if E in trio and not frozenset(trio) <= CRYO_HYDRO:
            continue
        result.add(frozenset(trio))
    return result


class ChongyunFamilyTest(unittest.TestCase):
    def _entries(self):
        return [entry for entry in catalog.all_entries()
                if entry.dd == CHONGYUN_NAME]

    def _team(self, slug: str):
        module = importlib.import_module(catalog.builds_module(slug))
        return next(iter(module.all_teams().values()))

    def test_all_valid_support_combinations_exist(self) -> None:
        entries = self._entries()
        self.assertEqual(len(entries), 26)
        found = set()
        for entry in entries:
            team = self._team(entry.slug)
            supports = frozenset(
                build.name for build in team.builds
                if build.name != CHONGYUN_NAME)
            self.assertEqual(len(team.builds), 4, entry.slug)
            self.assertEqual(team.dd_name(), CHONGYUN_NAME, entry.slug)
            self.assertNotIn(supports, found, entry.slug)
            found.add(supports)
        self.assertEqual(found, _valid_support_sets())
        self.assertEqual(len(_valid_support_sets()), 26)
        # Шесть составов-образцов Гань Юй плюс остальные сочетания пула.
        self.assertEqual(len(FAMILY.variants()), 25)

    def test_escoffier_only_in_full_cryo_hydro_teams(self) -> None:
        for entry in self._entries():
            team = self._team(entry.slug)
            elements = {build.element for build in team.builds}
            supports = {build.name for build in team.builds
                        if build.name != CHONGYUN_NAME}
            if E in supports:
                self.assertLessEqual(elements, {"cryo", "hydro"}, entry.slug)
                self.assertLessEqual(supports, CRYO_HYDRO, entry.slug)
            # Все допустимые составы с Эскоффье должны присутствовать.
        e_trios = {frozenset(t) for t in combinations(POOL, 3)
                   if E in t and frozenset(t) <= CRYO_HYDRO}
        found_e = {
            frozenset(build.name for build in self._team(entry.slug).builds
                      if build.name != CHONGYUN_NAME)
            for entry in self._entries()
            if E in {build.name for build in self._team(entry.slug).builds}
        }
        self.assertEqual(found_e, e_trios)

    def test_support_builds_repeat_ganyu_templates(self) -> None:
        for ganyu_slug, chongyun_slug in GANYU_PAIRS:
            with self.subTest(team=chongyun_slug):
                ganyu = self._team(ganyu_slug)
                chongyun = self._team(chongyun_slug)
                ganyu_supports = {
                    build.name: build for build in ganyu.builds
                    if build.name != GANYU_NAME
                }
                chongyun_supports = {
                    build.name: build for build in chongyun.builds
                    if build.name != CHONGYUN_NAME
                }
                self.assertEqual(set(ganyu_supports),
                                 set(chongyun_supports))
                for name in ganyu_supports:
                    g = ganyu_supports[name]
                    c = chongyun_supports[name]
                    self.assertEqual(
                        (g.constellation, g.weapon.name, g.weapon.refinement,
                         [artifact.name for artifact in g.artifacts], g.time,
                         dict(g.extra_stats)),
                        (c.constellation, c.weapon.name, c.weapon.refinement,
                         [artifact.name for artifact in c.artifacts], c.time,
                         dict(c.extra_stats)),
                        name,
                    )

    def test_every_team_uses_chongyun_and_computes(self) -> None:
        for entry in self._entries():
            with self.subTest(team=entry.slug):
                team = self._team(entry.slug)
                chongyun = team.build(CHONGYUN_NAME)
                self.assertEqual(chongyun.constellation, 6)
                self.assertEqual(chongyun.weapon.name, SERPENT_SPINE.name)
                self.assertEqual(chongyun.weapon.refinement, 1)
                result = team.compute()
                self.assertGreater(result.dps, 0.0)
                self.assertEqual(len(result.characters), 4)

    def test_c1_c3_and_c5_sources_scale_with_constellation(self) -> None:
        for constellation in range(7):
            build = Build(character=CHONGYUN_COMBO_DICT["4nd3"],
                          constellation=constellation)
            sources = {source.name: source for source in build.all_sources()}
            self.assertEqual("Ice Unleashed" in sources, constellation >= 1)
            self.assertAlmostEqual(
                sources["Layered Frost"].mv,
                SKILL_MV_C3 if constellation >= 3 else SKILL_MV)
            self.assertAlmostEqual(
                sources["Enlightenment: Overbalanced"].mv,
                0.4 * (SKILL_MV_C3 if constellation >= 3 else SKILL_MV))
            self.assertAlmostEqual(
                sources["Cloud-Parting Star"].mv,
                BURST_MV_C5 if constellation >= 5 else BURST_MV)
            self.assertEqual(
                sum(o.count for o in sources["Cloud-Parting Star"].occurrences),
                2.0 if constellation >= 6 else 1.0)

    def test_team_maker_can_choose_chongyun_constellation(self) -> None:
        self.assertEqual(KEYS.get(CHONGYUN_NAME), ("chongyun",))
        for entry in self._entries():
            module = importlib.import_module(catalog.builds_module(entry.slug))
            self.assertIn("chongyun_c", inspect.signature(module.make_team).parameters,
                          entry.slug)
            self.assertTrue(hasattr(module, "chongyun_build"), entry.slug)
            c1_build = module.chongyun_build(constellation=1)
            self.assertEqual(c1_build.constellation, 1, entry.slug)
            self.assertIn("Ice Unleashed",
                          {source.name for source in c1_build.all_sources()},
                          entry.slug)
            dps = {}
            for constellation in (0, 1, 2, 3, 4, 5, 6):
                team = module.make_team(chongyun_c=constellation)
                build = team.build(CHONGYUN_NAME)
                self.assertEqual(build.constellation, constellation, entry.slug)
                dps[constellation] = team.compute().dps
            self.assertGreater(dps[1], dps[0], entry.slug)
            self.assertGreater(dps[3], dps[2], entry.slug)
            self.assertGreater(dps[5], dps[4], entry.slug)
            self.assertGreater(dps[6], dps[5], entry.slug)


if __name__ == "__main__":
    unittest.main()
