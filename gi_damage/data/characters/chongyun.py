"""Чун Юнь — Крио, двуручник, 4★, Ли Юэ."""

from __future__ import annotations
from dataclasses import replace

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

CHONGYUN_NAME = "Чун Юнь"
RARITY = 4
C0_COST = 0

NA_MV = [1.3838, 1.2478, 1.5878, 2.009]

SKILL_MV = 3.0967
SKILL_MV_C3 = 3.6558

BURST_MV = 2.5632
BURST_MV_C5 = 3.026

C1_ICE_UNLEASH_MV = 0.5

CHONGYUN_KIT = Character(
    name=CHONGYUN_NAME,
    element="cryo",
    weapon_type="claymore",
    faction=LIYUE,
    enlightened=True,
    default_field=ON,
    crit_mode="balance",
    support_stats=(S.ATK_PCT,),
    stats={
        S.BASE_HP: 10984.0,
        S.BASE_ATK: 223.0,
        S.BASE_DEF: 648.0,
        S.CRIT_VALUE: 0.6,
        S.ATK_PCT: 0.24,
    },
    buffs=(
        Buff("res_reduction.cryo", 0.1,target=TEAM,requires=(LAYERED_FROST,),
             source="Пассивка Чун Юнь: -10% крио RES для команды после применения навыка"),
        Buff("dmg_bonus.skill",1, target=SELF, requires=(ENLIGHTENED_RESONANCE,),
             source="Пассивка Чун Юнь: +100% урона навыка при наличии резонанса фракции"),

    ),
    sources=(),
    constellations={
        1: Constellation(number=1,name="C1",
                                            ),

        3: Constellation(number=3,name="C3",
                         patches={
                             "Layered Frost": lambda s: replace(s, mv=SKILL_MV_C3),
                             "Enlightenment: Overbalanced": lambda s: replace(
                                 s, mv=0.4 * SKILL_MV_C3),
                         }),

        5: Constellation(number=5,name="C5",
                         patches={"Cloud-Parting Star":lambda s: replace(s, mv=(BURST_MV_C5))}),

        6: Constellation(number=6,name="C6",
                         buffs=(Buff(S.CRIT_DMG, 0.6, target=SELF, requires=(ENLIGHTENED_RESONANCE,),
                                     source="C6: +60% Крит урона при наличии резонанса фракции"),
                                Buff(S.CRIT_VALUE, 0.6, target=SELF, requires=(ENLIGHTENED_RESONANCE,),
                                     source="C6: +60% Крит урона при наличии резонанса фракции"),
                                Buff("dmg_bonus.burst",0.15,target=SELF,
                                     source="Rally of Four Blades")),
        )
    }
)

CHONGYUN_COMBO_DICT = {
    "4nd3": with_rotation(CHONGYUN_KIT, 
                            sources=(
                                elemental("N1 Demonbane", "atk", NA_MV[0], "cryo", "normal",
                                          [occ(1, ON, LAYERED_FROST, TTDS,CLEANSING),
                                           occ(2, ON, LAYERED_FROST, TTDS,BANEWARD,THEOSIS),]),
                                elemental("N2 Demonbane", "atk", NA_MV[1], "cryo", "normal",
                                          [occ(1, ON, LAYERED_FROST, TTDS,CLEANSING,THEOSIS),
                                           occ(2, ON, LAYERED_FROST, TTDS,BANEWARD,THEOSIS),]),
                                elemental("N3 Demonbane", "atk", NA_MV[2], "cryo", "normal",
                                          [occ(1, ON, LAYERED_FROST, TTDS,CLEANSING,THEOSIS),
                                           occ(2, ON, LAYERED_FROST, TTDS,BANEWARD,THEOSIS),]),
                                elemental("N4 Demonbane", "atk", NA_MV[3], "cryo", "normal",
                                          [occ(1, ON,CLEANSING,THEOSIS),
                                           occ(2, ON,THEOSIS),]),
                                elemental("Layered Frost", "atk", SKILL_MV, "cryo", "skill",
                                          [occ(1, ON,TTDS,CLEANSING),]),
                                elemental("Enlightenment: Overbalanced", "atk", 0.4*SKILL_MV, "cryo", "skill",
                                          [occ(3, ON,TTDS, LAYERED_FROST,THEOSIS),]),
                                elemental("Cloud-Parting Star", "atk", BURST_MV, "cryo", "burst",
                                          [occ(1, ON,TTDS, LAYERED_FROST),]),
                            ),
                            constellation_sources={
                                        1:(elemental("Ice Unleashed", "atk", C1_ICE_UNLEASH_MV, "cryo", "normal",
                                          [occ(8, ON, LAYERED_FROST, TTDS,THEOSIS),
                                           occ(4, ON,CLEANSING,THEOSIS),]),),
                            },
                            constellation_patches={
                                6:{"Cloud-Parting Star":lambda s: replace(s,occurrences=[
                                    occ(2, ON,TTDS, LAYERED_FROST)
                                ])
                                }
                            }

    )
                            
}

CHONGYUN_ROTATION_TIMES = {
    "4nd3":13.2
}
