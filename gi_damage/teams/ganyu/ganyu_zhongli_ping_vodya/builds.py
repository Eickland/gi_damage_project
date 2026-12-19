"""Гань Юй / Чжунли / Мадам Пин / Водяница."""

from __future__ import annotations

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags, with_rotation
from ....core.stats import S
from ....data.artifacts import BLIZZARD, EMPYREAN, MILLELITH, NOBLESSE
from ....data.artifacts_presets import (STANDART_SUBSTAT_FULL_HP_PRESET,
                                       stats_with_preset)
from ....data.characters.ganyu import GANYU_COMBO_DICT, GANYU_KIT, GANYU_NAME
from ....data.characters.ping import PING_COMBO_DICT, PING_KIT, PING_NAME
from ....data.characters.vodyanitsa import VODYA_COMBO_DICT
from ....data.characters.zhongli import (ZHONGLI_COMBO_DICT, ZHONGLI_KIT,
                                        ZHONGLI_NAME)
from ....data.tags import (BANEWARD, CLEANSING, OFF, TTDS,
                          VODYA_LEAD_ELEM)
from ....data.weapons import (DEATHMATCH, FAV_LANCE, SONG_OF_STILLNESS,
                             TTDS_CATALYSATOR)
from ..._shared.ganyu_vodya import tag_first

NAME = "C1R0 Гань Юй, C0R0 Чжунли, C0R0 Мадам Пин, C0R0 Водяница"
ROTATION = "Чжунли hE / Мадам Пин E Q / Водяница E / Гань Юй E (C Q C) 4[C]"

GANYU_TIME = 14.2
ZHONGLI_TIME = 1.6
PING_TIME = 2.1
VODYA_TIME = 1.5


def _ganyu():
    sources = tag_first(GANYU_COMBO_DICT["cryo2_c5"].sources,
                        VODYA_LEAD_ELEM, 25)
    sources = tag_first(sources, CLEANSING, 8, source_tag=True)
    sources = tag_first(sources, BANEWARD, 8)
    return with_rotation(GANYU_KIT, sources=sources)

def _ping():
    sources = tag_first(PING_COMBO_DICT["eq_liyue3"].sources,VODYA_LEAD_ELEM, 10)
    return with_rotation(PING_KIT, sources=sources)

def make_team(name: str = NAME) -> Team:
    ganyu = Build(
        character=_ganyu(), constellation=1,
        weapon=SONG_OF_STILLNESS.at(5), artifacts=(BLIZZARD,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466 * 3, "dmg_bonus.cryo": 0.466,
            S.CRIT_VALUE: 0.622}), time=GANYU_TIME)
    zhongli = Build(
        character=ZHONGLI_COMBO_DICT["hold_e"], constellation=0,
        weapon=FAV_LANCE.at(5), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({S.HP_PCT: 0.466 * 3}),
        time=ZHONGLI_TIME)
    ping = Build(
        character=_ping(), constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466, S.CRIT_VALUE: 0.622}),
        time=PING_TIME)
    vodya = Build(
        character=VODYA_COMBO_DICT["sc_off_field"], constellation=0,
        weapon=TTDS_CATALYSATOR.at(5), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset(
            {S.HP_PCT: 0.466 * 3},
            preset=STANDART_SUBSTAT_FULL_HP_PRESET),
        time=VODYA_TIME)

    phase = Phase(
        "Единая ротация", 1,
        builds={GANYU_NAME: lambda b: add_state_tags(b, TTDS),
                ZHONGLI_NAME: lambda b: b,
                PING_NAME: lambda b: b},
        rotation=ROTATION,
    )
    return Team(
        name=name, builds=[ganyu, zhongli, ping, vodya],
        enemy=Enemy(res={"cryo": 0.1, "hydro": 0.1, "geo": 0.1},
                    def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config(), phases=(phase,))


def all_teams():
    return {NAME: make_team()}
