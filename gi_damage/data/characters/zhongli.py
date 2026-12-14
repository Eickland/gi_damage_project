"""
Чжунли — гео, копьё. Легендарный персонаж (5★), саппорт.

Фракция: Ли Юэ.
База: HP 14 695, АТК 251, ЗЩ 738, +28.8% гео урона.

Навык «Власть над камнем»:
    долгое нажатие       — 144% АТК (гео);
    Каменная стела       — 28.8% АТК (гео), 10 ударов за комбо;
    понижение сопр. всех стихий на 20%.

Пассивка «Господство земли»: урон Каменной стелы, её резонанса и долгого
нажатия получает +1.9% макс. HP (реализовано через extra_scaling по HP).

Базовое комбо: hE (1.6 с), 10 ударов Каменной стелы.
«Знать» охватывает 6 из 10 ударов стелы — в комбо это тег NOBLE.
"""

from __future__ import annotations
from dataclasses import replace  # noqa: F401 — для patches= в файлах отрядов

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

ZHONGLI_NAME = "Чжунли"

RARITY = 5
C0_COST = 1

HOLD_E_MV = 1.44                  # 144% АТК
STELE_MV = 0.288                  # 28.8% АТК
DOMINANCE_OF_EARTH_HP = 0.019     # +1.9% макс. HP
EMPYREAN_STELE_HP = 0.259         # Enlightenment: Empyrean
C1_EMPYREAN_MULT = 1.30             # C1: 130% от исходного урона
EMPYREAN_RES_MAX = 0.10
C6_HITS = 5
C6_HP = 0.59
STELE_CLEANSING_NAME = "Каменная стела (Очищение)"
ZHONGLI_TIME = 1.6                # hE, с


def empyrean_res_shred(ctx) -> float:
    """0.25% RES за 1000 HP, максимум 10%; только при резонансе Ли Юэ."""
    if sum(1 for name in ctx.elements()
           if ctx.faction(name) == LIYUE) < 2:
        return 0.0
    return min(EMPYREAN_RES_MAX, 0.0025 * ctx.own("hp") / 1000.0)


def _c1_empyrean(src):
    return replace(src, mv=EMPYREAN_STELE_HP * C1_EMPYREAN_MULT)

ZHONGLI_KIT = Character(
    name=ZHONGLI_NAME,
    element="geo",
    weapon_type="polearm",
    faction=LIYUE,
    default_field=OFF,
    crit_mode="balance",
    stats={
        S.BASE_HP: 14695.0,
        S.BASE_ATK: 251.0,
        S.BASE_DEF: 738.0,
        S.CRIT_VALUE: 0.6,
        "dmg_bonus.geo": 0.288,
    },
    buffs=(
        Buff("res_reduction", 0.20, target=TEAM,
             source="Власть над камнем: −20% сопротивления всем стихиям"),
        Buff("res_reduction", empyrean_res_shred, target=TEAM,
             source="Enlightenment: Empyrean: до −10% RES от макс. HP"),
    ),
    sources=(),
    constellations={
        1: Constellation(
            number=1, name="C1",
            patches={"Стела: Эмпирея": _c1_empyrean},
        ),
        2: Constellation(
            number=2, name="C2",
            buffs=(Buff(S.DMG_BONUS, 0.50, target=TEAM, requires=(ON,),
                        source="C2: +50% урона активному персонажу"),),
        ),
        4: Constellation(
            number=4, name="C4",
            buffs=(Buff(S.HP_PCT, 0.50, target=SELF,
                        source="C4: +50% макс. HP Чжунли"),),
        ),
        6: Constellation(
            number=6, name="C6",
            sources=(
                elemental("C6: Гео-удар", "hp", C6_HP, "geo", "skill",
                          [occ(C6_HITS, ON)]),
            ),
        ),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. Гео-саппорт.",
)

ZHONGLI_COMBO_DICT = {
    # hE: удар долгого нажатия + 10 тиков Каменной стелы.
    # Первые 6 тиков — под «Знатью» (NOBLE).
    "hold_e": with_rotation(
        ZHONGLI_KIT,
        sources=(
            elemental("Долгое нажатие E", "atk", HOLD_E_MV, "geo", "skill",
                      [occ(1, ON)],
                      extra_scaling=(("hp", DOMINANCE_OF_EARTH_HP),)),
            elemental(STELE_CLEANSING_NAME, "atk", STELE_MV, "geo", "skill",
                      [occ(6, OFF, NOBLE, CLEANSING), occ(2, OFF, CLEANSING)],
                      extra_scaling=(("hp", DOMINANCE_OF_EARTH_HP),),
                      extra_tags=(CLEANSING,)),
            elemental("Каменная стела", "atk", STELE_MV, "geo", "skill",
                      [occ(2, OFF, BANEWARD)],
                      extra_scaling=(("hp", DOMINANCE_OF_EARTH_HP),)),
            elemental("Стела: Эмпирея", "hp", EMPYREAN_STELE_HP, "geo",
                      "skill", [occ(6, OFF, BANEWARD), occ(4, OFF)]),
        ),
    ),
}
