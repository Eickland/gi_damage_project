"""
Николь — пиро, катализатор. Саппорт: навык, взрыв и Проекции.

Навык Revelation: Uncreated Light.
Взрыв «Откровение: Лестница Божественного восхождения»:
    Урон взрыва — 570.24% АТК;
    Проекция священного таинства — 180% АТК соответствующего персонажа.

Пассивка: если в отряде резонанс Ведьмовства, Проекции священного таинства
Ведьмовских персонажей получают +300% АТК Николь (плоская добавка к базе).

Grace of Kenosis — всему отряду (кроме самой Николь) +15% её АТК,
не больше 600. Methexis — Guidance of Theosis: ещё +300 АТК активному
персонажу, который провёл на поле 3 с (окно THEOSIS).

АТК Николь берётся вне поля и без её собственного Kenosis (бафф только
другим), поэтому зацикливания нет.
"""

from __future__ import annotations
from dataclasses import replace  # noqa: F401 — для patches= в файлах отрядов

from ...core.buffs import OTHERS, SELF, TEAM, Buff, temp
from ...core.entities import Character, Constellation, with_rotation
from ...core.stats import S
from ...core.sources import elemental, occ
from ..factions import WITCHCRAFT
from ..tags import *

NICOLE_NAME = "Николь"

SKILL_MV = 2.4912
BURST_MV = 5.7024                  # 570.24% АТК
PROJECTION_MV = 1.8                # 180% АТК соответствующего персонажа
PROJECTION_HEXEREI_ATK = 3.0       # +300% АТК Николь при резонансе Ведьмовства
KENOSIS_RATIO = 0.15          # Grace of Kenosis: 15% АТК Николь
KENOSIS_CAP = 600.0           # … максимум 600
THEOSIS_ATK = 300.0           # Guidance of Theosis: ещё +300 АТК

#: Уникальный тег источника «Проекция священного таинства» берётся из tags.py
#: (ARCANE_PROJECTION): на него навешивается плоская добавка от пассивки.


def kenosis_bonus(ctx) -> float:
    return min(KENOSIS_CAP,
               KENOSIS_RATIO * ctx.stat(NICOLE_NAME, "atk", frozenset({OFF})))


NICOLE_KIT = Character(
    name=NICOLE_NAME,
    element="pyro",
    weapon_type="catalyst",
    faction=WITCHCRAFT,
    default_field=OFF,
    crit_mode="balance",
    stats={
        S.BASE_ATK: 342.0,
        S.ATK_PCT: 0.288,
        S.CRIT_VALUE: 0.6,
    },
    buffs=(
        Buff(S.FLAT_ATK, kenosis_bonus, target=OTHERS,
             source="Grace of Kenosis: +15% АТК Николь (макс. 600)"),
        temp(S.FLAT_ATK, THEOSIS_ATK, THEOSIS, target=OTHERS,
             source="Methexis: Guidance of Theosis, ещё +300 АТК"),
        Buff(f"{S.FLAT_BASE_DMG}.{ARCANE_PROJECTION}",
             lambda ctx: PROJECTION_HEXEREI_ATK * ctx.own("atk"),
             target=SELF, requires=(WITCHCRAFT_COVEN,),
             source="Пассивка Николь: +300% АТК Николь к Проекции "
                    "(резонанс Ведьмовства)"),
    ),
    sources=(),
    note="Саппорт: навык, взрыв и Проекции священного таинства.",
)

NICOLE_COMBO_DICT = {
    "support_e": with_rotation(
        NICOLE_KIT,
        sources=(
            elemental("Навык", "atk", SKILL_MV, "pyro", "skill", [occ(1, ON)]),
        ),
    ),
    # Навык + взрыв + одна Проекция за ротацию (в этой ротации активна Ху Тао).
    "burst_support": with_rotation(
        NICOLE_KIT,
        sources=(
            elemental("Навык", "atk", SKILL_MV, "pyro", "skill", [occ(1, ON)]),
            elemental("Откровение: Лестница Божественного восхождения",
                      "atk", BURST_MV, "pyro", "burst", [occ(1, ON)]),
            elemental("Проекция священного таинства",
                      "atk", PROJECTION_MV, "pyro", "burst",
                      [occ(1, OFF)], extra_tags=(ARCANE_PROJECTION,)),
        ),
    ),
}
