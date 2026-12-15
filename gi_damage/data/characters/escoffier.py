"""Эскоффье — Крио, древковое, 5★, Фонтейн."""

from __future__ import annotations

from dataclasses import replace

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..tags import *

ESCOFFIER_NAME = "Эскоффье"
RARITY = 5
C0_COST = 1

E_MV = 0.9072
PARFAIT_MV = 2.16
BLADE_MV = 0.6048
Q_MV = 10.6704
E_MV_C3 = 1.071
PARFAIT_MV_C3 = 2.55
BLADE_MV_C3 = 0.714
Q_MV_C5 = 12.597
SPECIAL_PARFAIT_MV = 5.0

ESCOFFIER_TIME = 1.2


def _hydro_cryo_count(ctx) -> int:
    return sum(1 for element in ctx.elements().values()
               if element in ("hydro", "cryo"))


def _res_shred(ctx) -> float:
    return {1: 0.05, 2: 0.10, 3: 0.15}.get(
        _hydro_cryo_count(ctx), 0.55 if _hydro_cryo_count(ctx) >= 4 else 0.0)


def _c1_active(ctx) -> bool:
    return ctx.owner_constellation() >= 1 and _hydro_cryo_count(ctx) >= 4


def _cold_dish(ctx) -> float:
    return 2.40 * ctx.own("atk")


def _c3_e(src):
    return replace(src, mv=E_MV_C3)


def _c3_parfait(src):
    return replace(src, mv=PARFAIT_MV_C3)


def _c3_blade(src):
    return replace(src, mv=BLADE_MV_C3)


def _c5_q(src):
    return replace(src, mv=Q_MV_C5)


ESCOFFIER_KIT = Character(
    name=ESCOFFIER_NAME,
    element="cryo",
    weapon_type="polearm",
    faction="",
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.ATK_PCT, S.CRIT_RATE),
    stats={
        S.BASE_HP: 13348.0,
        S.BASE_ATK: 347.0,
        S.BASE_DEF: 732.0,
        S.CRIT_VALUE: 0.984,
    },
    buffs=(
        Buff("res_reduction.hydro", _res_shred, target=TEAM,
             source="A4: срез гидро RES по числу Гидро+Крио"),
        Buff("res_reduction.cryo", _res_shred, target=TEAM,
             source="A4: срез крио RES по числу Гидро+Крио"),
        Buff("crit_dmg.cryo", lambda ctx: 0.60 if _c1_active(ctx) else 0.0,
             target=TEAM,
             source="C1: +60% КУ крио при 4 Гидро/Крио"),
        Buff("crit_value.cryo", lambda ctx: 0.60 if _c1_active(ctx) else 0.0,
             target=TEAM,
             source="C1: +60% КУ крио при 4 Гидро/Крио"),
    ),
    sources=(),
    constellations={
        1: Constellation(number=1, name="C1"),
        2: Constellation(
            number=2, name="C2",
            buffs=(Buff("flat_dmg.cryo", _cold_dish, target=TEAM,
                        requires=(ESCOFFIER_C2,),
                        source="C2: +240% ATK к крио-удару"),),
        ),
        3: Constellation(
            number=3, name="C3",
            patches={"E": _c3_e, "Frosty Parfait": _c3_parfait,
                     "Surging Blade": _c3_blade},
        ),
        4: Constellation(number=4, name="C4"),
        5: Constellation(
            number=5, name="C5",
            patches={"Q": _c5_q},
        ),
        6: Constellation(
            number=6, name="C6",
            sources=(
                elemental("Special-Grade Frosty Parfait", "atk",
                          SPECIAL_PARFAIT_MV, "cryo", "skill",
                          [occ(6, OFF)]),
            ),
        ),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. Крио-саппорт.",
)

ESCOFFIER_COMBO_DICT = {
    "e_no_q": with_rotation(
        ESCOFFIER_KIT,
        sources=(
            elemental("E", "atk", E_MV, "cryo", "skill", [occ(1, ON)]),
            elemental("Frosty Parfait", "atk", PARFAIT_MV, "cryo", "skill",
                      [occ(12, OFF,NOBLE), occ(8, ON)]),
            elemental("Surging Blade", "atk", BLADE_MV, "cryo", "skill",
                      [occ(2, OFF)]),
        ),
    ),
}
