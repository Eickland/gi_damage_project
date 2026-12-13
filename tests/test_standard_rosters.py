"""Проверки данных новых персонажей в стандартных ростерах."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data import artifacts as A
from gi_damage.data import weapons as W
from gi_damage.visual import standard_rosters as R


def _weapon_names(char: str) -> set[str]:
    return {w.name for w in R.WEAPONS[char]}


def _artifact_keys(char: str) -> set[tuple]:
    return {tuple((a.name, a.pieces) for a in R._flat(arts))
            for arts in R.ARTIFACTS[char]}


class StandardRostersDataTest(unittest.TestCase):
    def test_hutao(self) -> None:
        names = _weapon_names("Ху Тао")
        for name in (W.STAFF_OF_HOMA.name, W.BALLAD_OF_THE_FJORDS.name,
                     W.DEATHMATCH.name, W.CALAMITY_QUELLER.name,
                     W.JADE_WINGED_SPEAR.name):
            self.assertIn(name, names)
        keys = _artifact_keys("Ху Тао")
        self.assertIn(((A.SHIMENAWA.name, 4),), keys)
        self.assertIn(((A.GLADIATOR.name, 2), (A.HEART_OF_FORGE.name, 2)), keys)
        self.assertIn(((A.MILLELITH.name, 2), (A.VOURUKASHA.name, 2)), keys)

    def test_yelan(self) -> None:
        names = _weapon_names("Е Лань")
        self.assertIn(W.AQUA_SIMULACRA.name, names)
        self.assertIn(W.FAV_BOW.name, names)
        keys = _artifact_keys("Е Лань")
        self.assertIn(((A.NOBLESSE.name, 4),), keys)
        self.assertIn(((A.MILLELITH.name, 2), (A.VOURUKASHA.name, 2)), keys)
        self.assertIn(((A.NOBLESSE.name, 2), (A.MILLELITH.name, 2)), keys)

    def test_xingqiu_zhongli_citlali(self) -> None:
        self.assertIn(W.FAV_SWORD.name, _weapon_names("Син Цю"))
        self.assertIn(W.FAV_LANCE.name, _weapon_names("Чжунли"))
        self.assertIn(W.ZHONGLI_SIGNATURE.name, _weapon_names("Чжунли"))
        self.assertIn(W.TTDS_FULL_CATALYSATOR.name, _weapon_names("Ситлали"))
        self.assertIn(W.WANDERING_STAR.name, _weapon_names("Ситлали"))

        self.assertIn(((A.NOBLESSE.name, 4),), _artifact_keys("Син Цю"))
        self.assertIn(((A.MILLELITH.name, 4),), _artifact_keys("Чжунли"))
        self.assertIn(((A.MILLELITH.name, 2), (A.VOURUKASHA.name, 2)),
                      _artifact_keys("Чжунли"))
        self.assertIn(((A.EMPYREAN.name, 4),), _artifact_keys("Чжунли"))
        self.assertIn(((A.HERO_SCROLL.name, 4),), _artifact_keys("Ситлали"))
        self.assertIn(((A.MILLELITH.name, 4),), _artifact_keys("Ситлали"))

    def test_support_sets(self) -> None:
        self.assertIn(((A.CELESTIAL_GIFT.name, 4),),
                      _artifact_keys("Николь"))
        self.assertIn(((A.HERO_SCROLL.name, 4),),
                      _artifact_keys("Шилонен"))
        self.assertIn(A.HERO_SCROLL.name, R.UNIQUE_SETS)
        self.assertIn(A.CELESTIAL_GIFT.name, R.UNIQUE_SETS)
        self.assertIn(W.DEATHMATCH.name, _weapon_names("Мадам Пин"))
        self.assertIn(((A.EMPYREAN.name, 4),),
                      _artifact_keys("Мадам Пин"))
        self.assertIn(A.EMPYREAN.name, R.UNIQUE_SETS)


if __name__ == "__main__":
    unittest.main()
