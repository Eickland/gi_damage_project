"""Янь Фэй — Пиро, каталистка, 4★, Ли Юэ."""

from __future__ import annotations
from dataclasses import replace

from gi_damage.core.reactions import VAPORIZE_PYRO


from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

YANFEI_NAME = "Янь Фэй"
RARITY = 4
C0_COST = 6

SKILL_MV = 3.0528
SKILL_MV_C3 = 3.604

BURST_MV = 3.2832
BURST_MV_C5 = 3.876

CA_BURST_BONUS = 0.544
CA_BURST_BONUS_C5 = 0.622

NA1_MV = 1.0501
NA2_MV = 0.9383
NA3_MV = 1.3682

CA1_MV = 1.5999
CA2_MV = 1.8822
CA3_MV = 2.1646
CA4_MV = 2.4469
CA5_MV = 2.7292

BLAZING_EYE_MV = 0.8

def _yanfei_a1_bonus(crimson_count: int,) -> float:

    return crimson_count * 0.05

def _yanfei_ca_mp(ctx) -> float:
    return 2.4 #TODO: сделать активцию только при резонансе (enlightened_resonance), а не всегда


YANFEI_KIT = Character(
    name=YANFEI_NAME,
    element="pyro",
    weapon_type="catalyst",
    faction=LIYUE,
    enlightened=True,
    default_field=ON,
    crit_mode="balance",
    support_stats=(S.ATK_PCT, S.BASE_ATK),
    multipliers={"yanfei_enlightened_resonance": _yanfei_ca_mp},
    stats={
        S.BASE_HP: 9352.0,
        S.BASE_ATK: 240.0,
        S.BASE_DEF: 587.0,
        S.CRIT_VALUE: 0.6,
        "dmg_bonus.pyro": 0.24,
    },
    buffs=(
        Buff("dmg_bonus.pyro", 0.3, target=SELF, requires=(ON,ENLIGHTENED_RESONANCE),
             source="Enlightenment: Oathflame"),
    ),
    sources=(),
    constellations={
        3: Constellation(
            name="Samadhi Fire-Forged",number=3,
            patches = {"Signed Edict": lambda src: replace(src, mv=SKILL_MV_C3)},
        ),
        6: Constellation(
            name="Extra Clause",number=6,
            buffs=(Buff("crit_rate.charged", 0.10, target=SELF, requires=(ON,),),
                    Buff("crit_value.charged", 0.20, target=SELF, requires=(ON,),),
                        ),
        ),

    },
    note="Эпический персонаж (4★), C6 стоит 0 кост. ДД от заряженных атак.",
    )

YANFEI_COMBO_DICT = {
    "n2_ca_6":with_rotation(YANFEI_KIT,
                            sources=(
                                elemental("Signed Edict","atk",SKILL_MV,"pyro",
                                          kind="skill",occurrences=[occ(1,ON,TTDS,CLEANSING,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO)]),

                                elemental("Seal of Approval N1","atk",NA1_MV,"pyro",
                                          kind="normal",occurrences=[occ(2,ON,TTDS,BANEWARD,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO),
                                                                        occ(4,ON,TTDS,NOBLE,)]),

                                elemental("Seal of Approval N2","atk",NA2_MV,"pyro",
                                          kind="normal",occurrences=[occ(1,ON,TTDS,CLEANSING,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO),
                                                                        occ(4,ON,TTDS,)]),


                                elemental("Seal of Approval С4","atk",CA4_MV,"pyro",
                                          kind="charged",occurrences=[occ(1,ON,TTDS,CLEANSING,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO)],
                                                                        extra_scaling=(("dmg_bonus.pyro",_yanfei_a1_bonus(4)),),
                                                                        multipliers=("yanfei_enlightened_resonance",)),

                                elemental("Seal of Approval С2","atk",CA2_MV,"pyro",
                                          kind="charged",occurrences=[occ(3,ON,TTDS,CLEANSING,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO,),
                                                                        occ(1,ON,TTDS,BANEWARD,NOBLE,),
                                                                        occ(1,ON,BANEWARD,amplifying=VAPORIZE_PYRO)],
                                                                        extra_scaling=(("dmg_bonus.pyro",_yanfei_a1_bonus(2)),),
                                                                         multipliers=("yanfei_enlightened_resonance",)),

                                elemental("Blazing Eye","atk",BLAZING_EYE_MV,"pyro",
                                          kind="charged",occurrences=[occ(5,ON,TTDS,NOBLE,)],
                                                                        extra_scaling=(("dmg_bonus.pyro",_yanfei_a1_bonus(2)),),
                                                                         multipliers=("yanfei_enlightened_resonance",)),)),


    "n2_ca_7":with_rotation(YANFEI_KIT,
                             sources=(
                                elemental("Signed Edict","atk",SKILL_MV,"pyro",
                                          kind="skill",occurrences=[occ(1,ON,TTDS,CLEANSING,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO)]),

                                elemental("Seal of Approval N1","atk",NA1_MV,"pyro",
                                          kind="normal",occurrences=[occ(2,ON,TTDS,BANEWARD,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO),
                                                                        occ(5,ON,TTDS,NOBLE,)]),

                                elemental("Seal of Approval N2","atk",NA2_MV,"pyro",
                                          kind="normal",occurrences=[occ(1,ON,TTDS,CLEANSING,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO),
                                                                        occ(5,ON,TTDS,)]),


                                elemental("Seal of Approval С4","atk",CA4_MV,"pyro",
                                          kind="charged",occurrences=[occ(1,ON,TTDS,CLEANSING,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO)],
                                                                        extra_scaling=(("dmg_bonus.pyro",_yanfei_a1_bonus(4)),),
                                                                        multipliers=("yanfei_enlightened_resonance",)),

                                elemental("Seal of Approval С2","atk",CA2_MV,"pyro",
                                          kind="charged",occurrences=[occ(3,ON,TTDS,CLEANSING,NOBLE,
                                                                        amplifying=VAPORIZE_PYRO,),
                                                                        occ(1,ON,TTDS,BANEWARD,NOBLE,),
                                                                        occ(1,ON,BANEWARD,amplifying=VAPORIZE_PYRO),
                                                                        occ(1,ON,amplifying=VAPORIZE_PYRO)],
                                                                        extra_scaling=(("dmg_bonus.pyro",_yanfei_a1_bonus(2)),),
                                                                         multipliers=("yanfei_enlightened_resonance",)),

                                elemental("Blazing Eye","atk",BLAZING_EYE_MV,"pyro",
                                          kind="charged",occurrences=[occ(5,ON,TTDS,NOBLE,),
                                                                      occ(1,ON,)],
                                                                        extra_scaling=(("dmg_bonus.pyro",_yanfei_a1_bonus(2)),),
                                                                         multipliers=("yanfei_enlightened_resonance",)),))
                            
}

YANFEI_ROTATION_TIMES = {
    "n2_ca_6": 11,
    "n2_ca_7": 11.9,
}