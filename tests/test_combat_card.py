"""Проверки боевой карточки: пресеты сабстатов и окно максимума баффов."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import StatResolver
from gi_damage.core.stats import S, Stats
from gi_damage.teams.mitya.mitya_diona_sucrose_valera import builds as mitya_team
from gi_damage.teams.mizuki.mizuki_faruzan_cmc_odette import builds as faruzan_team
from gi_damage.visual.combat_card import (max_buff_state, substat_counts,
                                          team_states, _crit_pair)


class SubstatPresetTest(unittest.TestCase):
    def test_em_scale_preset(self) -> None:
        team = mitya_team.make_team(mitya_team.team_name())
        mitya = next(build for build in team.builds if build.name == "Митя")
        counts = substat_counts(mitya.extra_stats)
        self.assertEqual(counts.get(S.ATK_PCT), 2)
        self.assertEqual(counts.get(S.BASE_EM), 6)
        self.assertEqual(counts.get(S.CRIT_VALUE), 20)
        self.assertEqual(counts.get(S.FLAT_ATK), 4)

    def test_non_standard_main_stats(self) -> None:
        # У Фарузан главные статы 44.6% АТК и 31.1% крит-вэлью — не такие,
        # как в стандартном пресете, но сабстаты всё равно должны опознаться.
        faruzan = faruzan_team.faruzan_build()
        counts = substat_counts(faruzan.extra_stats)
        self.assertEqual(counts.get(S.ATK_PCT), 4)
        self.assertEqual(counts.get(S.CRIT_VALUE), 20)
        self.assertEqual(counts.get(S.FLAT_HP), 4)


class MaxBuffStateTest(unittest.TestCase):
    def test_picks_state_with_most_buffs(self) -> None:
        team = mitya_team.make_team(mitya_team.team_name())
        resolver = StatResolver(team.builds, team.config.resolve_passes, team.buffs,
                                rotation_time=team.rotation_time)
        states = team_states(team)
        _, active = max_buff_state(team, resolver, "Митя", states)
        self.assertGreaterEqual(len(active), 10)

        # В состоянии должна быть пара «на поле» — без неё баффы на активного
        # персонажа не работают.
        state, _ = max_buff_state(team, resolver, "Митя", states)
        self.assertIn("on_field", state)


class CritCapTest(unittest.TestCase):
    def test_crit_rate_capped_to_100(self) -> None:
        # CV = 600% — при распределении 1:2 КШ был бы 150%; лишние 50%
        # должны уйти в КУ, сохранив крит-вэлью.
        stats = Stats({S.CRIT_VALUE: 6.0})
        crit_rate, crit_dmg, derived = _crit_pair(stats, ())
        self.assertTrue(derived)
        self.assertEqual(crit_rate, 1.0)
        self.assertAlmostEqual(crit_dmg, 4.0, places=9)
        self.assertAlmostEqual(2 * crit_rate + crit_dmg, 6.0, places=9)


if __name__ == "__main__":
    unittest.main()
