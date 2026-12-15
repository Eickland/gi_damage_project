"""
Мадам Пин — гидро, копьё. Легендарный персонаж (5★), саппорт. Ли Юэ.

База: HP 12 368, АТК 359, ЗЩ 811, крит-вэлью 0.984
(5% КШ / 50% КУ + 38.4% КУ за возвышение).

Упрощённая модель:
    E Sanctifying Strains — 177.1% АТК (C3: 202.43%);
    Q Threefold Heart-Strings — 381.6% АТК (C5: 436.17%);
    проявления Энигм — 226.8% / 226.8% / 277.2% АТК
    (C5: 259.23% / 259.23% / 316.84%);
    комбо "eq" — 16 проявлений, "eq_liyue2" — 24 (2 союзника Ли Юэ).

Очищение — по 8 усиленных ударов на каждого из Ху Тао / Е Лань / Син Цю /
    Чжунли / Пин (не более 5 стаков одновременно), тег CLEANSING
    (на поле) или CLEANSING_OFF (вне поля).
    на поле N/C/P: +131.3% АТК Пин (C3: 150.08%), кап АТК 2500 (C1: 3000);
    вне поля E/Q: +58.3% АТК Пин (C3: 66.64%), тот же кап;
    C2: множитель ×1.5.

Панорама: +1.6% элементального урона команде за 100 АТК, максимум 40%.
C1: +30% АТК Пин от трёх проявлений и +20% АТК от Панорамы.
C4: 30% снижения ЗЩ — упрощённо как def_ignore 30% команде.
C6: +100% крит. урона команде; 7 ударов НА Пин по 360% АТК.
"""

from __future__ import annotations
from dataclasses import replace  # noqa: F401 — для patches= в файлах отрядов

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

PING_NAME = "Мадам Пин"

RARITY = 5
C0_COST = 1

SKILL_MV = 1.771
SKILL_MV_C3 = 2.0243
BURST_MV = 3.816
BURST_MV_C5 = 4.3617
VISTA_ON_MV = 2.268
VISTA_ON_CLEANSING_NAME = "Vista: Lake Lotus (Очищение)"
VISTA_OFF_MV = 2.268
VISTA_SELF_MV = 2.772
VISTA_ON_MV_C5 = 2.5923
VISTA_OFF_MV_C5 = 2.5923
VISTA_SELF_MV_C5 = 3.1684

CLEANSING_ON_MV = 1.313
CLEANSING_OFF_MV = 0.583
CLEANSING_ON_MV_C3 = 1.5008
CLEANSING_OFF_MV_C3 = 0.6664
CLEANSING_ATK_CAP = 2500.0
CLEANSING_ATK_CAP_C1 = 3000.0
CLEANSING_C2_MULT = 1.5

PANORAMA_PER_100 = 0.016
PANORAMA_CAP = 0.40
C1_ATK_STACKS = 0.30
C1_PANORAMA_ATK = 0.20

PING_TIME = 2.1


def _cleansing_value(ctx, on_field: bool) -> float:
    c = ctx.owner_constellation()
    base = ((CLEANSING_ON_MV_C3 if on_field else CLEANSING_OFF_MV_C3)
            if c >= 3 else
            (CLEANSING_ON_MV if on_field else CLEANSING_OFF_MV))
    if c >= 2:
        base *= CLEANSING_C2_MULT
    cap = CLEANSING_ATK_CAP_C1 if c >= 1 else CLEANSING_ATK_CAP
    return base * min(ctx.own("atk"), cap)


def _panorama_bonus(ctx) -> float:
    return min(PANORAMA_CAP, PANORAMA_PER_100 * ctx.own("atk") / 100.0)


def _baneward_active(ctx) -> bool:
    return ctx.has(ENLIGHTENED_RESONANCE)


def _baneward_atk(ctx) -> float:
    return 0.30 if _baneward_active(ctx) else 0.0


def _baneward_cleansing(ctx, on_field: bool) -> float:
    return _cleansing_value(ctx, on_field) if _baneward_active(ctx) else 0.0


def _c3_skill(src):
    return replace(src, mv=SKILL_MV_C3)


def _c5_burst(src):
    return replace(src, mv=BURST_MV_C5)


def _c5_vista_on(src):
    return replace(src, mv=VISTA_ON_MV_C5)


def _c5_vista_off(src):
    return replace(src, mv=VISTA_OFF_MV_C5)


def _c5_vista_self(src):
    return replace(src, mv=VISTA_SELF_MV_C5)


PING_KIT = Character(
    name=PING_NAME,
    element="hydro",
    weapon_type="polearm",
    faction=LIYUE,
    enlightened=True,
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.ATK_PCT, S.BASE_ATK),
    stats={
        S.BASE_HP: 12368.0,
        S.BASE_ATK: 359.0,
        S.BASE_DEF: 811.0,
        S.CRIT_VALUE: 0.984,
    },
    buffs=(
        Buff(f"{S.FLAT_DMG}.{CLEANSING}",
             lambda ctx: _cleansing_value(ctx, True),
             target=TEAM, requires=(CLEANSING,),
             source="Очищение (на поле): +131.3% АТК Пин к удару"),
        Buff(f"{S.FLAT_DMG}.{CLEANSING_OFF}",
             lambda ctx: _cleansing_value(ctx, False),
             target=TEAM, requires=(CLEANSING_OFF,),
             source="Очищение (вне поля): +58.3% АТК Пин к E/Q"),
        Buff(S.DMG_BONUS, _panorama_bonus, target=TEAM,
             source="Сохранённая панорама: +1.6% элементального урона "
                    "за 100 АТК, максимум 40%"),
        Buff(S.ATK_PCT, _baneward_atk, target=TEAM,
             requires=(ENLIGHTENED_RESONANCE, ENLIGHTENED),
             source="Enlightenment: Baneward: +30% АТК Пин и "
                    "Просветлённым"),
        Buff(S.FLAT_DMG,
             lambda ctx: _baneward_cleansing(ctx, True),
             target=TEAM, requires=(ENLIGHTENED_RESONANCE, ENLIGHTENED, BANEWARD),
             source="Baneward: дополнительный стак Очищения"),
        Buff(S.FLAT_DMG,
             lambda ctx: _baneward_cleansing(ctx, False),
             target=TEAM,
             requires=(ENLIGHTENED_RESONANCE, ENLIGHTENED, BANEWARD_OFF),
             source="Baneward: дополнительный стак Очищения (E/Q)"),
    ),
    sources=(),
    constellations={
        1: Constellation(
            number=1, name="C1",
            buffs=(
                Buff(S.ATK_PCT, C1_ATK_STACKS, target=SELF,
                     source="C1: +30% АТК за три проявления"),
                Buff(S.ATK_PCT, C1_PANORAMA_ATK, target=SELF,
                     source="C1: +20% АТК от Панорамы"),
            ),
        ),
        2: Constellation(number=2, name="C2"),
        3: Constellation(
            number=3, name="C3",
            patches={"Sanctifying Strains": _c3_skill},
        ),
        4: Constellation(
            number=4, name="C4",
            buffs=(Buff(S.DEF_IGNORE, 0.30, target=TEAM,
                        source="C4: −30% ЗЩ противников (def_ignore)"),),
        ),
        5: Constellation(
            number=5, name="C5",
            patches={
                "Threefold Heart-Strings": _c5_burst,
                "Vista: Lake Lotus": _c5_vista_on,
                VISTA_ON_CLEANSING_NAME: _c5_vista_on,
                "Vista: Mountain Pavilion": _c5_vista_off,
                "Vista: Arbored Zithersong": _c5_vista_self,
            },
        ),
        6: Constellation(
            number=6, name="C6",
            buffs=(
                Buff(S.CRIT_DMG, 1.0, target=TEAM,
                     source="C6: +100% крит. урона команде"),
                Buff(S.CRIT_VALUE, 1.0, target=TEAM,
                     source="C6: +100% крит. урона команде"),
            ),
            sources=(
                elemental("C6: Удар посоха", "atk", 3.6, "hydro", "normal",
                          [occ(7, ON)]),
            ),
        ),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. Гидро-саппорт Ли Юэ.",
)


def _ping_sources(liyue2: bool):
    lake = 5 if liyue2 else 3
    mountain = 6 if liyue2 else 4
    zither = 8 if liyue2 else 5
    # В отряде с Liyue-пассивкой все 5 лотосов идут под Очищением.
    lake_tagged = min(5, lake)
    lake_plain = lake - lake_tagged
    sources = [
        elemental("Sanctifying Strains", "atk", SKILL_MV, "hydro", "skill",
                  [occ(1, ON)]),
        elemental("Threefold Heart-Strings", "atk", BURST_MV, "hydro", "burst",
                  [occ(1, ON)]),
    ]
    if lake_tagged:
        sources.append(elemental(
            VISTA_ON_CLEANSING_NAME, "atk", VISTA_ON_MV, "hydro", "skill",
            [occ(lake_tagged, OFF, CLEANSING, VV_HYDRO)],
            extra_tags=(CLEANSING,)))
    if lake_plain:
        sources.append(elemental(
            "Vista: Lake Lotus", "atk", VISTA_ON_MV, "hydro", "skill",
            [occ(lake_plain, OFF, VV_HYDRO)]))
    sources.extend((
        elemental("Vista: Mountain Pavilion", "atk", VISTA_OFF_MV, "hydro",
                  "burst", [occ(mountain, OFF, BANEWARD, VV_HYDRO)]),
        elemental("Vista: Arbored Zithersong", "atk", VISTA_SELF_MV, "hydro",
                  "burst", [occ(zither, OFF)]),
    ))
    return tuple(sources)


PING_COMBO_DICT = {
    "eq": with_rotation(PING_KIT, sources=_ping_sources(False)),
    "eq_liyue2": with_rotation(PING_KIT, sources=_ping_sources(True)),
}
