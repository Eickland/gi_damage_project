"""Гань Юй — Крио, лук, 5★, Ли Юэ. Комбо для 2+ Крио."""

from __future__ import annotations
from dataclasses import replace

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

GANYU_NAME = "Гань Юй"
RARITY = 5
C0_COST = 1

E_MV = 2.376
ICE_LOTUS_MV = 2.376
Q_SHARD_MV = 1.264896
ARROW_MV = 2.304
BLOOM_MV = 3.9168
CANON_BLOOM_MV = 2 * BLOOM_MV
Q_MV_C3 = Q_SHARD_MV * 1.14
LOTUS_MV_C5 = ICE_LOTUS_MV * 1.14

GANYU_TIME = 13.5
GANYU_EXTRA_E_TIME = 0.7
GANYU_C2_EXTRA_TIME = 0.7


def _great_unity(ctx) -> float:
    return 0.40 if ctx.has(ENLIGHTENED_RESONANCE) else 0.0


def _c1(ctx) -> float:
    return 1.0 if ctx.owner_constellation() >= 1 else 0.0


def _c4(ctx) -> float:
    return 1.0 if ctx.owner_constellation() >= 4 else 0.0


def _c6(ctx) -> float:
    return 1.0 if ctx.owner_constellation() >= 6 else 0.0


def _c2_atk(ctx) -> float:
    if ctx.owner_constellation() < 2:
        return 0.0
    return 0.50 if ctx.has(ENLIGHTENED_RESONANCE) else 0.0


def _c3_q(src):
    return replace(src, mv=Q_MV_C3)


def _c5_lotus(src):
    return replace(src, mv=LOTUS_MV_C5)

def _heaven_garmony(ctx) -> float:
    return (0.20 if ctx.has(ENLIGHTENED_RESONANCE) and ctx.has(ENLIGHTENED)
            else 0.0)

GANYU_KIT = Character(
    name=GANYU_NAME,
    element="cryo",
    weapon_type="bow",
    faction=LIYUE,
    enlightened=True,
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.ATK_PCT,),
    stats={
        S.BASE_HP: 9797.0,
        S.BASE_ATK: 335.0,
        S.BASE_DEF: 630.0,
        S.CRIT_VALUE: 0.984,
    },
    buffs=(
        # A1: последующие Стрелы/Цветения +20% КШ.
        Buff(S.CRIT_RATE, 0.20, target=SELF, requires=(FROSTFLAKE,),
             source="Undivided Heart: +20% КШ Стрелам инея"),
        Buff(S.CRIT_VALUE, 0.40, target=SELF, requires=(FROSTFLAKE,),
             source="Undivided Heart: +20% КШ Стрелам инея (CV)"),
        # C1: -15% крио RES.
        Buff("res_reduction.cryo", lambda ctx: 0.15 * _c1(ctx),
             target=TEAM, requires=(FROSTFLAKE,),
             source="C1: -15% крио RES от Стрелы инея"),
        # C1: +60% урона Цветения в Q.
        Buff("dmg_bonus.bloom", lambda ctx: 0.60 * _c1(ctx), target=SELF,
             source="C1: +60% урона Цветения в зоне Q"),
        # C4: среднее +32% урона по цели в Q.
        Buff(S.DMG_BONUS, lambda ctx: 0.32 * _c4(ctx), target=SELF,
             source="C4: +32% урона в среднем по цели в Q"),
        # C2 Accord: +50% ATK при резонансе Ли Юэ.
        Buff(S.ATK_PCT, _c2_atk, target=SELF,
             source="C2 Accord: +50% ATK"),
        # C6 Accord: +60% КУ первой Стреле и её Цветению.
        Buff(S.CRIT_DMG, lambda ctx: 0.60 * _c6(ctx), target=SELF,
             requires=(C6,),
             source="C6 Accord: +60% КУ первой Стреле"),
        Buff(S.CRIT_VALUE, lambda ctx: 0.60 * _c6(ctx), target=SELF,
             requires=(C6,),
             source="C6 Accord: +60% КУ первой Стреле"),
        # Q 2+ Крио: +10% урона осколков каждые 3 с, в среднем +35%.
        Buff("dmg_bonus.burst", 0.35, target=SELF,
             source="Q: +35% урона осколков в среднем"),
        Buff("dmg_bonus.cryo", 0.2, target=TEAM,
             source="+20% крио урона"),
        Buff(S.DMG_BONUS, _heaven_garmony, target=TEAM,
             source="+20% урона просветленным"),
        # Великое единение.
        Buff(S.CRIT_DMG, _great_unity, target=SELF,
             source="Великое единение: +40% крит. урона"),
        Buff(S.CRIT_VALUE, _great_unity, target=SELF,
             source="Великое единение: +40% крит. урона"),
    ),
    sources=(),
    constellations={
        1: Constellation(number=1, name="C1"),
        2: Constellation(
            number=2, name="C2",
            sources=(
                elemental("Ice Lotus (C2)", "atk", ICE_LOTUS_MV, "cryo",
                          "skill", [occ(2, ON)]),
                elemental("Canon Bloom (C2)", "atk", CANON_BLOOM_MV,
                          "cryo", "charged",
                          [occ(1, ON, FROSTFLAKE, BLOOM)],
                          extra_tags=(FROSTFLAKE, BLOOM)),
            ),
        ),
        3: Constellation(number=3, name="C3",
                         patches={"Q": _c3_q}),
        4: Constellation(number=4, name="C4"),
        5: Constellation(number=5, name="C5",
                         patches={"Ice Lotus": _c5_lotus,
                                  "Ice Lotus (C2)": _c5_lotus}),
        6: Constellation(number=6, name="C6"),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. Крио-ДД Ли Юэ.",
)

GANYU_COMBO_DICT = {
    "cryo2_c6": with_rotation(
        GANYU_KIT,
        sources=(
            elemental("Ice Lotus", "atk", ICE_LOTUS_MV, "cryo", "skill",
                      [occ(4, ON)]),
            elemental("Ice Lotus (extra E)", "atk", ICE_LOTUS_MV, "cryo",
                      "skill", [occ(2, ON)]),
            elemental("Q", "atk", Q_SHARD_MV, "cryo", "burst",
                      [occ(19, ON)]),
            elemental("Frostflake Arrow", "atk", ARROW_MV, "cryo", "charged",
                      [occ(4, ON, FROSTFLAKE, C6),
                       occ(3.75, ON, FROSTFLAKE)],
                      extra_tags=(FROSTFLAKE,)),
            elemental("Frostflake Bloom", "atk", BLOOM_MV, "cryo", "charged",
                      [occ(4, ON, FROSTFLAKE, BLOOM, C6),
                       occ(3.75, ON, FROSTFLAKE, BLOOM)],
                      extra_tags=(FROSTFLAKE, BLOOM)),
            # 2 стака Канона: по 200% от исходного Цветения.
            elemental("Canon Bloom", "atk", CANON_BLOOM_MV, "cryo", "charged",
                      [occ(2, ON, FROSTFLAKE, BLOOM)],
                      extra_tags=(FROSTFLAKE, BLOOM)),
        ),
    ),
    # C5 и ниже: 5 E-заряженных стрел + одна дополнительная E.
    "cryo2_c5": with_rotation(
        GANYU_KIT,
        sources=(
            elemental("Ice Lotus", "atk", ICE_LOTUS_MV, "cryo", "skill",
                      [occ(4, ON)]),
            elemental("Ice Lotus (extra E)", "atk", ICE_LOTUS_MV, "cryo",
                      "skill", [occ(2, ON)]),
            elemental("Q", "atk", Q_SHARD_MV, "cryo", "burst",
                      [occ(18, ON)]),
            elemental("Frostflake Arrow", "atk", ARROW_MV, "cryo", "charged",
                      [occ(6, ON, FROSTFLAKE)],
                      extra_tags=(FROSTFLAKE,)),
            elemental("Frostflake Bloom", "atk", BLOOM_MV, "cryo", "charged",
                      [occ(6, ON, FROSTFLAKE, BLOOM)],
                      extra_tags=(FROSTFLAKE, BLOOM)),
            elemental("Canon Bloom", "atk", CANON_BLOOM_MV, "cryo", "charged",
                      [occ(2, ON, FROSTFLAKE, BLOOM)],
                      extra_tags=(FROSTFLAKE, BLOOM)),
        ),
    ),
}
