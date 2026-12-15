"""
Е Лань — гидро, лук. Легендарный персонаж (5★), саппорт/саб-ДД.
Фракция: Ли Юэ.

База: HP 14 450, АТК 244, ЗЩ 548, +19.2% крит. шанса за возвышение
(в проекте — крит-вэлью 0.6 + 0.192×2 = 0.984).

Навык «Переплетённая нить жизни»: 40.7% макс. HP (гидро).
Взрыв «Изысканные игральные кости»: 13.15% макс. HP (гидро);
Изысканный бросок — 8.77% макс. HP × 3.

Пассивка «Перехват инициативы»: +6/12/18/30% макс. HP при 1/2/3/4
разных стихиях в отряде.

C1 — +1 удар навыка;
C2 — дополнительная водяная стрела 14% макс. HP за совместную атаку;
C3 — уровень взрыва +3: 15.53% и 10.35% × 3;
C4 — +10% макс. HP всему отряду;
C5 — уровень навыка +3: 48.05% макс. HP.

«Лёгкая приспособляемость» пока не реализована.
Комбо — одна волна Изысканного броска; число волн в ротации уточнить.
"""

from __future__ import annotations
from dataclasses import replace  # noqa: F401 — для patches= в файлах отрядов

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.reactions import VAPORIZE_HYDRO
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

YELAN_NAME = "Е Лань"

RARITY = 5
C0_COST = 1

SKILL_MV, SKILL_MV_C5 = 0.407, 0.4805
BURST_MV, BURST_MV_C3 = 0.1315, 0.1553
THROW_MV, THROW_MV_C3 = 0.0877, 0.1035
C2_ARROW_MV = 0.14
EXQUISITE_MV = 0.128
C6_BARB_MV = EXQUISITE_MV * 1.56

#: Пассивка: уникальные стихии в отряде -> бонус HP.
HP_BY_ELEMENTS = {1: 0.06, 2: 0.12, 3: 0.18, 4: 0.30}

SKILL_NAME = "Переплетённая нить жизни"
BURST_NAME = "Изысканные игральные кости"
THROW_NAME = "Изысканный бросок"
THROW_CLEANSING_NAME = "Изысканный бросок (Очищение)"
C2_ARROW_NAME = "C2: Водяная стрела"


def yelan_hp_bonus(ctx) -> float:
    return HP_BY_ELEMENTS.get(len(set(ctx.elements().values())), 0.30)


def yelan_a4_on(ctx) -> float:
    """A4: 30%, с C2 — 60% активному персонажу."""
    return 0.60 if ctx.owner_constellation() >= 2 else 0.30


def yelan_a4_off(ctx) -> float:
    """60% бонуса A4 получают удары вне поля."""
    return 0.60 * yelan_a4_on(ctx)


def _c1_extra_skill_hit(src):
    return replace(src, occurrences=[occ(2, ON)])


YELAN_KIT = Character(
    name=YELAN_NAME,
    element="hydro",
    weapon_type="bow",
    faction=LIYUE,
    enlightened=True,
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.HP_PCT, S.FLAT_HP),
    stats={
        S.BASE_HP: 14450.0,
        S.BASE_ATK: 244.0,
        S.BASE_DEF: 548.0,
        S.CRIT_VALUE: 0.984,
    },
    buffs=(
        Buff(S.HP_PCT, yelan_hp_bonus, target=SELF,
             source="Перехват инициативы: +6/12/18/30% макс. HP "
                    "по числу разных стихий"),
        Buff(S.DMG_BONUS, yelan_a4_on, target=TEAM, requires=(ON,),
             source="Лёгкая приспособляемость (A4): +30/70% урона "
                    "активному персонажу"),
        Buff(S.DMG_BONUS, yelan_a4_off, target=TEAM, requires=(OFF,),
             source="Лёгкая приспособляемость (A4): 60% бонуса "
                    "ударам вне поля"),
    ),
    sources=(),
    constellations={
        1: Constellation(
            number=1, name="C1",
            buffs=(Buff(S.BASE_EM, 80, target=TEAM,
                        source="C1: +80 МС всем членам отряда"),),
            patches={SKILL_NAME: _c1_extra_skill_hit},
        ),
        2: Constellation(
            number=2, name="C2",
            # Одна дополнительная стрела на каждую из 3 стрел Изысканного броска.
            sources=(
                elemental(C2_ARROW_NAME, "hp", C2_ARROW_MV, "hydro", "burst",
                          [occ(3, OFF)]),
            ),
        ),
        3: Constellation(
            number=3, name="C3",
            patches={
                BURST_NAME: lambda s: replace(s, mv=BURST_MV_C3),
                THROW_NAME: lambda s: replace(s, mv=THROW_MV_C3),
                THROW_CLEANSING_NAME: lambda s: replace(s, mv=THROW_MV_C3),
            },
        ),
        4: Constellation(
            number=4, name="C4",
            buffs=(
                Buff(S.HP_PCT, 0.10, target=TEAM,
                     source="C4 Е Лань: +10% макс. HP всему отряду"),
            ),
        ),
        5: Constellation(
            number=5, name="C5",
            patches={SKILL_NAME: lambda s: replace(s, mv=SKILL_MV_C5)},
        ),
        6: Constellation(
            number=6, name="C6",
            # C6 — отдельный on-field режим после Q; в off-field комбо
            # «noble_burst» пять стрел не добавляются.
        ),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. Ли Юэ.",
)

#: Базовая одна волна: навык, взрыв и 3 стрелы Изысканного броска.
#: Точное число волн в ротации задаётся в отряде.
YELAN_COMBO_DICT = {
    "burst_wave": with_rotation(
        YELAN_KIT,
        sources=(
            elemental(SKILL_NAME, "hp", SKILL_MV, "hydro", "skill",
                      [occ(1, ON)]),
            elemental(BURST_NAME, "hp", BURST_MV, "hydro", "burst",
                      [occ(1, ON)]),
            elemental(THROW_NAME, "hp", THROW_MV, "hydro", "burst",
                      [occ(3, OFF)]),
        ),
    ),
    # Комбо для отряда с 4ч Знати: 60% ударов идут под NOBLE.
    # Нормальные атаки не добавляются. 45 Изысканных бросков = 3 × 15 волн.
    "noble_burst": with_rotation(
        YELAN_KIT,
        sources=(
            elemental(SKILL_NAME, "hp", SKILL_MV, "hydro", "skill",
                      [occ(0.6, ON, NOBLE), occ(0.4, ON)]),
            elemental(BURST_NAME, "hp", BURST_MV, "hydro", "burst",
                      [occ(0.6, ON, NOBLE), occ(0.4, ON)]),
            elemental(THROW_CLEANSING_NAME, "hp", THROW_MV, "hydro", "burst",
                      [occ(8, OFF, NOBLE, CLEANSING_OFF)],
                      extra_tags=(CLEANSING_OFF,)),
            elemental(THROW_NAME, "hp", THROW_MV, "hydro", "burst",
                      [occ(8, OFF, BANEWARD_OFF),
                       occ(19, OFF, NOBLE), occ(10, OFF)]),
            # Enlightenment: Jadecaster — усиленный Exquisite Breakthrough Barb.
            elemental("Exquisite Breakthrough Barb", "hp", EXQUISITE_MV,
                      "hydro", "burst", [occ(1, OFF)],
                      extra_tags=(BREAKTHROUGH,)),
        ),
    ),
}

# C6 — отдельный on-field режим: 5 стрел после Q.
YELAN_COMBO_DICT["c6_burst"] = with_rotation(
    YELAN_KIT,
    sources=YELAN_COMBO_DICT["noble_burst"].sources + (
        elemental("C6: Breakthrough Barb", "hp", C6_BARB_MV,
                  "hydro", "charged", [occ(5, ON)],
                  extra_tags=(BREAKTHROUGH,)),
    ),
)

# Сянь Юнь: 18 Изысканных бросков за ротацию, 1 вейп.
YELAN_COMBO_DICT["xianyun"] = with_rotation(
    YELAN_KIT,
    sources=(
        elemental(SKILL_NAME, "hp", SKILL_MV, "hydro", "skill",
                  [occ(1, ON)]),
        elemental(BURST_NAME, "hp", BURST_MV, "hydro", "burst",
                  [occ(1, ON)]),
        elemental(THROW_CLEANSING_NAME, "hp", THROW_MV, "hydro", "burst",
                  [occ(1, OFF, CLEANSING_OFF,
                       amplifying=VAPORIZE_HYDRO),
                   occ(7, OFF, CLEANSING_OFF)],
                  extra_tags=(CLEANSING_OFF,)),
        elemental(THROW_NAME, "hp", THROW_MV, "hydro", "burst",
                  [occ(8, OFF, BANEWARD_OFF, VV_HYDRO), occ(2, OFF)]),
    ),
)
