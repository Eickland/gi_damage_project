"""
Ситлали — крио, катализатор. Легендарный персонаж (5★) из Натлана, саппорт.

База: HP 11 634, АТК 127, ЗЩ 763, МС 115.

Навык «Тёмная звезда утреннего инея»:
    Обсидиановый цицимитль — 131.33% АТК;
    Морозный ураган Ицпапы — 30.64% АТК, 8 ударов за комбо.

Взрыв «Указ светил»: ледяной шторм — 967.68% АТК.

Пассивки:
    «Звёздное одеяние Ицпапалотль» — урон Морозного урагана +90% МС;
    «Холодный дождь Мамалоако» — −20% пиро и гидро сопротивления.

Комбо: E Q, 2.8 с, 8 ударов Морозного урагана.
"""

from __future__ import annotations
from dataclasses import replace  # noqa: F401 — для patches= в файлах отрядов

from ...core.buffs import TEAM, Buff
from ...core.entities import Character, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import NATLAN
from ..tags import *

CITLALI_NAME = "Ситлали"

RARITY = 5
C0_COST = 1

CICIMITL_MV = 1.3133             # 131.33% АТК
FROST_HURRICANE_MV = 0.3064      # 30.64% АТК
FROST_HURRICANE_EM = 0.90        # +90% МС к урону урагана
ICE_STORM_MV = 9.6768            # 967.68% АТК

CITLALI_TIME = 2.8

CITLALI_KIT = Character(
    name=CITLALI_NAME,
    element="cryo",
    weapon_type="catalyst",
    faction=NATLAN,
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.BASE_EM, S.FLAT_EM),
    stats={
        S.BASE_HP: 11634.0,
        S.BASE_ATK: 127.0,
        S.BASE_DEF: 763.0,
        S.BASE_EM: 115.0,
        S.CRIT_VALUE: 0.6,
    },
    buffs=(
        Buff("res_reduction.pyro", 0.20, target=TEAM,
             source="Холодный дождь Мамалоако: −20% пиро сопротивления"),
        Buff("res_reduction.hydro", 0.20, target=TEAM,
             source="Холодный дождь Мамалоако: −20% гидро сопротивления"),
    ),
    sources=(),
    note="Легендарный персонаж (5★), C0 стоит 1 кост. Крио-саппорт Натлана.",
)

CITLALI_COMBO_DICT = {
    # E Q, 2.8 с: один удар цицимитля, 8 ударов Морозного урагана и взрыв.
    "eq": with_rotation(
        CITLALI_KIT,
        sources=(
            elemental("Обсидиановый цицимитль", "atk", CICIMITL_MV, "cryo",
                      "skill", [occ(1, ON)]),
            elemental("Морозный ураган Ицпапы", "atk", FROST_HURRICANE_MV,
                      "cryo", "skill",
                      [occ(8, ON)],
                      extra_scaling=(("em", FROST_HURRICANE_EM),)),
            elemental("Ледяной шторм", "atk", ICE_STORM_MV, "cryo", "burst",
                      [occ(1, ON)]),
        ),
    ),
}
