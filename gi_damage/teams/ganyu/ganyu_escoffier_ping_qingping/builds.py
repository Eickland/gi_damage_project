"""Гань Юй / Эскоффье / Мадам Пин / Цин Пин."""

from __future__ import annotations

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags, with_rotation
from ....core.stats import S
from ....data.artifacts import BLIZZARD, EMPYREAN, MILLELITH, NOBLESSE
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.escoffier import (ESCOFFIER_COMBO_DICT,
                                          ESCOFFIER_KIT, ESCOFFIER_NAME)
from ....data.characters.ganyu import GANYU_COMBO_DICT, GANYU_KIT, GANYU_NAME
from ....data.characters.ping import PING_COMBO_DICT, PING_KIT, PING_NAME
from ....data.characters.qingping import (QING_COMBO_DICT, QING_KIT,
                                          QING_NAME)
from ....data.tags import BANEWARD, CLEANSING, ESCOFFIER_C2, TTDS
from ....data.weapons import (FAV_LANCE, SONG_OF_STILLNESS,
                             TTDS_CATALYSATOR)
from ..._shared.ganyu_vodya import tag_first

NAME = "C1R0 Гань Юй, C0R0 Эскоффье, C0R0 Мадам Пин, C6R0 Цин Пин"
ROTATION = "Эскоффье E / Мадам Пин E Q / Цин Пин E Q / Гань Юй E (C Q C) 4[C]"

GANYU_TIME = 14.2
ESCOFFIER_TIME = 1.2
PING_TIME = 2.1
QING_TIME = 1.6


def _ganyu(escoffier_c: int = 0):
    sources = tag_first(GANYU_COMBO_DICT["cryo2_c5"].sources,
                        CLEANSING, 8, source_tag=True)
    sources = tag_first(sources, BANEWARD, 8)
    if escoffier_c >= 2:
        sources = tag_first(sources, ESCOFFIER_C2, 5)
    return with_rotation(GANYU_KIT, sources=sources)


def make_team(name: str = NAME, escoffier_c: int = 0) -> Team:
    ganyu = Build(
        character=_ganyu(escoffier_c), constellation=1,
        weapon=SONG_OF_STILLNESS.at(5), artifacts=(BLIZZARD,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466 * 3, "dmg_bonus.cryo": 0.466,
            S.CRIT_VALUE: 0.622}), time=GANYU_TIME)
    escoffier = Build(
        character=ESCOFFIER_COMBO_DICT["e_no_q"], constellation=escoffier_c,
        weapon=FAV_LANCE.at(5), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466, S.CRIT_VALUE: 0.622}),
        time=ESCOFFIER_TIME)
    ping = Build(
        character=PING_COMBO_DICT["eq_liyue2"], constellation=0,
        weapon=FAV_LANCE.at(5), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466, S.CRIT_VALUE: 0.622}),
        time=PING_TIME)
    qing = Build(
        character=QING_COMBO_DICT["eq"], constellation=6,
        weapon=TTDS_CATALYSATOR.at(5), artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466, S.CRIT_VALUE: 0.622}),
        time=QING_TIME)

    phase = Phase(
        "Единая ротация", 1,
        builds={GANYU_NAME: lambda b: add_state_tags(b, TTDS),
                ESCOFFIER_NAME: lambda b: b, PING_NAME: lambda b: b},
        rotation=ROTATION,
    )
    return Team(
        name=name, builds=[ganyu, escoffier, ping, qing],
        enemy=Enemy(res={"cryo": 0.1, "hydro": 0.1},
                    def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config(), phases=(phase,))


def all_teams():
    return {NAME: make_team()}
