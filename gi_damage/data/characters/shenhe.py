"""Шэнь Хэ — Крио, древковое, 5★, Ли Юэ."""

from __future__ import annotations

from dataclasses import replace

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

SHENHE_NAME = "Шэнь Хэ"
RARITY = 5
C0_COST = 1

TAP_MV = 2.51
HOLD_MV = 3.398
Q_MV = 1.81
Q_TICK_MV = 0.596
Q_TICKS = 12
QUILL_MV = 0.822
QUILL_MV_C3 = 0.970
TAP_MV_C3 = 2.96
HOLD_MV_C3 = 4.012
Q_MV_C5 = 2.14
Q_TICK_MV_C5 = 0.704

SHENHE_TIME = 2.8


def _liyue_count(ctx) -> int:
    return sum(1 for name in ctx.elements()
               if ctx.faction(name) == LIYUE)


def _quill(ctx) -> float:
    mv = QUILL_MV_C3 if ctx.owner_constellation() >= 3 else QUILL_MV
    return mv * ctx.own("atk")


def _c3_tap(src):
    return replace(src, mv=TAP_MV_C3)


def _c3_hold(src):
    return replace(src, mv=HOLD_MV_C3)


def _c5_q(src):
    return replace(src, mv=Q_MV_C5)


def _c5_tick(src):
    return replace(src, mv=Q_TICK_MV_C5)


def _enlightened_atk(ctx) -> float:
    return 0.30 if _liyue_count(ctx) >= 2 else 0.0


SHENHE_KIT = Character(
    name=SHENHE_NAME,
    element="cryo",
    weapon_type="polearm",
    faction=LIYUE,
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.ATK_PCT, S.BASE_ATK),
    stats={
        S.BASE_HP: 12993.0,
        S.BASE_ATK: 304.0,
        S.BASE_DEF: 830.0,
        S.ATK_PCT: 0.288,
        S.CRIT_VALUE: 0.6,
    },
    buffs=(
        # Талант «Призыв духа»: +15% урона всем.
        Buff(S.DMG_BONUS, 0.15, target=TEAM,
             source="Призыв духа: +15% урона отряду"),
        # Пассивка Q: +15% крио урона активному.
        Buff("dmg_bonus.cryo", 0.15, target=TEAM,
             requires=(ON, SHENHE_Q),
             source="Таинство освобождения: +15% крио урона активному"),
        Buff("res_reduction.cryo", 0.15, target=TEAM,
             requires=(SHENHE_Q,),
             source="Таинство освобождения: -15% крио RES"),
        Buff("res_reduction.physical", 0.15, target=TEAM,
             requires=(SHENHE_Q,),
             source="Таинство освобождения: -15% физ. RES"),
        # Ледяные перья: +82.2% ATK Шэнь Хэ к крио-ударам.
        Buff("flat_dmg.cryo", _quill, target=TEAM,
             requires=(SHENHE_QUILL,),
             source="Ледяное перо: +82.2% ATK к крио-удару"),
        # Просветление: гидро-удары Просветлённых тоже тратят перья.
        Buff("flat_dmg.hydro", _quill, target=TEAM,
             requires=(ENLIGHTENED, SHENHE_QUILL),
             source="Слово талисмана: +82.2% ATK к гидро-удару"),
        Buff(S.ATK_PCT, _enlightened_atk, target=SELF,
             source="Слово талисмана: +30% ATK Шэнь Хэ"),
    ),
    sources=(),
    constellations={
        1: Constellation(number=1, name="C1"),
        2: Constellation(
            number=2, name="C2",
            buffs=(
                Buff("crit_dmg.cryo", 0.15, target=TEAM,
                     requires=(ON, SHENHE_Q),
                     source="C2: +15% КУ крио активному в поле Q"),
                Buff("crit_value.cryo", 0.15, target=TEAM,
                     requires=(ON, SHENHE_Q),
                     source="C2: +15% КУ крио активному в поле Q"),
                Buff(S.DMG_BONUS,
                     lambda ctx: 0.60 if _liyue_count(ctx) >= 2 else 0.0,
                     target=TEAM,
                     source="Обряд единения: +60% урона после E"),
            ),
        ),
        3: Constellation(
            number=3, name="C3",
            patches={"E (tap)": _c3_tap, "E (hold)": _c3_hold},
        ),
        4: Constellation(
            number=4, name="C4",
            buffs=(Buff("dmg_bonus.skill", 0.50, target=SELF,
                        source="C4: +50% урона E (среднее)"),),
        ),
        5: Constellation(
            number=5, name="C5",
            patches={"Q": _c5_q, "Q (periodic)": _c5_tick},
        ),
        6: Constellation(number=6, name="C6"),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. Крио-саппорт Ли Юэ.",
)

SHENHE_COMBO_DICT = {
    "support": with_rotation(
        SHENHE_KIT,
        sources=(
            elemental("E (tap)", "atk", TAP_MV, "cryo", "skill",
                      [occ(1, ON)]),
            elemental("Q", "atk", Q_MV, "cryo", "burst", [occ(1, ON)]),
            elemental("Q (periodic)", "atk", Q_TICK_MV, "cryo", "burst",
                      [occ(Q_TICKS, ON)]),
        ),
    ),
}
