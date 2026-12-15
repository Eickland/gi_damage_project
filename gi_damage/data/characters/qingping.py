"""
Цин Пин — крио, катализатор. 4★, сап-ДД. Ли Юэ.

База: HP 9 081, АТК 268, ЗЩ 570, АТК 24% за возвышение.

Упрощённая модель:
    E «Бой за престол» — 138.2% АТК, поле 15 с (C1: 21 с);
    4 белых камня — «Воодушевление» 216% АТК;
    метка чёрного камня — +403.2% АТК;
    Q — 354.2% АТК, +4 камня, следующее Воодушевление 444%.

Камни: C0 — 4 сразу + 7 ударов по 4 камня;
C1 — 4 дополнительных удара.

Пассивка: средние стаки +4% урона / КШ / ВЭ на камень.
С двумя просветлёнными: до 6 стаков, 75% раздаётся другим Просветлённым.
C6: значения баффов ×1.5.
"""

from __future__ import annotations
from dataclasses import replace  # noqa: F401 — для patches= в файлах отрядов

from ...core.buffs import OTHERS, SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

QING_NAME = "Цин Пин"

RARITY = 4
C0_COST = 0

SKILL_MV = 1.382
INSPIRATION_MV = 2.160
BLACK_MV = 4.032
BURST_MV = 3.542
EMPOWERED_MV = 4.440

SKILL_MV_C3 = 1.5755
INSPIRATION_MV_C3 = 2.4624
BLACK_MV_C3 = 4.5965
EMPOWERED_MV_C3 = 5.0616
BURST_MV_C5 = 4.0379

QING_TIME = 2.5


def _liyue_resonance(ctx) -> bool:
    """Резонанс Ли Юэ: 2+ просветлённых персонажа."""
    return ctx.has(ENLIGHTENED_RESONANCE)


def _avg_self(ctx) -> float:
    """Средний бафф каждого стата: C0/C1, с резонансом Ли Юэ или без, C6 ×1.5."""
    c = ctx.owner_constellation()
    if _liyue_resonance(ctx):
        value = 0.209 if c >= 1 else 0.188
    else:
        value = 0.150 if c >= 1 else 0.143
    return value * (1.5 if c >= 6 else 1.0)


def _avg_share(ctx) -> float:
    if not _liyue_resonance(ctx):
        return 0.0
    return _avg_self(ctx) * 0.75


def _c3_skill(src):
    return replace(src, mv=SKILL_MV_C3)


def _c3_inspiration(src):
    return replace(src, mv=INSPIRATION_MV_C3)


def _c3_black(src):
    return replace(src, mv=BLACK_MV_C3)


def _c3_empowered(src):
    return replace(src, mv=EMPOWERED_MV_C3)


def _c5_burst(src):
    return replace(src, mv=BURST_MV_C5)


QING_KIT = Character(
    name=QING_NAME,
    element="cryo",
    weapon_type="catalyst",
    faction=LIYUE,
    enlightened=True,
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.ATK_PCT, S.CRIT_RATE),
    stats={
        S.BASE_HP: 9081.0,
        S.BASE_ATK: 268.0,
        S.BASE_DEF: 570.0,
        S.ATK_PCT: 0.24,
        S.CRIT_VALUE: 0.6,
    },
    buffs=(
        Buff(S.DMG_BONUS, _avg_self, target=SELF,
             source="Белые камни: средний бонус урона"),
        Buff(S.CRIT_RATE, _avg_self, target=SELF,
             source="Белые камни: средний крит. шанс"),
        Buff(S.CRIT_VALUE, lambda ctx: 2 * _avg_self(ctx), target=SELF,
             source="Белые камни: средний крит. шанс (CV)"),
        Buff(S.DMG_BONUS, _avg_share, target=OTHERS,
             requires=(ENLIGHTENED,),
             source="Великое единение: 75% баффа Ли Юэ"),
        Buff(S.CRIT_RATE, _avg_share, target=OTHERS,
             requires=(ENLIGHTENED,),
             source="Великое единение: 75% крит. шанса Ли Юэ"),
        Buff(S.CRIT_VALUE, lambda ctx: 2 * _avg_share(ctx), target=OTHERS,
             requires=(ENLIGHTENED,),
             source="Великое единение: 75% крит. шанса Ли Юэ (CV)"),
    ),
    sources=(),
    constellations={
        1: Constellation(
            number=1, name="C1",
            sources=(
                elemental("Воодушевление (C1)", "atk", INSPIRATION_MV,
                          "cryo", "skill", [occ(4, ON)]),
            ),
        ),
        2: Constellation(
            number=2, name="C2",
            buffs=(Buff(f"{S.DMG_BONUS}.skill", 0.75, target=SELF,
                        source="C2: +75% урона навыка"),),
        ),
        3: Constellation(
            number=3, name="C3",
            patches={
                "Бой за престол": _c3_skill,
                "Воодушевление": _c3_inspiration,
                "Воодушевление (метка)": _c3_inspiration,
                "Воодушевление (C1)": _c3_inspiration,
                "Чёрный камень": _c3_black,
                "Воодушевление (после Q)": _c3_empowered,
            },
        ),
        4: Constellation(number=4, name="C4"),
        5: Constellation(
            number=5, name="C5",
            patches={"Формация крыльев феникса": _c5_burst},
        ),
    },
    note="Эпический персонаж (4★), C0 бесплатен. Крио-сап-ДД Ли Юэ.",
)

QING_COMBO_DICT = {
    "eq": with_rotation(
        QING_KIT,
        sources=(
            elemental("Бой за престол", "atk", SKILL_MV, "cryo", "skill",
                      [occ(1, ON)]),
            elemental("Формация крыльев феникса", "atk", BURST_MV, "cryo",
                      "burst", [occ(1, ON)]),
            elemental("Воодушевление", "atk", INSPIRATION_MV, "cryo", "skill",
                      [occ(5, OFF)]),
            elemental("Воодушевление (метка)", "atk", INSPIRATION_MV, "cryo",
                      "skill", [occ(1, OFF)]),
            elemental("Чёрный камень", "atk", BLACK_MV, "cryo", "skill",
                      [occ(1, OFF)]),
            elemental("Воодушевление (после Q)", "atk", EMPOWERED_MV, "cryo",
                      "skill", [occ(1, OFF)]),
        ),
    ),
}
