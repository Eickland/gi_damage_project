"""Гань Юй / Цин Пин / Мадам Пин / Водяница."""

from __future__ import annotations

from ....core.buffs import Buff
from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags, with_rotation
from ....core.stats import S
from ....data.artifacts import (BLIZZARD, EMPYREAN, MILLELITH, NOBLESSE)
from ....data.artifacts_presets import (STANDART_SUBSTAT_FULL_HP_PRESET,
                                           stats_with_preset)
from ....data.characters.ganyu import (GANYU_COMBO_DICT, GANYU_EXTRA_E_TIME,
                                      GANYU_KIT, GANYU_NAME)
from ....data.characters.ping import PING_COMBO_DICT, PING_KIT, PING_NAME
from ....data.characters.qingping import (QING_COMBO_DICT, QING_KIT,
                                          QING_NAME)
from ....data.characters.vodyanitsa import (VODYA_COMBO_DICT,
                                            VODYANITSA_KIT,
                                            vodyanitsa_elem_bonus)
from ....data.tags import (BANEWARD, BANEWARD_OFF, CLEANSING, CLEANSING_OFF,
                          OFF, ON, TTDS, VODYA_LEAD_ELEM)
from ....data.weapons import (CODEX_FAVONIUS, DEATHMATCH, SONG_OF_STILLNESS,
                             TTDS_CATALYSATOR)
from ..._shared.ganyu_vodya import off_field_first, tag_first

NAME = "C1R0 Гань Юй, C6R0 Цин Пин, C0R0 Мадам Пин, C0R0 Водяница"
ROTATION = ("Цин Пин E Q / Мадам Пин E Q / Водяница E / "
            "Гань Юй E (C Q C) 4[C]")

GANYU_TIME = 13.5 + GANYU_EXTRA_E_TIME
QING_TIME = 1.6
PING_TIME = 2.1
VODYA_TIME = 1.5


def _vodya_flat(ctx) -> float:
    hp = ctx.stat("Водяница", "hp", frozenset({OFF}))
    return vodyanitsa_elem_bonus(hp)


def _ganyu():
    sources = tag_first(GANYU_COMBO_DICT["cryo2_c5"].sources,
                        VODYA_LEAD_ELEM, 25)
    sources = tag_first(sources, CLEANSING, 8, source_tag=True)
    sources = tag_first(sources, BANEWARD, 8)
    return with_rotation(GANYU_KIT, sources=sources)


def _qing():
    sources = off_field_first(QING_COMBO_DICT["eq"].sources, 10)
    sources = tag_first(sources, VODYA_LEAD_ELEM, 10)
    sources = tag_first(sources, CLEANSING_OFF, 10, source_tag=True)
    sources = tag_first(sources, BANEWARD_OFF, 10)
    return with_rotation(QING_KIT, sources=sources)


def _ping():
    sources = off_field_first(PING_COMBO_DICT["eq_liyue2"].sources, 10)
    sources = tag_first(sources, VODYA_LEAD_ELEM, 10)
    return with_rotation(PING_KIT, sources=sources)


def make_team(name: str = NAME) -> Team:
    ganyu = Build(
        character=_ganyu(), constellation=1,
        weapon=SONG_OF_STILLNESS.at(5), artifacts=(BLIZZARD,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466 * 3, "dmg_bonus.cryo": 0.466,
            S.CRIT_VALUE: 0.622}),
        time=GANYU_TIME)
    qing = Build(
        character=_qing(), constellation=6,
        weapon=CODEX_FAVONIUS.at(5), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466, S.CRIT_VALUE: 0.622}),
        time=QING_TIME)
    ping = Build(
        character=_ping(), constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466, S.CRIT_VALUE: 0.622}),
        time=PING_TIME)
    vodya = Build(
        character=VODYA_COMBO_DICT["off_field"], constellation=0,
        weapon=TTDS_CATALYSATOR.at(5), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset({S.HP_PCT: 0.466 * 3},
                                             preset=STANDART_SUBSTAT_FULL_HP_PRESET),
        time=VODYA_TIME)

    team_buffs = (
        Buff("flat_dmg.hydro", _vodya_flat, target="team",
             requires=(VODYA_LEAD_ELEM, OFF),
             source="Водяница: 10 стаков на off-field"),
        Buff("flat_dmg.cryo", _vodya_flat, target="team",
             requires=(VODYA_LEAD_ELEM, OFF),
             source="Водяница: 10 стаков на off-field"),
    )

    phase = Phase(
        "Единая ротация", 1,
        builds={
            GANYU_NAME: lambda b: add_state_tags(b, TTDS),
            QING_NAME: lambda b: b,
            PING_NAME: lambda b: b,
        },
        rotation=ROTATION,
    )
    return Team(
        name=name, builds=[ganyu, qing, ping, vodya],
        enemy=Enemy(res={"cryo": 0.1, "hydro": 0.1},
                    def_mult=0.4875, elevation=0.0),
        buffs=team_buffs, rotation=ROTATION, config=Config(),
        phases=(phase,))


def all_teams():
    return {NAME: make_team()}
