"""Сяо — Анемо, копейщик, 5★, Ли Юэ."""

from __future__ import annotations
from dataclasses import replace


from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

XIAO_NAME = "Сяо"
RARITY = 5
C0_COST = 1

E_MV = 4.5504*1.5
E_MV_C3 = 5.372*1.5

HIGH_PLUNGE_MV = 4.0402             # талант 10, высокое падение
PLUNGE_COLLISION_MV = 1.6176

E_TIME = 0.4
BURST_TIME = 1.0
PLUNGE_TIME = 1.19

BANE_OF_EVIL_BUFF = 0.952
BANE_OF_EVIL_BUFF_C3 = 1.0885 

def _xiao_burst_buff(ctx) -> float:
    c = ctx.owner_constellation()
    if c >= 3:
        return BANE_OF_EVIL_BUFF_C3
    return BANE_OF_EVIL_BUFF

def _xiao_skill_buff(uses: int) -> float:
    return uses*0.15

XIAO_KIT = Character(
    name=XIAO_NAME,
    element="anemo",
    weapon_type="polearm",
    faction=LIYUE,
    enlightened=True,
    default_field=ON,
    crit_mode="balance",
    support_stats=(S.ATK_PCT, S.BASE_ATK),
    stats={
        S.BASE_HP: 12736.0,
        S.BASE_ATK: 349.0,
        S.BASE_DEF: 799.0,
        S.CRIT_VALUE: 0.984,
    },
    buffs=(
        Buff(S.DMG_BONUS, 0.225, target=SELF, requires=(ON,),
             source="Conqueror of Evil: Tamer of Demons"),
        Buff(S.DMG_BONUS, _xiao_burst_buff, target=SELF, requires=(ON,PLUNGE,),
             source="Bane of All Evil"),
        Buff("dmg_bonus.skill", _xiao_skill_buff, target=SELF, requires=(ON,),
             source="Dissolution Eon: Heaven Fall"),
    ),
    sources=(),
    constellations={
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. ДД от падающих атак.",
    )