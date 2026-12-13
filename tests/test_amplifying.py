"""Проверки усиливающих реакций Melt / Vaporize (Amplifying Reactions)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.core.buffs import SELF, Buff
from gi_damage.core.engine import Team
from gi_damage.core.entities import Build, Character, Enemy
from gi_damage.core.formulas import amplifying_multiplier
from gi_damage.core.reactions import (MELT_CRYO, MELT_PYRO, VAPORIZE_HYDRO,
                                      VAPORIZE_PYRO, amplifying)
from gi_damage.core.sources import elemental, occ
from gi_damage.core.stats import S, Stats
from gi_damage.data.tags import ON


def _team(source=None, *, element: str = "pyro", em: float = 0.0,
          extra_buffs=()) -> Team:
    """Один персонаж с одним ударом; цель без защиты и сопротивления."""
    character = Character(
        name="Тест",
        element=element,
        crit_mode="none",
        stats={S.BASE_ATK: 1000.0, S.BASE_EM: em},
    )
    build = Build(character=character, time=1.0,
                  extra_sources=(source,) if source is not None else (),
                  extra_buffs=tuple(extra_buffs))
    return Team("тест", [build],
                enemy=Enemy(res={element: 0.0}, def_mult=1.0,
                            default_res_mult=1.0))


def _hit(amplifying_reaction=None, occurrences=None) -> object:
    return elemental(
        "Удар", "atk", 1.0, "pyro", "skill",
        occurrences or [occ(1, ON, amplifying=amplifying_reaction)],
    )


class DirectionTest(unittest.TestCase):
    def test_base_multipliers(self) -> None:
        self.assertEqual(MELT_PYRO.multiplier, 2.0)
        self.assertEqual(MELT_CRYO.multiplier, 1.5)
        self.assertEqual(VAPORIZE_HYDRO.multiplier, 2.0)
        self.assertEqual(VAPORIZE_PYRO.multiplier, 1.5)

    def test_labels_and_aura(self) -> None:
        self.assertEqual(MELT_PYRO.aura, "cryo")
        self.assertEqual(MELT_CRYO.aura, "pyro")
        self.assertIn("×2", MELT_PYRO.label)
        self.assertIn("Обратный", MELT_CRYO.label)

    def test_invalid_direction(self) -> None:
        with self.assertRaises(ValueError):
            amplifying("melt", "hydro")


class FormulaTest(unittest.TestCase):
    def test_em_and_reaction_bonus(self) -> None:
        stats = Stats({S.BASE_EM: 200.0, S.REACTION_BONUS: 0.15})
        expected = 2.0 * (1.0 + 2.78 * 200.0 / 1600.0 + 0.15)
        self.assertAlmostEqual(
            amplifying_multiplier(2.0, stats, "melt", "amplifying"),
            expected, places=9)

    def test_reaction_bonus_is_specific(self) -> None:
        stats = Stats({"reaction_bonus.melt": 0.15})
        self.assertAlmostEqual(stats.reaction_bonus("melt", "amplifying"), 0.15)
        self.assertAlmostEqual(stats.reaction_bonus("vaporize", "amplifying"), 0.0)


class DamageTest(unittest.TestCase):
    def test_plain_hit(self) -> None:
        self.assertAlmostEqual(_team(_hit()).compute().dpr, 1000.0)

    def test_direct_melt_doubles_hit(self) -> None:
        self.assertAlmostEqual(
            _team(_hit(MELT_PYRO)).compute().dpr, 2000.0)

    def test_reverse_melt_uses_1_5(self) -> None:
        self.assertAlmostEqual(
            _team(_hit(MELT_CRYO)).compute().dpr, 1500.0)

    def test_em_scales_the_hit(self) -> None:
        self.assertAlmostEqual(
            _team(_hit(MELT_PYRO), em=200.0).compute().dpr,
            1000.0 * 2.0 * (1.0 + 2.78 * 200.0 / 1600.0))

    def test_reaction_bonus_scales_the_hit(self) -> None:
        buffs = (Buff(S.REACTION_BONUS, 0.15, target=SELF),)
        self.assertAlmostEqual(
            _team(_hit(MELT_PYRO), em=200.0, extra_buffs=buffs).compute().dpr,
            1000.0 * 2.0 * (1.0 + 2.78 * 200.0 / 1600.0 + 0.15))

    def test_amplifying_can_be_per_occurrence(self) -> None:
        source = _hit(occurrences=[
            occ(1, ON, amplifying=MELT_PYRO),
            occ(1, ON),
        ])
        self.assertAlmostEqual(_team(source).compute().dpr, 3000.0)

    def test_source_level_amplifying(self) -> None:
        source = elemental("Удар", "atk", 1.0, "pyro", "skill",
                           [occ(1, ON)], amplifying=MELT_PYRO)
        self.assertAlmostEqual(_team(source).compute().dpr, 2000.0)


if __name__ == "__main__":
    unittest.main()
