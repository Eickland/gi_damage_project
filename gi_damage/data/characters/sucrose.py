"""
Сахароза
"""

from __future__ import annotations
from dataclasses import replace  # noqa: F401 — для patches= в файлах отрядов

from ...core.buffs import OTHERS, SELF, TEAM, Buff, temp
from ...core.entities import Character, Constellation, with_rotation
from ...core.stats import S
from ..factions import WITCHCRAFT
from ..tags import (DREAM, FACTION_WITCHCRAFT, FROSTGLOW, INST,
                    SUCROSE_PASSIVE, WITCHCRAFT_COVEN, OFF, ON, MIZUKI_C1)
from ...core.sources import elemental, occ, stellar_swirl

#: Ведьмовские пассивки Сахарозы (работают при резонансе Ведьмовства):
#: +5.71428% урона всей команде и ещё +7.14285% ведьмовским персонажам.
HEXEREI_TEAM_DMG = 0.0571428
HEXEREI_WITCH_DMG = 0.0714285

SUCROSE_KIT = Character(
    name="Сахароза",
    element="anemo",
    weapon_type="catalyst",
    faction=WITCHCRAFT,
    default_field=OFF,
    polar_always=1.0,   # стаки Polestar отряду
    crit_mode="balance",
    support_stats=(S.BASE_EM, S.FLAT_EM),   # баффы Сахарозы считаются от её МС
    stats={
        S.BASE_ATK: 170.0,
        S.CRIT_VALUE: 0.6,
        "dmg_bonus.anemo": 0.24,
    },
    buffs=(
        temp(S.FLAT_EM,
             lambda ctx: 0.20 * ctx.stat("Сахароза", "em", ctx.mirror(ON, keep=[INST])),
             INST, target=OTHERS,
             source="Сахароза A4: +20% своего МС отряду"),
        temp(S.BASE_EM, 50.0, (INST,SUCROSE_PASSIVE), target=OTHERS,
             source="+50 МС в окне Инструктора при активации элементальной реакции"),
        # Ведьмовские пассивки: работают только при резонансе Ведьмовства.
        Buff(S.DMG_BONUS, HEXEREI_TEAM_DMG, target=TEAM,
             requires=(WITCHCRAFT_COVEN,),
             source="Ведьмовство Сахарозы: +5.71428% урона всей команде"),
        Buff(S.DMG_BONUS, HEXEREI_WITCH_DMG, target=TEAM,
             requires=(WITCHCRAFT_COVEN, FACTION_WITCHCRAFT),
             source="Ведьмовство Сахарозы: ещё +7.14285% урона "
                    "ведьмовским персонажам"),
    ),
    sources=(),
    note="",
)

SUCROSE_COMBO_DICT = {
    "no_burst_combo" : with_rotation(
        SUCROSE_KIT, sources=(
        elemental("Использование навыка (АТК)", "atk", 3.8016, "anemo", "skill",
                  [occ(2, ON)]),            
        )
    ),
    # Рассеивание гидро: доп. урон взрыва — гидро
    "hydro_burst_combo" : with_rotation(
        SUCROSE_KIT, sources=(
        elemental("Использование навыка (АТК)", "atk", 3.8016, "anemo", "skill",
                  [occ(2, ON)]),
        elemental("Основной переодический урон", "atk", 2.664, "anemo", "burst", [occ(3, OFF, INST)]),
        elemental("Дополнительный переодический урон", "atk", 0.792, "hydro", "burst", [occ(3, OFF, INST)]),)
    ),
    # Рассеивание электро: доп. урон взрыва — электро
    "electro_burst_combo" : with_rotation(
        SUCROSE_KIT, sources=(
        elemental("Использование навыка (АТК)", "atk", 3.8016, "anemo", "skill",
                  [occ(2, ON)]),
        elemental("Основной переодический урон", "atk", 2.664, "anemo", "burst", [occ(3, OFF, INST)]),
        elemental("Дополнительный переодический урон", "atk", 0.792, "electro", "burst", [occ(3, OFF, INST)]),)
    ),
    "cryo_burst_combo" : with_rotation(
        SUCROSE_KIT, sources=(
        elemental("Использование навыка (АТК)", "atk", 3.8016, "anemo", "skill",
                  [occ(2, ON)]),            
        elemental("Основной переодический урон", "atk", 2.664, "anemo", "burst", [occ(3, OFF, INST)]),
        
        elemental("Дополнительный переодический урон", "atk", 0.792, "cryo", "burst", [occ(3, OFF, INST)]),)

    ),    
    # Для отряда Ху Тао/Син Цю/Сахароза/Николь: одна активация навыка
    # и взрыв с 4 тиками + 4 поглощёнными тиками (гидро).
    "vv_q" : with_rotation(
        SUCROSE_KIT, sources=(
        elemental("Использование навыка", "atk", 3.8016, "anemo", "skill",
                  [occ(1, ON)]),
        elemental("Взрыв — основной тик", "atk", 2.664, "anemo", "burst",
                  [occ(4, OFF)]),
        elemental("Взрыв — поглощённый тик (гидро)", "atk", 0.792, "hydro", "burst",
                  [occ(4, OFF)]),
        ),
    ),
    "vv_no_q" : with_rotation(
        SUCROSE_KIT, sources=(
        elemental("Использование навыка", "atk", 3.8016, "anemo", "skill",
                  [occ(1, ON)]),
        ),
    ),
}
