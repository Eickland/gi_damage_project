"""
Ху Тао — пиро, копьё. Легендарный персонаж (5★), ДД отряда.

Фракция: Ли Юэ.

База: HP 15 552, АТК 106, ЗЩ 876, крит-вэлью 0.984
(5% КШ / 50% КУ + 38.4% КУ за возвышение).

Навык «Путеводитель по загробной жизни» (окно PARAMITA):
    * конвертирует урон обычных и заряженных атак в пиро;
    * даёт прибавку АТК = 6.26% макс. HP, но не больше 400% базовой АТК
      Ху Тао вместе с оружием;
    * Кровавый цветок: 115.2% (отдельный источник, добавляется в комбо).

Взрыв «Упокоение духов»:
    Урон при низком HP — 617.44%.

Пассивка «Кровавая сангина»: +33% пиро урона.

Комбо для отряда с Николь/Син Цю/Сахарозой — HUTAO_COMBO_DICT:
    "c1_q"    — ротация с взрывом;
    "c1_no_q" — ротация без взрыва.
Обе рассчитаны на C1 (C0 не моделируется: C1 бесплатен).
Созвездия: C2 — +10% макс. HP к Кровавому цветку; C3 — E +3
(7.15% HP к АТК, Кровавый цветок 136%); C5 — Q +3 (705.97%).
Готовые множители обычных/заряженной атак лежат в NA_MV / CHARGED_MV.
"""

from __future__ import annotations
from dataclasses import replace  # noqa: F401 — для patches= в файлах отрядов

from ...core.buffs import OTHERS, SELF, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.reactions import VAPORIZE_PYRO
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

HUTAO_NAME = "Ху Тао"

#: Легендарный (5★) персонаж: в плане инвестиций C0 стоит 1 кост.
RARITY = 5
C0_COST = 1

# --------------------------------------------------------------------------- #
#  Множители талантов                                                          #
# --------------------------------------------------------------------------- #
#: Обычные атаки «Скрытое копьё Ваншэн», доли АТК.
#: 5-я атака — два удара, поэтому там пара значений.
NA_MV = {
    1: 0.8365,
    2: 0.8609,
    3: 1.0892,
    4: 1.1711,
    5: (0.5936, 0.6280),
    6: 1.5336,
}
CHARGED_MV = 2.4256                 # заряженная атака

#: Навык: прибавка АТК от макс. HP и предел в 400% базовой АТК.
E_ATK_PER_HP = 0.0626
E_ATK_PER_HP_C3 = 0.0715
E_ATK_CAP_BASE_ATK = 4.0

BLOOD_BLOSSOM_MV = 1.152            # Кровавый цветок
BLOOD_BLOSSOM_MV_C3 = 1.36          # C3: +3 уровня E
BLOOD_BLOSSOM_C2_HP = 0.10          # C2: +10% макс. HP к урону
HIGH_PLUNGE_MV = 2.7479             # талант 9, высокое падение
PLUNGE_COLLISION_MV = 0.50
BURST_LOW_HP_MV = 6.1744            # взрыв при низком HP
BURST_LOW_HP_MV_C5 = 7.0597         # C5: +3 уровня Q

PYRO_DMG_PASSIVE = 0.44             # «Кровавая сангина»
NA_LIYUE_MULT = 1.75                # Enlightenment: Scatterbloom
CA_LIYUE_MULT = 1.10
C6_CRIT_DMG = 1.50                  # +150% CRIT DMG


def _liyue_resonance(ctx) -> bool:
    """Резонанс Ли Юэ: в отряде 2+ просветлённых персонажа."""
    return ctx.has(ENLIGHTENED_RESONANCE)


def _scatterbloom_crit(ctx) -> float:
    """+40% CRIT DMG только при резонансе Ли Юэ (2+ просветлённых)."""
    return 0.40 if _liyue_resonance(ctx) else 0.0


def umbra_mv(value: float):
    """Множитель урона Умбры: действует только при резонансе Ли Юэ."""
    return lambda ctx: value if _liyue_resonance(ctx) else 0.0


def hutao_e_atk_bonus(ctx) -> float:
    """Прибавка АТК от E: 6.26% макс. HP (C3: 7.15%), не более 400% базовой АТК."""
    per_hp = E_ATK_PER_HP_C3 if ctx.owner_constellation() >= 3 else E_ATK_PER_HP
    hp_bonus = per_hp * ctx.own("hp")
    cap = E_ATK_CAP_BASE_ATK * ctx.base(HUTAO_NAME, S.BASE_ATK)
    return min(hp_bonus, cap)


#: 180% АТК активного персонажа — урон Проекции Николь.
NICOLE_PROJECTION_MV = 1.8


def _c2_blood_blossom(src):
    """C2: +10% макс. HP к урону Кровавого цветка."""
    return replace(
        src,
        extra_scaling=tuple(src.extra_scaling) + (("hp", BLOOD_BLOSSOM_C2_HP),),
    )


def _c3_blood_blossom(src):
    """C3: уровень E +3, урон Кровавого цветка 136%."""
    return replace(src, mv=BLOOD_BLOSSOM_MV_C3)


def _c5_burst(src):
    """C5: уровень Q +3, урон взрыва при низком HP 705.97%."""
    return replace(src, mv=BURST_LOW_HP_MV_C5)


HUTAO_KIT = Character(
    name=HUTAO_NAME,
    element="pyro",
    weapon_type="polearm",
    faction=LIYUE,
    enlightened=True,
    default_field=ON,
    crit_mode="balance",
    stats={
        S.BASE_HP: 15552.0,
        S.BASE_ATK: 106.0,
        S.BASE_DEF: 876.0,
        S.CRIT_VALUE: 0.984,
    },
    buffs=(
        Buff(S.FLAT_ATK, hutao_e_atk_bonus, target=SELF,
             requires=(PARAMITA,),
             source="Путеводитель по загробной жизни: +6.26% макс. HP к АТК "
                    "(макс. 400% базовой АТК с оружием)"),
        Buff("dmg_bonus.pyro", PYRO_DMG_PASSIVE, target=SELF,
             source="Кровавая сангина: +44% пиро урона"),
        Buff(S.CRIT_DMG, _scatterbloom_crit, target=SELF,
             source="Enlightenment: Scatterbloom: +40% крит. урона "
                    "при резонансе Ли Юэ"),
        Buff(S.CRIT_VALUE, _scatterbloom_crit, target=SELF,
             source="Enlightenment: Scatterbloom: +40% крит. урона "
                    "при резонансе Ли Юэ"),
        Buff(S.CRIT_RATE, 0.12, target=SELF,
             source="Ху Тао: +12% крит. шанса"),
        Buff(S.CRIT_VALUE, 0.24, target=SELF,
             source="Ху Тао: +12% крит. шанса"),
        Buff(S.CRIT_RATE, 0.06, target=OTHERS,
             requires=(ENLIGHTENED,),
             source="Ху Тао: +6% крит. шанса другим Просветлённым"),
        Buff(S.CRIT_VALUE, 0.12, target=OTHERS,
             requires=(ENLIGHTENED,),
             source="Ху Тао: +6% крит. шанса другим Просветлённым"),
    ),
    sources=(),
    constellations={
        1: Constellation(
            number=1, name="C1",
            # Бонус 33% и урон стаков Умбры работают только при резонансе Ли Юэ.
            buffs=(
                Buff("dmg_bonus.normal", 0.33, target=SELF,
                     requires=(PARAMITA, ENLIGHTENED_RESONANCE),
                     source="C1: Умбра — +33% урона обычных атак"),
                Buff("dmg_bonus.charged", 0.33, target=SELF,
                     requires=(PARAMITA, ENLIGHTENED_RESONANCE),
                     source="C1: Умбра — +33% урона заряженных атак"),
            ),
            sources=(
                # 9 заряженных после N1N2 — по 2 стака; последняя после N1N2N3 — 3.
                elemental("C1: Умбра (2 стака)", "atk", umbra_mv(0.60),
                          "pyro", "charged",
                          [occ(9, ON, PARAMITA,
                               amplifying=VAPORIZE_PYRO)]),
                elemental("C1: Умбра (3 стака)", "atk", umbra_mv(0.90),
                          "pyro", "charged",
                          [occ(1, ON, PARAMITA,
                               amplifying=VAPORIZE_PYRO)]),
            ),
        ),
        2: Constellation(
            number=2, name="C2",
            buffs=(
                Buff(f"{S.FLAT_DMG}.normal",
                     lambda ctx: 0.0333 * ctx.own("hp"), target=SELF,
                     source="C2: +3.33% макс. HP к обычным атакам"),
                Buff(f"{S.FLAT_DMG}.charged",
                     lambda ctx: 0.03 * ctx.own("hp"), target=SELF,
                     source="C2: +3% макс. HP к заряженным атакам"),
            ),
            patches={"Кровавый цветок": _c2_blood_blossom},
        ),
        3: Constellation(
            number=3, name="Плавный кармин",
            patches={"Кровавый цветок": _c3_blood_blossom},
        ),
        4: Constellation(
            number=4, name="C4",
            sources=(elemental("C4: Взрыв — доп. урон", "atk", 4.50,
                               "pyro", "burst", [occ(1, ON)]),),
        ),
        5: Constellation(
            number=5, name="Цветочные благовония",
            patches={"Взрыв": _c5_burst},
        ),
        6: Constellation(
            number=6, name="C6",
            buffs=(
                Buff(S.CRIT_DMG, C6_CRIT_DMG, target=SELF,
                     source="C6: +150% крит. урона"),
                Buff(S.CRIT_VALUE, C6_CRIT_DMG, target=SELF,
                     source="C6: +150% крит. урона"),
            ),
        ),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. ДД отряда.",
)


#: Комбо для отряда Ху Тао / Син Цю / Сахароза / Николь.
#: Обе ротации рассчитаны на C1 (C0 в проекте не моделируется).
#: Числа вхождений — из журнала gcsim: 11×N1, 11×N2, 1×N3, 10×CA,
#: 3 Проекции Николь за ротацию; взрыв только в первой ротации.
#:
#: ВНИМАНИЕ: здесь указаны только «свои» окна Ху Тао (PARAMITA) и вейпы.
#: Отрядные баффы для Ху Тао в отряде Ху Тао/Син Цю/Сахароза/Николь
#: размечены поударно в teams/hutao_nicole_sucrose_xingqiu/builds.py
#: (HUTAO_PHASE_A / HUTAO_PHASE_B) по sample.gz:
#:   NOBLE           — Знать 4ч (Син Цю);
#:   VV_PYRO         — Изумрудная тень 4ч (Сахароза);
#:   TTDS       — Эпос R5 (Сахароза);
#:   INST/SUCROSE_PASSIVE — A4/A1 Сахарозы: +20% её МС и +50 МС;
#:   THEOSIS         — +300 АТК от Николь.
def _hutao_sources(*, with_burst: bool, blood_vape: float,
                   blood_plain: float, liyue: bool = True):
    na_mult = NA_LIYUE_MULT if liyue else 1.0
    ca_mult = CA_LIYUE_MULT if liyue else 1.0
    sources = [
        elemental("N1", "atk", NA_MV[1] * na_mult, "pyro", "normal", [
            occ(4, ON, PARAMITA, amplifying=VAPORIZE_PYRO),
            occ(3, ON, PARAMITA, BANEWARD),
            occ(4, ON, PARAMITA),
        ]),
        elemental("N2", "atk", NA_MV[2] * na_mult, "pyro", "normal", [
            occ(3, ON, PARAMITA, amplifying=VAPORIZE_PYRO),
            occ(3, ON, PARAMITA, BANEWARD),
            occ(5, ON, PARAMITA),
        ]),
        elemental("N3", "atk", NA_MV[3] * na_mult, "pyro", "normal",
                  [occ(1, ON, PARAMITA)]),
        elemental("Заряженная атака (Очищение)", "atk",
                  CHARGED_MV * ca_mult, "pyro", "charged",
                  [occ(8, ON, PARAMITA, CLEANSING,
                       amplifying=VAPORIZE_PYRO)],
                  extra_tags=(CLEANSING,)
                  ),
        elemental("Заряженная атака", "atk", CHARGED_MV * ca_mult,
                  "pyro", "charged",
                  [occ(2, ON, PARAMITA, BANEWARD,
                       amplifying=VAPORIZE_PYRO)]),
        elemental("Кровавый цветок", "atk", BLOOD_BLOSSOM_MV, "pyro", "skill",
                  ([occ(blood_vape, ON, PARAMITA,
                        amplifying=VAPORIZE_PYRO)] if blood_vape else [])
                  + ([occ(blood_plain, ON, PARAMITA)] if blood_plain else [])),
        # Проекция Николь на активной Ху Тао: 180% АТК Ху Тао.
        elemental("Проекция священного таинства (Ху Тао)",
                  "atk", NICOLE_PROJECTION_MV, "pyro", "burst",
                  [occ(3, ON, PARAMITA)], extra_tags=(ARCANE_PROJECTION,)),
    ]
    if with_burst:
        sources.append(elemental("Взрыв", "atk", BURST_LOW_HP_MV, "pyro",
                                 "burst",
                                 [occ(1, ON, PARAMITA,
                                      amplifying=VAPORIZE_PYRO)]))
    return tuple(sources)


HUTAO_COMBO_DICT = {
    "c1_q": with_rotation(
        HUTAO_KIT,
        sources=_hutao_sources(with_burst=True, blood_vape=2.0,
                               blood_plain=0.0),
    ),
    "c1_no_q": with_rotation(
        HUTAO_KIT,
        sources=_hutao_sources(with_burst=False, blood_vape=3.0,
                               blood_plain=1.0),
    ),
    # Без 2+ просветлённых персонажей резонанс Ли Юэ не работает.
    "c1_q_no_liyue": with_rotation(
        HUTAO_KIT,
        sources=_hutao_sources(with_burst=True, blood_vape=2.0,
                               blood_plain=0.0, liyue=False),
    ),
    "c1_no_q_no_liyue": with_rotation(
        HUTAO_KIT,
        sources=_hutao_sources(with_burst=False, blood_vape=3.0,
                               blood_plain=1.0, liyue=False),
    ),
    "xianyun_plunge": with_rotation(
        HUTAO_KIT,
        sources=(
            elemental("N1", "atk", NA_MV[1] * NA_LIYUE_MULT, "pyro", "normal",
                      [occ(2, ON, PARAMITA, amplifying=VAPORIZE_PYRO),
                       occ(3, ON, PARAMITA, BANEWARD),
                       occ(1, ON, PARAMITA)]),
            elemental("N2", "atk", NA_MV[2] * NA_LIYUE_MULT, "pyro", "normal",
                      [occ(3, ON, PARAMITA, BANEWARD)]),
            elemental("Заряженная атака (Очищение)", "atk",
                      CHARGED_MV * CA_LIYUE_MULT, "pyro", "charged",
                      [occ(3, ON, PARAMITA, CLEANSING,
                           amplifying=VAPORIZE_PYRO)],
                      extra_tags=(CLEANSING,)),
            elemental("High Plunge", "atk", HIGH_PLUNGE_MV, "pyro", "plunge",
                      [occ(5, ON, PARAMITA, PLUNGE,
                           amplifying=VAPORIZE_PYRO),
                       occ(1, ON, PARAMITA, PLUNGE, BANEWARD,
                           amplifying=VAPORIZE_PYRO)],
                      extra_tags=(PLUNGE,)),
            elemental("Plunge Collision", "atk", PLUNGE_COLLISION_MV, "pyro",
                      "plunge",
                      [occ(1, ON, PARAMITA, PLUNGE, BANEWARD),
                       occ(2.25, ON, PARAMITA, PLUNGE)],
                      extra_tags=(PLUNGE,)),
            elemental("Кровавый цветок", "atk", BLOOD_BLOSSOM_MV, "pyro",
                      "skill",
                      [occ(2.5, ON, PARAMITA, amplifying=VAPORIZE_PYRO)]),
        ),
        constellation_sources={
            1: (elemental("C1: Умбра (2 стака)", "atk", umbra_mv(0.60),
                          "pyro", "charged",
                          [occ(3, ON, PARAMITA,
                               amplifying=VAPORIZE_PYRO)]),),
        },
    ),
    "mona_fischl": with_rotation(
        HUTAO_KIT,
        sources=(
            elemental("N1", "atk", NA_MV[1] * NA_LIYUE_MULT, "pyro", "normal",
                      [occ(4, ON, PARAMITA, amplifying=VAPORIZE_PYRO),
                       occ(7, ON, PARAMITA)]),
            elemental("N2", "atk", NA_MV[2] * NA_LIYUE_MULT, "pyro", "normal",
                      [occ(2.67, ON, PARAMITA,
                           amplifying=VAPORIZE_PYRO),
                       occ(7.33, ON, PARAMITA)]),
            elemental("Заряженная атака", "atk", CHARGED_MV * CA_LIYUE_MULT,
                      "pyro", "charged",
                      [occ(11, ON, PARAMITA,
                           amplifying=VAPORIZE_PYRO)]),
            elemental("Кровавый цветок", "atk", BLOOD_BLOSSOM_MV, "pyro",
                      "skill",
                      [occ(2.17, ON, PARAMITA,
                           amplifying=VAPORIZE_PYRO),
                       occ(1.33, ON, PARAMITA)]),
        ),
        constellation_sources={
            1: (elemental("C1: Умбра (2 стака)", "atk", umbra_mv(0.60),
                          "pyro", "charged",
                          [occ(11, ON, PARAMITA,
                               amplifying=VAPORIZE_PYRO)]),),
        },
    ),
    "n2w_n2c": with_rotation(HUTAO_KIT,
        sources=(
            elemental("N1", "atk", NA_MV[1] * NA_LIYUE_MULT, "pyro", "normal",
                      [occ(4, ON, PARAMITA, amplifying=VAPORIZE_PYRO),
                       occ(8, ON, PARAMITA, BANEWARD, TTDS),]),
            elemental("N2", "atk", NA_MV[2] * NA_LIYUE_MULT, "pyro", "normal",
                      [occ(6, ON, PARAMITA, TTDS, amplifying=VAPORIZE_PYRO),
                       occ(6, ON, PARAMITA),]),
            elemental("Заряженная атака (Очищение)", "atk",
                      CHARGED_MV * CA_LIYUE_MULT, "pyro", "charged",
                      [occ(9, ON, PARAMITA, CLEANSING, TTDS,
                           amplifying=VAPORIZE_PYRO)],
                      extra_tags=(CLEANSING,)),
            elemental("Кровавый цветок", "atk", BLOOD_BLOSSOM_MV, "pyro",
                      "skill",
                      [occ(2, ON, PARAMITA, TTDS, amplifying=VAPORIZE_PYRO)]),
        ),
        constellation_sources={
            1: (
                # 3 раза N2W N2C: 4 стака -> 4×30% + 380% = 500% АТК.
                elemental("C1: Умбра (4 стака)", "atk", umbra_mv(5.00),
                          "pyro", "charged",
                          [occ(4, ON, PARAMITA,
                               amplifying=VAPORIZE_PYRO)]),
                # 5 раз N2C: 2 стака -> 60% АТК.
                elemental("C1: Умбра (2 стака)", "atk", umbra_mv(0.60),
                          "pyro", "charged",
                          [occ(5, ON, PARAMITA, TTDS,
                               amplifying=VAPORIZE_PYRO)]),
            ),
        },
    ),
}
