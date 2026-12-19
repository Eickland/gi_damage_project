"""Гань Юй / Эскоффье / Мадам Пин / Водяница."""

from __future__ import annotations

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags, with_rotation
from ....core.stats import S
from ....data.artifacts import (BLIZZARD, EMPYREAN, GOLDEN_TROUPE,
                               MILLELITH)
from ....data.artifacts_presets import (STANDART_SUBSTAT_FULL_HP_PRESET,
                                           stats_with_preset)
from ....data.characters.escoffier import (ESCOFFIER_COMBO_DICT,
                                          ESCOFFIER_NAME)
from ....data.characters.ganyu import (GANYU_COMBO_DICT, GANYU_EXTRA_E_TIME,
                                      GANYU_KIT, GANYU_NAME)
from ....data.characters.ping import PING_COMBO_DICT, PING_KIT, PING_NAME
from ....data.characters.vodyanitsa import VODYA_COMBO_DICT, VODYANITSA_KIT
from ....data.tags import (BANEWARD, CLEANSING, ESCOFFIER_C2, OFF, ON,
                          TTDS,
                          VODYA_LEAD_ELEM)
from ....data.weapons import (DEATHMATCH, FAV_LANCE, SONG_OF_STILLNESS,
                             TTDS_CATALYSATOR)
from ..._shared.ganyu_vodya import tag_first

NAME = "C1R0 Гань Юй, C0R0 Эскоффье, C0R0 Мадам Пин, C0R0 Водяница"
ROTATION = "Эскоффье E / Мадам Пин E Q / Водяница E / Гань Юй E (C Q C) 4[C]"

GANYU_TIME = 13.5 + GANYU_EXTRA_E_TIME
ESCOFFIER_TIME = 1.2
PING_TIME = 2.1
VODYA_TIME = 1.5


def _ganyu(escoffier_c: int = 0):
    sources = tag_first(GANYU_COMBO_DICT["cryo2_c5"].sources,
                        VODYA_LEAD_ELEM, 25)
    sources = tag_first(sources, CLEANSING, 6, source_tag=True)
    sources = tag_first(sources, BANEWARD, 6)
    if escoffier_c >= 2:
        sources = tag_first(sources, ESCOFFIER_C2, 5)
    return with_rotation(GANYU_KIT, sources=sources)


def _ping():
    # 10 стаков Lead Vocal на весь отряд: 5 Эскоффье + 5 Пине.
    sources = tag_first(PING_COMBO_DICT["eq"].sources,VODYA_LEAD_ELEM, 5)
    return with_rotation(PING_KIT, sources=sources)

def _escoffier():
    combo = ESCOFFIER_COMBO_DICT["e_no_q"]
    return with_rotation(
        combo,
        sources=tag_first(combo.sources, VODYA_LEAD_ELEM, 5),
    )

def make_team(name: str = NAME, escoffier_c: int = 0) -> Team:
    ganyu = Build(
        character=_ganyu(escoffier_c), constellation=1,
        weapon=SONG_OF_STILLNESS.at(5), artifacts=(BLIZZARD,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466 * 3, "dmg_bonus.cryo": 0.466,
            S.CRIT_VALUE: 0.622}), time=GANYU_TIME)
    escoffier = Build(
        character=_escoffier(), constellation=escoffier_c,
        weapon=FAV_LANCE.at(5), artifacts=(GOLDEN_TROUPE,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466, S.CRIT_VALUE: 0.622}),
        time=ESCOFFIER_TIME)
    ping = Build(
        character=_ping(), constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466, S.CRIT_VALUE: 0.622}),
        time=PING_TIME)
    vodya = Build(
        character=VODYA_COMBO_DICT["sc_off_field"], constellation=0,
        weapon=TTDS_CATALYSATOR.at(5), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset({S.HP_PCT: 0.466 * 3},
                                             preset=STANDART_SUBSTAT_FULL_HP_PRESET),
        time=VODYA_TIME)

    phase = Phase(
        "Единая ротация", 1,
        builds={
            GANYU_NAME: lambda b: add_state_tags(b, TTDS),
            ESCOFFIER_NAME: lambda b: b,
            PING_NAME: lambda b: b,
        },
        rotation=ROTATION,
    )
    return Team(
        name=name, builds=[ganyu, escoffier, ping, vodya],
        enemy=Enemy(res={"cryo": 0.1, "hydro": 0.1},
                    def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config(), phases=(phase,))


def all_teams():
    return {NAME: make_team()}
