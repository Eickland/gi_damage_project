"""Проверки «Эпоса»: один тег, бонус зависит от времени ротации."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character
from gi_damage.core.stats import S
from gi_damage.data.tags import ON, TTDS
from gi_damage.data.weapons import (
    TTDS_CATALYSATOR,
    TTDS_ROTATION_THRESHOLD,
    ttds_atk_bonus,
)


class TtdsTest(unittest.TestCase):
    def test_weapon_has_single_tag(self) -> None:
        buffs = TTDS_CATALYSATOR.at(5).resolved_buffs()
        self.assertEqual(len(buffs), 1)
        self.assertEqual(buffs[0].requires, (TTDS,))

    def test_threshold(self) -> None:
        threshold = TTDS_ROTATION_THRESHOLD
        self.assertAlmostEqual(ttds_atk_bonus(1, threshold - 0.01), 0.12)
        self.assertAlmostEqual(ttds_atk_bonus(1, threshold), 0.24)
        self.assertAlmostEqual(ttds_atk_bonus(5, threshold - 0.01), 0.24)
        self.assertAlmostEqual(ttds_atk_bonus(5, threshold), 0.48)

    def _atk_pct(self, rotation_time: float, state: frozenset[str]) -> float:
        character = Character(name="Тест", element="pyro",
                              stats={S.BASE_ATK: 100.0})
        build = Build(character=character, weapon=TTDS_CATALYSATOR.at(5),
                      time=10.0)
        team = Team(name="test", builds=[build],
                    rotation_time_override=rotation_time)
        return team.stat_resolver().stats("Тест", state).get(S.ATK_PCT)

    def test_engine_passes_rotation_time(self) -> None:
        threshold = TTDS_ROTATION_THRESHOLD
        self.assertAlmostEqual(
            self._atk_pct(threshold - 0.01, frozenset({ON, TTDS})), 0.24)
        self.assertAlmostEqual(
            self._atk_pct(threshold, frozenset({ON, TTDS})), 0.48)

    def test_without_tag_no_buff(self) -> None:
        self.assertAlmostEqual(self._atk_pct(100.0, frozenset({ON})), 0.0)


if __name__ == "__main__":
    unittest.main()
