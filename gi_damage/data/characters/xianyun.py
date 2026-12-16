"""Сянь Юнь (Цапля) — Анемо, катализатор, 5★, Ли Юэ."""

from __future__ import annotations
from dataclasses import replace

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import LIYUE
from ..tags import *

XIANYUN_NAME = "Сянь Юнь"
RARITY = 5
C0_COST = 1

E_MV = 0.4464
WAVE_MV = 2.088
Q_MV = 1.944
STARWICKER_MV = 0.7056
STARWICKER_HITS = 6

E_MV_C5 = E_MV * 1.14
WAVE_MV_C5 = WAVE_MV * 1.14
Q_MV_C3 = Q_MV * 1.14

XIANYUN_TIME = 3.0


def _a2_flat(ctx) -> float:
    c = ctx.owner_constellation()
    if c >= 2:
        return min(4.0 * ctx.own("atk"), 18000.0)
    return min(2.0 * ctx.own("atk"), 9000.0)


def _c3_q(src):
    return replace(src, mv=Q_MV_C3)


def _c5_e(src):
    return replace(src, mv=E_MV_C5)


def _c5_wave(src):
    return replace(src, mv=WAVE_MV_C5)


XIANYUN_KIT = Character(
    name=XIANYUN_NAME,
    element="anemo",
    weapon_type="catalyst",
    faction=LIYUE,
    enlightened=True,
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.ATK_PCT, S.BASE_ATK),
    stats={
        S.BASE_HP: 10409.0,
        S.BASE_ATK: 335.0,
        S.BASE_DEF: 573.0,
        S.ATK_PCT: 0.288,
        S.CRIT_VALUE: 0.6,
    },
    buffs=(
        Buff("res_reduction", 0.40, target=TEAM,requires=(ON,),
             source="Пассивка −40% сопротивления активному персонажу"),
        Buff("crit_rate.plunge", 0.04, target=TEAM,
             requires=(PLUNGE,),
             source="Galefeather Pursuit: +10% КШ падающих атак"),
        Buff("crit_value.plunge", 0.08, target=TEAM,
             requires=(PLUNGE,),
             source="Galefeather Pursuit: +10% КШ падающих атак (CV)"),
        Buff("crit_dmg.plunge", 0.28, target=TEAM,
             requires=(PLUNGE,),
             source="Galefeather Pursuit: +28% КУ падающих атак"),
        Buff("crit_value.plunge", 0.28, target=TEAM,
             requires=(PLUNGE,),
             source="Galefeather Pursuit: +28% КУ падающих атак (CV)"),
        Buff(f"{S.FLAT_DMG}.plunge", _a2_flat, target=TEAM,
             requires=(PLUNGE,XIANYUN_FLAT_PLUNGE_BUFF,),
             source="Consider, the Adeptus in Her Realm: +200%/400% АТК "
                    "к падающей атаке"),
    ),
    sources=(),
    constellations={
        1: Constellation(number=1, name="C1",
        buffs=(Buff("crit_dmg.plunge", 0.04, target=TEAM,
             requires=(PLUNGE,),
             source="C1: Galefeather Pursuit: +4% КУ падающих атак"),
        Buff("crit_value.plunge", 0.04, target=TEAM,
             requires=(PLUNGE,),
             source="C1: Galefeather Pursuit: +4% КУ падающих атак (CV)"),)),
        2: Constellation(
            number=2, name="C2",
            buffs=(Buff(S.ATK_PCT, 0.20, target=SELF,
                        source="C2: +20% АТК после Небесной лестницы"),),
        ),
        3: Constellation(
            number=3, name="C3",
            patches={"Q": _c3_q},
        ),
        4: Constellation(number=4, name="C4"),
        5: Constellation(
            number=5, name="C5",
            patches={"E": _c5_e, "Driftcloud Wave": _c5_wave},
        ),
        6: Constellation(
            number=6, name="C6",
            buffs=(Buff(S.DEF_IGNORE, 0.30, target=TEAM,
                        source="C4: −30% ЗЩ противников (def_ignore)"),),
        ),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. Саппорт падающих атак.",
)

XIANYUN_COMBO_DICT = {
    "support": with_rotation(
        XIANYUN_KIT,
        sources=(
            elemental("E", "atk", E_MV, "anemo", "skill", [occ(1, ON)]),
            elemental("Driftcloud Wave", "atk", WAVE_MV, "anemo", "plunge",
                      [occ(1, ON)]),
            elemental("Q", "atk", Q_MV, "anemo", "burst", [occ(1, ON)]),
            elemental("Starwicker", "atk", STARWICKER_MV, "anemo", "burst",
                      [occ(STARWICKER_HITS, OFF)]),
        ),
    ),
}
