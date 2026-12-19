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

Комбо Ху Тао — HUTAO_COMBO_DICT. Полные текущие ротации отрядов (комбо по
фазам, баффы Ху Тао, названия фаз, тексты и тайминги) — HUTAO_ROTATIONS и
HUTAO_ROTATION_TIMES; выбор ротации по умолчанию для семейства отряда —
HUTAO_TEAM_ROTATIONS. Все ротации рассчитаны на C1 (C0 не моделируется:
C1 бесплатен).
Созвездия: C2 — +10% макс. HP к Кровавому цветку; C3 — E +3
(7.15% HP к АТК, Кровавый цветок 136%); C5 — Q +3 (705.97%).
Готовые множители обычных/заряженной атак лежат в NA_MV / CHARGED_MV.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Iterable

from ...core.buffs import OTHERS, SELF, Buff
from ...core.entities import (Build, Character, Constellation, add_state_tags,
                              with_rotation)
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
HIGH_PLUNGE_MV = 2.915             # талант 10, высокое падение
PLUNGE_COLLISION_MV = 1.1671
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
                # Умбра: стаки получают только первые 3 заряженные атаки — 3×2 стака.
                elemental("C1: Умбра (2 стака)", "atk", umbra_mv(0.60),
                          "pyro", "charged",
                          [occ(3, ON, PARAMITA,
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


#: Базовые источники Ху Тао для стандартных комбо.
#: Числа вхождений — из журнала gcsim; поударные баффы отряда
#: Ху Тао / Син Цю / Сахароза / Николь описаны отдельными комбо ниже.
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


#: Баффы Ху Тао размечены по `sample.gz` (gcsim): у каждого вхождения
#: свой набор тегов, а не один общий на всю фазу.
#: Коды в таблицах ниже:
#:   P — PARAMITA, N — NOBLE, T — TTDS, I — INST (A4 Сахарозы),
#:   S — SUCROSE_PASSIVE (A1 Сахарозы), G — THEOSIS, V — VV_PYRO,
#:   C — CLEANSING (для имени источника «Очищение»; Пин в отряде нет).
_NICOLE_SUCROSE_TAG = {
    "P": PARAMITA,
    "N": NOBLE,
    "T": TTDS,
    "I": INST,
    "S": SUCROSE_PASSIVE,
    "G": THEOSIS,
    "V": VV_PYRO,
    "C": CLEANSING,
}


def _nicole_sucrose_hits(*groups):
    """Occurrence из таблицы (count, on_field, vape, коды тегов)."""
    out = []
    for count, on_field, vape, codes in groups:
        tags = [ON if on_field else OFF]
        tags.extend(_NICOLE_SUCROSE_TAG[c] for c in codes)
        out.append(occ(count, *tags,
                       amplifying=VAPORIZE_PYRO if vape else None))
    return out


def _nicole_sucrose_c1_sources(two_stacks, three_stacks):
    return (
        elemental("C1: Умбра (2 стака)", "atk", umbra_mv(0.60),
                  "pyro", "charged",
                  _nicole_sucrose_hits(*two_stacks)),
        elemental("C1: Умбра (3 стака)", "atk", umbra_mv(0.90),
                  "pyro", "charged",
                  _nicole_sucrose_hits(*three_stacks)),
    )


def _nicole_sucrose_phase_a() -> Character:
    """Ротация 1 отряда с Николь: Q Ху Тао + Q Сахарозы.

    Phase A по sample.gz: VV_PYRO нет (Сахароза рассеивает только гидро),
    A1 не даёт +50 МС Ху Тао (рассеян не пиро); Theosis включается с 3-го
    удара фазы; после окончания E последний N2 — физический.
    """
    sources = (
        elemental("N1", "atk", NA_MV[1], "pyro", "normal",
                  _nicole_sucrose_hits(
                      (4, True, False, "GINPT"),
                      (1, True, False, "GIP"),
                      (2, True, False, "INPT"),
                      (2, True, True, "GINPT"),
                      (1, True, True, "GIPT"),
                      (1, True, True, "INPT"),
                  )),
        elemental("N2", "atk", NA_MV[2], "pyro", "normal",
                  _nicole_sucrose_hits(
                      (4, True, False, "GINPT"),
                      (1, True, False, "GIPT"),
                      (2, True, False, "INPT"),
                      (2, True, True, "GINPT"),
                      (1, True, True, "INPT"),
                  )),
        elemental("N2 (вне E)", "atk", NA_MV[2], "physical", "normal",
                  _nicole_sucrose_hits((1, True, False, "GI"))),
        elemental("N3", "atk", NA_MV[3], "pyro", "normal",
                  _nicole_sucrose_hits((1, True, False, "GIPT"))),
        elemental("Заряженная атака (Очищение)", "atk", CHARGED_MV,
                  "pyro", "charged", _nicole_sucrose_hits(
                      (2, True, True, "CINPT"),
                      (6, True, True, "CGINPT"),
                  ), extra_tags=(CLEANSING,)),
        elemental("Заряженная атака", "atk", CHARGED_MV, "pyro", "charged",
                  _nicole_sucrose_hits(
                      (1, True, True, "GINPT"),
                      (1, True, True, "GIPT"),
                  )),
        elemental("Кровавый цветок", "atk", BLOOD_BLOSSOM_MV, "pyro",
                  "skill", _nicole_sucrose_hits(
                      (1, True, True, "GINPT"),
                      (1, True, True, "GIPT"),
                  )),
        elemental("Проекция священного таинства (Ху Тао)", "atk",
                  NICOLE_PROJECTION_MV, "pyro", "burst",
                  _nicole_sucrose_hits(
                      (1, True, False, "GINPT"),
                      (1, True, False, "GIPT"),
                      (1, True, False, "INPT"),
                  ), extra_tags=(ARCANE_PROJECTION,)),
        elemental("Взрыв", "atk", BURST_LOW_HP_MV, "pyro", "burst",
                  _nicole_sucrose_hits((1, True, True, "GIPT"))),
    )
    c1 = _nicole_sucrose_c1_sources(
        ((3, True, True, "INPT"),),((0, True, True, "INPT"),)
    )
    return with_rotation(HUTAO_KIT, sources=sources,
                         constellation_sources={1: c1})


def _nicole_sucrose_phase_b() -> Character:
    """Ротация 2 отряда с Николь: без Q Ху Тао и без Q Сахарозы.

    Phase B по sample.gz: VV_PYRO после рассеивания пиро; A1 и A4 работают
    до истечения окна; Theosis включается с 3-го удара фазы; последние
    N1/N2 — физические, часть Blood Blossom тикает вне поля.
    """
    sources = (
        elemental("N1", "atk", NA_MV[1], "pyro", "normal",
                  _nicole_sucrose_hits(
                      (4, True, False, "GINPSTV"),
                      (2, True, False, "INPSTV"),
                      (2, True, True, "GINPSTV"),
                      (1, True, True, "GPTV"),
                      (1, True, True, "INPSTV"),
                  )),
        elemental("N1 (вне E)", "atk", NA_MV[1], "physical", "normal",
                  _nicole_sucrose_hits((1, True, False, "GTV"))),
        elemental("N2", "atk", NA_MV[2], "pyro", "normal",
                  _nicole_sucrose_hits(
                      (4, True, False, "GINPSTV"),
                      (1, True, False, "GPTV"),
                      (2, True, False, "INPSTV"),
                      (2, True, True, "GINPSTV"),
                      (1, True, True, "INPSTV"),
                  )),
        elemental("N2 (вне E)", "atk", NA_MV[2], "physical", "normal",
                  _nicole_sucrose_hits((1, True, False, "GTV"))),
        elemental("N3", "atk", NA_MV[3], "pyro", "normal",
                  _nicole_sucrose_hits((1, True, False, "GPTV"))),
        elemental("Заряженная атака (Очищение)", "atk", CHARGED_MV,
                  "pyro", "charged", _nicole_sucrose_hits(
                      (2, True, True, "CINPSTV"),
                      (6, True, True, "CGINPSTV"),
                  ), extra_tags=(CLEANSING,)),
        elemental("Заряженная атака", "atk", CHARGED_MV, "pyro", "charged",
                  _nicole_sucrose_hits(
                      (1, True, True, "GINPSTV"),
                      (1, True, True, "GPTV"),
                  )),
        elemental("Кровавый цветок", "atk", BLOOD_BLOSSOM_MV, "pyro",
                  "skill", _nicole_sucrose_hits(
                      (1, False, True, ""),
                      (1, False, False, "N"),
                      (1, True, True, "GINPSTV"),
                      (1, True, True, "GTV"),
                  )),
        elemental("Проекция священного таинства (Ху Тао)", "atk",
                  NICOLE_PROJECTION_MV, "pyro", "burst",
                  _nicole_sucrose_hits(
                      (1, True, False, "GINPSTV"),
                      (1, True, False, "GPTV"),
                      (1, True, False, "INPSTV"),
                  ), extra_tags=(ARCANE_PROJECTION,)),
    )
    c1 = _nicole_sucrose_c1_sources(
        ((3, True, True, "INPSTV"),),
        ((0, True, True, "GPTV"),),
    )
    return with_rotation(HUTAO_KIT, sources=sources,
                         constellation_sources={1: c1})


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
                      [occ(2, ON, PARAMITA,TTDS, amplifying=VAPORIZE_PYRO),
                       occ(3, ON, PARAMITA, BANEWARD),
                       occ(1, ON, PARAMITA)]),
            elemental("N2", "atk", NA_MV[2] * NA_LIYUE_MULT, "pyro", "normal",
                      [occ(3, ON, PARAMITA, BANEWARD)]),
            elemental("Заряженная атака (Очищение)", "atk",
                      CHARGED_MV * CA_LIYUE_MULT, "pyro", "charged",
                      [occ(3, ON, PARAMITA,TTDS, CLEANSING,
                           amplifying=VAPORIZE_PYRO)],
                      extra_tags=(CLEANSING,)),
            elemental("High Plunge", "atk", HIGH_PLUNGE_MV, "pyro", "plunge",
                      [occ(5, ON, PARAMITA,TTDS, PLUNGE,XIANYUN_FLAT_PLUNGE_BUFF,
                           amplifying=VAPORIZE_PYRO),
                       occ(1, ON, PARAMITA, PLUNGE, BANEWARD,XIANYUN_FLAT_PLUNGE_BUFF,
                           amplifying=VAPORIZE_PYRO)],
                      extra_tags=(PLUNGE,)),
            elemental("Plunge Collision", "atk", PLUNGE_COLLISION_MV, "pyro",
                      "plunge",
                      [occ(4, ON, PARAMITA,TTDS, PLUNGE, BANEWARD),
                       occ(2, ON, PARAMITA, PLUNGE,XIANYUN_FLAT_PLUNGE_BUFF)],
                      extra_tags=(PLUNGE,)),
            elemental("Кровавый цветок", "atk", BLOOD_BLOSSOM_MV, "pyro",
                      "skill",
                      [occ(2.5, ON, PARAMITA,TTDS, amplifying=VAPORIZE_PYRO)]),
        ),
        constellation_sources={
            1: (elemental("C1: Умбра (2 стака)", "atk", umbra_mv(0.60),
                          "pyro", "charged",
                          [occ(3, ON, PARAMITA,TTDS,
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
                          [occ(3, ON, PARAMITA,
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
                      [occ(6, ON, PARAMITA, CLEANSING, TTDS,
                           amplifying=VAPORIZE_PYRO),
                        occ(3, ON, PARAMITA,
                           amplifying=VAPORIZE_PYRO),],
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
                          [occ(3, ON, PARAMITA,
                               amplifying=VAPORIZE_PYRO)]),
            ),
        },
    ),

    "n2w_n2c_less_vape": with_rotation(HUTAO_KIT,
        sources=(
            elemental("N1", "atk", NA_MV[1] * NA_LIYUE_MULT, "pyro", "normal",
                      [occ(2, ON, PARAMITA, amplifying=VAPORIZE_PYRO),
                       occ(8, ON, PARAMITA, BANEWARD, TTDS),
                       occ(2, ON, PARAMITA,),]),
            elemental("N2", "atk", NA_MV[2] * NA_LIYUE_MULT, "pyro", "normal",
                      [occ(2, ON, PARAMITA, TTDS, amplifying=VAPORIZE_PYRO),
                       occ(10, ON, PARAMITA),]),
            elemental("Заряженная атака (Очищение)", "atk",
                      CHARGED_MV * CA_LIYUE_MULT, "pyro", "charged",
                      [occ(6, ON, PARAMITA, CLEANSING, TTDS,
                           amplifying=VAPORIZE_PYRO),
                        occ(3, ON, PARAMITA,),],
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
                          [occ(3, ON, PARAMITA,
                               amplifying=VAPORIZE_PYRO)]),
            ),
        },
    ),

    "nicole_sucrose_q": _nicole_sucrose_phase_a(),
    "nicole_sucrose_no_q": _nicole_sucrose_phase_b(),
}


@dataclass(frozen=True)
class HutaoRotationPhase:
    """Одна фаза ротации Ху Тао."""

    name: str
    combo: str
    tags: tuple[str, ...]
    rotation: str


@dataclass(frozen=True)
class HutaoRotation:
    """Ротация Ху Тао: фазы, которым соответствуют записи HUTAO_ROTATION_TIMES."""

    phases: tuple[HutaoRotationPhase, ...]

    @property
    def phase_count(self) -> int:
        """Число фаз — тоже часть ротации, а не отряда."""
        return len(self.phases)


#: Все текущие ротации Ху Тао с уже проставленными ей отрядными баффами.
#: Ключи HUTAO_ROTATIONS и HUTAO_ROTATION_TIMES совпадают.
HUTAO_ROTATIONS: dict[str, HutaoRotation] = {
    "xianyun_yelan_ping": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="xianyun_plunge",
            tags=(ON, PARAMITA, NOBLE),
            rotation=(
                "Мадам Пин E Q / Сянь Юнь E Q / Е Лань E Q / "
                "Ху Тао E: 3×(N1N2 + P + N1 + CA + P)"
            ),
        ),
    )),

    "yelan_mona_fischl": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c",
            tags=(),
            rotation=(
                "Е Лань E Q N2 / Фишль E/Q / Мона E Q N1 / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),

    "ping_mona_fischl": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c_less_vape",
            tags=(),
            rotation=(
                "Мадам Пин E Q / Фишль E/Q / Мона E Q N1 / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),

    "pingmo_qing_n2w_n2c": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c_less_vape",
            tags=(),
            rotation=(
                "Мадам Пин EQ / Е Лань EQ /Цин Пин EQ/"
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),

    "xingqiu_zhongli_yelan": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Ротация 1: Q Ху Тао",
            combo="c1_q",
            tags=(ON, PARAMITA, NOBLE),
            rotation=(
                "Син Цю E Q / Чжунли hE / Е Лань E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2"
            ),
        ),
        HutaoRotationPhase(
            name="Ротация 2: без Q Ху Тао",
            combo="c1_no_q",
            tags=(ON, PARAMITA, NOBLE),
            rotation=(
                "Син Цю E Q / Чжунли hE / Е Лань E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2"
            ),
        ),
    )),
    "yelan_citlali_xingqiu": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Ротация 1: Q Ху Тао",
            combo="c1_q",
            tags=(TTDS,),
            rotation=(
                "Е Лань E Q / Син Цю E Q / Ситлали E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2"
            ),
        ),
        HutaoRotationPhase(
            name="Ротация 2: без Q Ху Тао",
            combo="c1_no_q",
            tags=(TTDS,),
            rotation=(
                "Е Лань E Q / Син Цю E Q / Ситлали E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2"
            ),
        ),
    )),
    "yelan_xilonen_xingqiu": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Ротация 1: Q Ху Тао",
            combo="c1_q",
            tags=(),
            rotation=(
                "Е Лань E Q / Шилонен E N2 / Син Цю E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2"
            ),
        ),
        HutaoRotationPhase(
            name="Ротация 2: без Q Ху Тао",
            combo="c1_no_q",
            tags=(),
            rotation=(
                "Е Лань E Q / Шилонен E N2 / Син Цю E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2"
            ),
        ),
    )),
    "xingqiu_zhongli_nicole": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Ротация 1: Q Ху Тао",
            combo="c1_q",
            tags=(ON, PARAMITA, THEOSIS, NOBLE),
            rotation=(
                "Син Цю E Q / Чжунли hE / Николь E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2"
            ),
        ),
        HutaoRotationPhase(
            name="Ротация 2: без Q Ху Тао",
            combo="c1_no_q",
            tags=(ON, PARAMITA, THEOSIS, NOBLE),
            rotation=(
                "Син Цю E Q / Чжунли hE / Николь E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2"
            ),
        ),
    )),
    "qingping_xingqiu": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Ротация 1: Q Ху Тао",
            combo="c1_q",
            tags=(ON, PARAMITA, NOBLE, TTDS),
            rotation=(
                "Мадам Пин E Q / Син Цю E Q / Цин Пин E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2"
            ),
        ),
        HutaoRotationPhase(
            name="Ротация 2: без Q Ху Тао",
            combo="c1_no_q",
            tags=(ON, PARAMITA, NOBLE, TTDS),
            rotation=(
                "Мадам Пин E Q / Син Цю E Q / Цин Пин E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2"
            ),
        ),
    )),
    "qingping_yelan": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Ротация 1: Q Ху Тао",
            combo="c1_q",
            tags=(ON, PARAMITA, NOBLE, TTDS),
            rotation=(
                "Мадам Пин E Q / Е Лань E Q / Цин Пин E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2"
            ),
        ),
        HutaoRotationPhase(
            name="Ротация 2: без Q Ху Тао",
            combo="c1_no_q",
            tags=(ON, PARAMITA, NOBLE, TTDS),
            rotation=(
                "Мадам Пин E Q / Е Лань E Q / Цин Пин E Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2"
            ),
        ),
    )),
    "nicole_sucrose_xingqiu": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Ротация 1: Q Ху Тао + Q Сахарозы",
            combo="nicole_sucrose_q",
            tags=(),
            rotation=(
                "Син Цю E dash N1 Q N1 / Николь E Q N1 / "
                "Сахароза E dash Q / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2 / "
                "Син Цю N4"
            ),
        ),
        HutaoRotationPhase(
            name="Ротация 2: без Q Ху Тао и без Q Сахарозы",
            combo="nicole_sucrose_no_q",
            tags=(),
            rotation=(
                "Син Цю E dash N1 Q N1 / Николь E Q N1 / "
                "Сахароза E dash / "
                "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2 / "
                "Син Цю N4"
            ),
        ),
    )),

    # Двухгидро отряды: n2w_n2c (оба XQ+Yelan, а также Yelan+Mona) или less_vape.
    "yelan_mona_fischl_less_vape": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c_less_vape",
            tags=(),
            rotation=(
                "Е Лань E Q N2 / Фишль E/Q / Мона E Q N1 / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),
    "xingqiu_zhongli_yelan_n2w_n2c": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c",
            tags=(ON, PARAMITA, NOBLE),
            rotation=(
                "Син Цю E Q / Чжунли hE / Е Лань E Q / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),
    "xingqiu_zhongli_yelan_less_vape": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c_less_vape",
            tags=(ON, PARAMITA, NOBLE),
            rotation=(
                "Син Цю E Q / Чжунли hE / Е Лань E Q / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),
    "yelan_citlali_xingqiu_n2w_n2c": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c",
            tags=(TTDS,),
            rotation=(
                "Е Лань E Q / Син Цю E Q / Ситлали E Q / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),
    "yelan_citlali_xingqiu_less_vape": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c_less_vape",
            tags=(TTDS,),
            rotation=(
                "Е Лань E Q / Син Цю E Q / Ситлали E Q / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),
    "yelan_xilonen_xingqiu_n2w_n2c": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c",
            tags=(),
            rotation=(
                "Е Лань E Q / Шилонен E N2 / Син Цю E Q / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),
    "yelan_xilonen_xingqiu_less_vape": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c_less_vape",
            tags=(),
            rotation=(
                "Е Лань E Q / Шилонен E N2 / Син Цю E Q / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),
    "qingping_xingqiu_less_vape": HutaoRotation(phases=(
        HutaoRotationPhase(
            name="Единая ротация",
            combo="n2w_n2c_less_vape",
            tags=(ON, PARAMITA, NOBLE, TTDS),
            rotation=(
                "Мадам Пин E Q / Син Цю E Q / Цин Пин E Q / "
                "Ху Тао E 3(N2W N2C) 6(N2CD)"
            ),
        ),
    )),
}


#: Тайминги фаз: для каждой фазы — время всех персонажей этой ротации.
HUTAO_ROTATION_TIMES: dict[str, tuple[dict[str, float], ...]] = {
    "xianyun_yelan_ping": (
        {"Ху Тао": 10.6, "Сянь Юнь": 3.0, "Е Лань": 2.9,
         "Мадам Пин": 2.1},
    ),
    "yelan_mona_fischl": (
        {"Ху Тао": 12.0, "Е Лань": 2.9, "Мона": 2.87, "Фишль": 1.2},
    ),
    "ping_mona_fischl": (
        {"Ху Тао": 12.0, "Мадам Пин": 2.1, "Мона": 2.87, "Фишль": 1.2},
    ),

    "pingmo_qing_n2w_n2c": (
        {"Ху Тао": 12.0, "Е Лань": 2.9, "Мадам Пин": 2.1, "Цин Пин": 1.6},
    ),

    "xingqiu_zhongli_yelan": (
        {"Ху Тао": 13.1, "Син Цю": 4.4, "Чжунли": 1.6,
         "Е Лань": 3.6},
        {"Ху Тао": 11.7, "Син Цю": 5.8, "Чжунли": 1.6,
         "Е Лань": 3.6},
    ),
    "yelan_citlali_xingqiu": (
        {"Ху Тао": 13.3, "Е Лань": 3.6, "Ситлали": 2.8,
         "Син Цю": 3.2},
        {"Ху Тао": 11.9, "Е Лань": 3.6, "Ситлали": 2.8,
         "Син Цю": 3.4},
    ),
    "yelan_xilonen_xingqiu": (
        {"Ху Тао": 13.3, "Е Лань": 3.6, "Шилонен": 1.3,
         "Син Цю": 3.2},
        {"Ху Тао": 11.9, "Е Лань": 3.6, "Шилонен": 1.3,
         "Син Цю": 3.4},
    ),
    "xingqiu_zhongli_nicole": (
        {"Ху Тао": 13.1, "Син Цю": 4.4, "Чжунли": 1.6,
         "Николь": 2.7},
        {"Ху Тао": 11.7, "Син Цю": 5.8, "Чжунли": 1.6,
         "Николь": 2.7},
    ),
    "qingping_xingqiu": (
        {"Ху Тао": 13.1, "Мадам Пин": 2.1, "Цин Пин": 1.6,
         "Син Цю": 4.0},
        {"Ху Тао": 11.7, "Мадам Пин": 2.1, "Цин Пин": 1.6,
         "Син Цю": 4.0},
    ),
    "qingping_yelan": (
        {"Ху Тао": 13.1, "Мадам Пин": 2.1, "Цин Пин": 1.6,
         "Е Лань": 3.6},
        {"Ху Тао": 11.7, "Мадам Пин": 2.1, "Цин Пин": 1.6,
         "Е Лань": 3.6},
    ),
    "nicole_sucrose_xingqiu": (
        {"Ху Тао": 13.13, "Син Цю": 4.35, "Сахароза": 1.01,
         "Николь": 2.67},
        {"Ху Тао": 11.67, "Син Цю": 5.82, "Сахароза": 1.01,
         "Николь": 2.67},
    ),
    "yelan_mona_fischl_less_vape": (
        {"Ху Тао": 12.0, "Е Лань": 2.9, "Мона": 2.87, "Фишль": 1.2},
    ),
    "xingqiu_zhongli_yelan_n2w_n2c": (
        {"Ху Тао": 12.0, "Син Цю": 4.4, "Чжунли": 1.6,
         "Е Лань": 2.9},
    ),
    "xingqiu_zhongli_yelan_less_vape": (
        {"Ху Тао": 12.0, "Син Цю": 4.4, "Чжунли": 1.6,
         "Е Лань": 2.9},
    ),
    "yelan_citlali_xingqiu_n2w_n2c": (
        {"Ху Тао": 12.0, "Е Лань": 2.9, "Ситлали": 2.8,
         "Син Цю": 3.2},
    ),
    "yelan_citlali_xingqiu_less_vape": (
        {"Ху Тао": 12.0, "Е Лань": 2.9, "Ситлали": 2.8,
         "Син Цю": 3.2},
    ),
    "yelan_xilonen_xingqiu_n2w_n2c": (
        {"Ху Тао": 12.0, "Е Лань": 2.9, "Шилонен": 1.3,
         "Син Цю": 3.2},
    ),
    "yelan_xilonen_xingqiu_less_vape": (
        {"Ху Тао": 12.0, "Е Лань": 2.9, "Шилонен": 1.3,
         "Син Цю": 3.2},
    ),
    "qingping_xingqiu_less_vape": (
        {"Ху Тао": 12.0, "Мадам Пин": 2.1, "Цин Пин": 1.6,
         "Син Цю": 4.0},
    ),
}


#: Семейство отряда -> выбранная ротация по умолчанию. Меняйте значение
#: на другой совместимый ключ из HUTAO_ROTATIONS, чтобы переключить отряд.
#: Профиль должен содержать всех персонажей отряда; число фаз берётся из
#: самого профиля. Ping-варианты с другим набором Гидро берут свой профиль.
HUTAO_TEAM_ROTATIONS: dict[str, str] = {
    "xianyun_yelan_ping": "xianyun_yelan_ping",
    # Исключение: Yelan+Mona остаётся на обычном n2w_n2c.
    "yelan_mona_fischl": "yelan_mona_fischl",
    "ping_mona_fischl": "ping_mona_fischl",
    "xingqiu_zhongli_yelan": "xingqiu_zhongli_yelan_n2w_n2c",
    "xingqiu_zhongli_yelan_less_vape": "xingqiu_zhongli_yelan_less_vape",
    "yelan_citlali_xingqiu": "yelan_citlali_xingqiu_n2w_n2c",
    "yelan_citlali_xingqiu_less_vape": "yelan_citlali_xingqiu_less_vape",
    "yelan_xilonen_xingqiu": "yelan_xilonen_xingqiu_n2w_n2c",
    "yelan_xilonen_xingqiu_less_vape": "yelan_xilonen_xingqiu_less_vape",
    "xingqiu_zhongli_nicole": "xingqiu_zhongli_nicole",
    "qingping_xingqiu": "qingping_xingqiu_less_vape",
    "qingping_yelan": "qingping_yelan",
    "nicole_sucrose_xingqiu": "nicole_sucrose_xingqiu",
    "pingmo_qing_n2w_n2c": "pingmo_qing_n2w_n2c",
}


def resolve_rotation(
    name: str,
    members: Iterable[str] | None = None,
) -> tuple[HutaoRotation, tuple[dict[str, float], ...]]:
    """Достать ротацию и её тайминги, проверив совместимость с отрядом.

    Число фаз определяется самой ротацией, а не билдером отряда.
    """
    rotation = HUTAO_ROTATIONS[name]
    times = HUTAO_ROTATION_TIMES[name]
    if len(rotation.phases) != len(times):
        raise ValueError(
            f"{name}: фаз в ротации {len(rotation.phases)}, "
            f"а наборов времени {len(times)}"
        )
    if members is not None:
        required = set(members)
        for index, phase_times in enumerate(times, 1):
            missing = required - set(phase_times)
            if missing:
                raise ValueError(
                    f"{name}: в фазе {index} нет времени для "
                    f"{', '.join(sorted(missing))}"
                )
    return rotation, times


def available_rotations(
    members: Iterable[str] | None = None,
    phases: int | None = None,
) -> tuple[str, ...]:
    """Ключи ротаций, подходящих отряду по составу и числу фаз."""
    required = set(members) if members is not None else None
    result = []
    for name, rotation in HUTAO_ROTATIONS.items():
        times = HUTAO_ROTATION_TIMES.get(name)
        if times is None:
            continue
        if len(rotation.phases) != len(times):
            continue
        if phases is not None and len(rotation.phases) != phases:
            continue
        if required is not None and not all(
            required <= set(phase_times) for phase_times in times
        ):
            continue
        result.append(name)
    return tuple(result)


def rotation_patch(phase: HutaoRotationPhase, time_value: float):
    """Патч сборки Ху Тао для фазы ротации."""
    def apply(build: Build) -> Build:
        build = replace(build, character=HUTAO_COMBO_DICT[phase.combo],
                        time=time_value)
        return add_state_tags(build, *phase.tags)

    return apply
