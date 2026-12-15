"""
Син Цю — гидро, одноручный меч. Эпический персонаж (4★), саппорт.

Фракция: Ли Юэ.

База: HP 10 222, АТК 202, ЗЩ 758, +24% АТК за возвышение,
крит-вэлью 0.6 (5% КШ / 50% КУ).

Навык «Гухуа: Завеса дождя» — два удара гидро:
    1-й — 302.4% АТК, 2-й — 344.16% АТК.
Взрыв «Гухуа: Радужная стойка» — Мечи дождя, 97.69% АТК за удар.

Пассивка «Красивый почерк»: +20% гидро урона.
Созвездия:
    C2 — −15% гидро сопротивления противников;
    C3 — уровень взрыва +3: Меч дождя 115.33%;
    C4 — урон навыка +50% (dmg_bonus);
    C5 — уровень навыка +3: 357% + 406.3%;
    C6 — Мечи дождя идут волнами 2 → 3 → 5: в среднем в 4/3 раза больше
         ударов, чем без C6; первая волна из 5 мечей восстанавливает 3 энергии.
         В проекте энергия не моделируется, поэтому учитывается только
         прирост числа Мечей дождя.
C1 не добавлен: в задании его не было.

Комбо для отряда с Изумрудной тенью — XINGQIU_COMBO_DICT["vv_burst_combo"].
Имена источников для C3/C5 заданы константами ниже: комбо использует их,
поэтому патчи созвездий находят источник.
"""

from __future__ import annotations
from dataclasses import replace  # noqa: F401 — для patches= в файлах отрядов

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

XINGQIU_NAME = "Син Цю"

#: Эпический (4★) персонаж: C0 бесплатен (кост не стоит).
RARITY = 4
C0_COST = 0

# --------------------------------------------------------------------------- #
#  Множители талантов                                                          #
# --------------------------------------------------------------------------- #
SKILL_1_MV, SKILL_2_MV = 3.024, 3.4416
SKILL_1_MV_C5, SKILL_2_MV_C5 = 3.57, 4.063
RAIN_SWORD_MV = 0.9769
RAIN_SWORD_MV_C3 = 1.1533

C2_HYDRO_RES = 0.15
C4_SKILL_DMG = 0.50
HYDRO_DMG_PASSIVE = 0.20

#: Имена источников: на них ссылаются патчи C3 и C5.
SKILL_HIT_1_NAME = "Гухуа: Завеса дождя — 1-й удар"
SKILL_HIT_2_NAME = "Гухуа: Завеса дождя — 2-й удар"
RAIN_SWORD_NAME = "Гухуа: Радужная стойка — Меч дождя"
RAIN_SWORD_CLEANSING_NAME = "Гухуа: Радужная стойка — Меч дождя (Очищение)"


def _c6_rain_swords(src):
    """C6: волны 2→3→5 дают в среднем в 4/3 раза больше Мечей дождя.

    Без C6 волны чередуются 2→3→2→3… (в среднем 2.5 меча),
    с C6 — 2→3→5→2… (в среднем 10/3 меча), отношение ровно 4/3.
    """
    return replace(src, occurrences=[
        replace(o, count=o.count * 4.0 / 3.0) for o in src.occurrences
    ])


XINGQIU_KIT = Character(
    name=XINGQIU_NAME,
    element="hydro",
    weapon_type="sword",
    faction=LIYUE,
    enlightened=False,
    default_field=OFF,
    crit_mode="balance",
    stats={
        S.BASE_HP: 10222.0,
        S.BASE_ATK: 202.0,
        S.BASE_DEF: 758.0,
        S.ATK_PCT: 0.24,
        S.CRIT_VALUE: 0.6,
    },
    buffs=(
        Buff("dmg_bonus.hydro", HYDRO_DMG_PASSIVE, target=SELF,
             source="Красивый почерк: +20% гидро урона"),
    ),
    sources=(),
    constellations={
        2: Constellation(
            number=2, name="C2",
            buffs=(
                Buff("res_reduction.hydro", C2_HYDRO_RES, target=TEAM,
                     source="C2 Син Цю: −15% гидро сопротивления противников"),
            ),
        ),
        3: Constellation(
            number=3, name="C3",
            # Уровень взрыва +3: урон Меча дождя 115.33%.
            patches={
                RAIN_SWORD_NAME: lambda s: replace(s, mv=RAIN_SWORD_MV_C3),
                RAIN_SWORD_CLEANSING_NAME: lambda s: replace(
                    s, mv=RAIN_SWORD_MV_C3),
            },
        ),
        4: Constellation(
            number=4, name="C4",
            buffs=(
                Buff("dmg_bonus.skill", C4_SKILL_DMG, target=SELF,
                     source="C4 Син Цю: +50% урона навыка"),
            ),
        ),
        5: Constellation(
            number=5, name="C5",
            # Уровень навыка +3: 357% + 406.3%.
            patches={
                SKILL_HIT_1_NAME: lambda s: replace(s, mv=SKILL_1_MV_C5),
                SKILL_HIT_2_NAME: lambda s: replace(s, mv=SKILL_2_MV_C5),
            },
        ),
        6: Constellation(
            number=6, name="C6",
            # Волны Мечей дождя 2→3→5: +4/3 к числу ударов.
            patches={
                RAIN_SWORD_NAME: _c6_rain_swords,
                RAIN_SWORD_CLEANSING_NAME: _c6_rain_swords,
            },
        ),
    },
    note="Эпический персонаж (4★), кост не стоит. Саппорт.",
)

#: Комбо Син Цю:
#:   burst_combo    — без Изумрудной тени, только Ноблесс;
#:   vv_burst_combo — с Изумрудной тенью (NOBLE + VV_HYDRO/VV_PYRO).
#: 36 — базовое число Мечей дождя за ротацию без C6; C6-патч даёт 48.
XINGQIU_COMBO_DICT = {
    # Комбо без Изумрудной тени: только Ноблесс на Мечах дождя.
    "burst_combo": with_rotation(
        XINGQIU_KIT,
        sources=(
            elemental(SKILL_HIT_1_NAME, "atk", SKILL_1_MV, "hydro", "skill",
                      [occ(1, ON)]),
            elemental(SKILL_HIT_2_NAME, "atk", SKILL_2_MV, "hydro", "skill",
                      [occ(1, ON)]),
            elemental(RAIN_SWORD_CLEANSING_NAME, "atk", RAIN_SWORD_MV,
                      "hydro", "burst",
                      [occ(8, OFF, NOBLE, CLEANSING_OFF)],
                      extra_tags=(CLEANSING_OFF,)),
            elemental(RAIN_SWORD_NAME, "atk", RAIN_SWORD_MV, "hydro", "burst",
                      [occ(28, OFF, NOBLE)]),
        ),
    ),
    "vv_burst_combo": with_rotation(
        XINGQIU_KIT,
        sources=(
            elemental(SKILL_HIT_1_NAME, "atk", SKILL_1_MV, "hydro", "skill",
                      [occ(1, ON)]),
            elemental(SKILL_HIT_2_NAME, "atk", SKILL_2_MV, "hydro", "skill",
                      [occ(1, ON)]),
            elemental(RAIN_SWORD_CLEANSING_NAME, "atk", RAIN_SWORD_MV,
                      "hydro", "burst",
                      [occ(8, OFF, NOBLE, CLEANSING_OFF, VV_HYDRO, VV_PYRO,
                           INST, SUCROSE_PASSIVE)],
                      extra_tags=(CLEANSING_OFF,)),
            elemental(RAIN_SWORD_NAME, "atk", RAIN_SWORD_MV, "hydro", "burst",
                      [occ(28, OFF, NOBLE, VV_HYDRO, VV_PYRO, INST,
                           SUCROSE_PASSIVE)]),
        ),
    ),
}
