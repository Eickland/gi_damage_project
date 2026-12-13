"""Фишль — Электро, лук, 4★, Мондштадт/Ведьмовство."""

from __future__ import annotations

from ...core.buffs import TEAM, Buff, SELF
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import WITCHCRAFT
from ..tags import *

FISCHL_NAME = "Фишль"
RARITY = 4
C0_COST = 0


FISCHL_KIT = Character(
    name=FISCHL_NAME,
    element="electro",
    weapon_type="bow",
    faction=WITCHCRAFT,
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.ATK_PCT, S.BASE_EM),
    stats={
        S.BASE_HP: 9189.0,
        S.BASE_ATK: 244.0,
        S.BASE_DEF: 594.0,
        S.ATK_PCT: 0.24,
        S.CRIT_VALUE: 0.6,
    },
    buffs=(
        Buff(S.ATK_PCT, 0.225, target=TEAM, requires=(ON,),
             source="Ведьмовской ритуал: +22.5% ATK после Перегрузки"),
        Buff(S.BASE_EM, 90.0, target=TEAM, requires=(ON,),
             source="Ведьмовской ритуал: +90 МС после Заряжен"),
        Buff(S.ATK_PCT, 0.225, target=SELF,
             source="Ведьмовской ритуал: +22.5% ATK после Перегрузки"),
        Buff(S.BASE_EM, 90.0, target=SELF,
             source="Ведьмовской ритуал: +90 МС после Заряжен"),
    ),
    sources=(),
    constellations={
        1: Constellation(number=1, name="C1"),
        2: Constellation(number=2, name="C2"),
        3: Constellation(number=3, name="C3"),
        4: Constellation(number=4, name="C4"),
        5: Constellation(number=5, name="C5"),
        6: Constellation(number=6, name="C6",
                             buffs=(
        Buff(S.ATK_PCT, 0.75*0.225, target=TEAM, requires=(ON,),
             source="Ведьмовской ритуал: +45% ATK после Перегрузки"),
        Buff(S.BASE_EM, 0.75*90.0, target=TEAM, requires=(ON,),
             source="Ведьмовской ритуал: +180 МС после Заряжен"),
        Buff(S.ATK_PCT, 0.75*0.225, target=SELF,
             source="Ведьмовской ритуал: +22.5% ATK после Перегрузки"),
        Buff(S.BASE_EM, 0.75*90.0, target=SELF,
             source="Ведьмовской ритуал: +90 МС после Заряжен"),
    ),),
    },
    note="Эпический персонаж (4★), C0 бесплатен. Электро-саппорт.",
)

FISCHL_COMBO_DICT = {
    "support": with_rotation(
        FISCHL_KIT,
        sources=(
            elemental("Oz (E)", "atk", 1.5984, "electro", "skill",
                      [occ(6, OFF)]),
            elemental("Oz (Q)", "atk", 1.5984, "electro", "burst",
                      [occ(5.5, OFF)]),
            elemental("C6: Coordinated Attack", "atk", 0.30, "electro",
                      "skill", [occ(18.5, OFF)]),
            elemental("A4: Thundering Retribution", "atk", 0.80, "electro",
                      "skill", [occ(10.17, OFF)]),
            elemental("C1: Gaze of the Deep", "atk", 0.22, "electro",
                      "skill", [occ(1.5, OFF)]),
            elemental("E", "atk", 2.0779, "electro", "skill",
                      [occ(0.5, ON)]),
            elemental("Q", "atk", 3.744, "electro", "burst",
                      [occ(0.5, ON)]),
            elemental("Oz (Summon)", "atk", 2.0779, "electro", "skill",
                      [occ(0.5, ON)]),
            elemental("C4", "atk", 2.22, "electro", "burst",
                      [occ(0.5, ON)]),
            elemental("N1", "atk", 0.50, "physical", "normal",
                      [occ(1.5, ON)]),
        ),
    ),
}
