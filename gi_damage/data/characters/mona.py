"""Мона — Гидро, катализатор, 5★, Мондштадт/Ведьмовство."""

from __future__ import annotations

from ...core.buffs import SELF, TEAM, Buff
from ...core.entities import Character, Constellation, with_rotation
from ...core.sources import elemental, occ
from ...core.stats import S
from ..factions import WITCHCRAFT
from ..tags import *

MONA_NAME = "Мона"
RARITY = 5
C0_COST = 1


MONA_KIT = Character(
    name=MONA_NAME,
    element="hydro",
    weapon_type="catalyst",
    faction=WITCHCRAFT,
    default_field=OFF,
    crit_mode="balance",
    support_stats=(S.BASE_EM, S.ATK_PCT),
    stats={
        S.BASE_HP: 10409.0,
        S.BASE_ATK: 335.0,
        S.BASE_DEF: 653.0,
        S.CRIT_VALUE: 0.6,
    },
    buffs=(
        # Q: Омен — бонус урона всей команде.
        Buff(S.DMG_BONUS, 0.50, target=TEAM,
             source="Звёздный фантазм: +60% урона всей команде"),
        # A4: 20% от восстановления энергии в гидро-урон.
        Buff("dmg_bonus.hydro", 0.064, target=SELF,
             source="Пусть судьба кинет кости: +6.4% гидро урона"),
    ),
    sources=(),
    constellations={
        1: Constellation(
            number=1, name="C1",
            buffs=(
                Buff("reaction_bonus.vaporize", 0.15, target=TEAM,
                     source="C1: +15% урона Пара"),
                Buff("reaction_bonus.electrocharged", 0.15, target=TEAM,
                     source="C1: +15% урона Заряжен"),
            ),
        ),
        2: Constellation(
            number=2, name="C2",
            buffs=(Buff(S.BASE_EM, 80.0, target=TEAM,
                        source="C2: +80 МС отряду"),),
        ),
        3: Constellation(number=3, name="C3"),
        4: Constellation(
            number=4, name="C4",
            buffs=(
                Buff(S.CRIT_RATE, 0.15, target=TEAM,
                     source="C4: +15% КШ отряду"),
                Buff(S.CRIT_VALUE, 0.3, target=TEAM,
                     source="C4: +15% КШ отряду"),
                Buff(S.CRIT_DMG, 0.15, target=TEAM,
                     source="C4: +15% КУ Ведьмовским"),
            ),
        ),
        5: Constellation(number=5, name="C5"),
        6: Constellation(number=6, name="C6"),
    },
    note="Легендарный персонаж (5★), C0 стоит 1 кост. Ведьмовская.",
)

MONA_COMBO_DICT = {
    "mona_support": with_rotation(
        MONA_KIT,
        sources=(
            elemental("E (tick)", "atk", 0.576, "hydro", "skill",
                      [occ(4, ON)]),
            elemental("E (explosion)", "atk", 2.3904, "hydro", "skill",
                      [occ(1, ON)]),
            elemental("Q (initial)", "atk", 7.9632, "hydro", "burst",
                      [occ(1, ON)]),
            elemental("Q (explosion)", "atk", 7.9632, "hydro", "burst",
                      [occ(1, ON)]),
            elemental("Q (break)", "atk", 7.9632, "hydro", "burst",
                      [occ(1, ON)]),
            elemental("N1", "atk", 0.90, "hydro", "normal", [occ(1, ON)]),
            elemental("CA", "atk", 1.50, "hydro", "charged", [occ(1, ON)]),
        ),
    ),
}
