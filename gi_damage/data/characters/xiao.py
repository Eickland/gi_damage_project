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

FEATHERED_FIGHT_MV = 4.5

E_TIME = 0.4
BURST_TIME = 1.0
PLUNGE_TIME = 1.19

BANE_OF_EVIL_BUFF = 0.952
BANE_OF_EVIL_BUFF_C5 = 1.0885

FEATHERED_FIGHT_C6_MV = 1.8

def _xiao_burst_buff(ctx) -> float:
    c = ctx.owner_constellation()
    if c >= 5:
        return BANE_OF_EVIL_BUFF_C5
    return BANE_OF_EVIL_BUFF

def _xiao_plunge_collision_mp(ctx) -> float:
    return 1.2 if ctx.has(ENLIGHTENED_RESONANCE) else 1


def _xiao_collision_mv(ctx) -> float:
    return PLUNGE_COLLISION_MV * _xiao_plunge_collision_mp(ctx)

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
        Buff("dmg_bonus.plunge", _xiao_burst_buff, target=SELF, requires=(ON,),
             source="Bane of All Evil"),
        Buff("dmg_bonus.skill", 0.15, target=SELF, requires=(ON,HEAVEN_FALL_1,),
             source="Dissolution Eon: Heaven Fall +15%"),
        Buff("dmg_bonus.skill", 0.30, target=SELF, requires=(ON,HEAVEN_FALL_2,),
             source="Dissolution Eon: Heaven Fall 30%"),
        Buff("dmg_bonus.skill", 0.45, target=SELF, requires=(ON,HEAVEN_FALL_3,),
             source="Dissolution Eon: Heaven Fall 45%"),
    ),
    sources=(),
    constellations={
        1: Constellation(
            name="Dissolution Eon: Destroyer of Worlds",number=1,
        ),
        2: Constellation(
            name="Annihilation Eon: Blossom of Kaleidos",number=2,
            buffs=(Buff(S.CRIT_DMG, 0.70, target=SELF, requires=(ON,),
                        source="Dissolution Eon: Heaven Fall +15%"),
                    Buff(S.CRIT_VALUE, 0.70, target=SELF, requires=(ON,),
                        source="Dissolution Eon: Heaven Fall +15% (CV)"),
                        ),
        ),
        3: Constellation(
            name="Conqueror of Evil: Wrath Deity",number=3,
            patches = {"Lemniscatic": lambda src: replace(src, mv=E_MV_C3)},
        ),
        5: Constellation(
            name="Evolution Eon: Origin of Ignorance",number=5,
        ),
        6: Constellation(
            name="Conqueror of Evil: Guardian Yaksha",number=6,
            sources = (elemental("Feathered Fight C6","atk",FEATHERED_FIGHT_C6_MV,"anemo","plunge",
                                          [occ(3,ON,TTDS,PLUNGE,BANEWARD),]),)
        ),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. ДД от падающих атак.",
    )

XIAO_COMBO_DICT = {
    "2e_10p_accord" : with_rotation(XIAO_KIT,
                            sources=(
                                elemental("Lemniscatic","atk",E_MV,"anemo","skill",
                                          [occ(1,ON,TTDS,HURRICANE_GUARD),
                                           occ(1,ON,HEAVEN_FALL_1,TTDS)]),
                                elemental("Whirlwind Plunge","atk",HIGH_PLUNGE_MV,"anemo","plunge",
                                          [occ(6,ON,TTDS,PLUNGE,CLEANSING,XIANYUN_FLAT_PLUNGE_BUFF,HURRICANE_GUARD),
                                           occ(2,ON,TTDS,PLUNGE,HURRICANE_GUARD),
                                           occ(2,ON,PLUNGE,HURRICANE_GUARD)]),
                                elemental("Whirlwind Plunge collision","atk",_xiao_collision_mv,"anemo","plunge",
                                          [occ(6,ON,TTDS,PLUNGE,BANEWARD),
                                           occ(2,ON,TTDS,PLUNGE,XIANYUN_FLAT_PLUNGE_BUFF),
                                           occ(2,ON,PLUNGE)]),
                                elemental("Feathered Fight","atk",FEATHERED_FIGHT_MV,"anemo","plunge",
                                          [occ(3,ON,TTDS,PLUNGE,BANEWARD),]),
                            ),
                            constellation_patches={
                                3: {"Lemniscatic": lambda src: replace(src, mv=E_MV_C3)},
})}
    
XIAO_ROTATION_TIMES = {
    "2e_10p_accord":10*PLUNGE_TIME+1*BURST_TIME+2*E_TIME
}
