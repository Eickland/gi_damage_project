"""Гань Юй / Шэнь Хэ / Мадам Пин / Водяница."""

from __future__ import annotations

from dataclasses import replace

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags, with_rotation
from ....core.stats import S
from ....data.artifacts import BLIZZARD, EMPYREAN, MILLELITH, NOBLESSE
from ....data.artifacts_presets import (STANDART_SUBSTAT_FULL_HP_PRESET,
                                       stats_with_preset)
from ....data.characters.ganyu import GANYU_COMBO_DICT, GANYU_KIT, GANYU_NAME
from ....data.characters.ping import PING_COMBO_DICT, PING_KIT, PING_NAME
from ....data.characters.shenhe import (SHENHE_COMBO_DICT, SHENHE_NAME,
                                       SHENHE_TIME)
from ....data.characters.vodyanitsa import VODYA_COMBO_DICT
from ....data.tags import (BANEWARD, CLEANSING, OFF, SHENHE_Q,
                          SHENHE_QUILL, TTDS, VODYA_LEAD_ELEM)
from ....data.weapons import (DEATHMATCH, FAV_LANCE, SONG_OF_STILLNESS,
                             TTDS_CATALYSATOR)
from ..._shared.ganyu_vodya import tag_first

NAME = "C1R0 Гань Юй, C1R0 Шэнь Хэ, C0R0 Мадам Пин, C0R0 Водяница"
ROTATION = "Мадам Пин E Q / Шэнь Хэ hE Q / Водяница E / Гань Юй E (C Q C) 4[C]"

GANYU_TIME = 14.2
PING_TIME = 2.1
VODYA_TIME = 1.5


def _count(sources) -> float:
    return sum(o.count for s in sources for o in s.occurrences)


def _tag_shenhe(sources, constellation: int):
    total = _count(sources)
    if constellation >= 2:
        limit = total
    else:
        limit = total * 2 / 3
    return tag_first(sources, SHENHE_Q, int(limit))


def _tag_charged(sources):
    out = []
    for src in sources:
        if src.kind == "charged":
            out.append(replace(
                src, occurrences=tuple(
                    replace(o, state=frozenset(o.state) | {SHENHE_QUILL})
                    for o in src.occurrences)))
        else:
            out.append(src)
    return tuple(out)


def _ganyu(shenhe_c: int):
    sources = tag_first(GANYU_COMBO_DICT["cryo2_c5"].sources,
                        VODYA_LEAD_ELEM, 25)
    sources = tag_first(sources, CLEANSING, 8, source_tag=True)
    sources = tag_first(sources, BANEWARD, 8)
    if shenhe_c >= 2:
        sources = tag_first(sources, SHENHE_Q, _count(sources))
    else:
        sources = tag_first(sources, SHENHE_Q,
                            int(_count(sources) * 10 / 12))
    if shenhe_c >= 6:
        sources = _tag_charged(sources)
        sources = tag_first(sources, SHENHE_QUILL, 10)
    else:
        charges = 10 if shenhe_c >= 1 else 7
        sources = tag_first(sources, SHENHE_QUILL, charges)
    return with_rotation(GANYU_KIT, sources=sources)


def _ping(shenhe_c: int):
    sources = tag_first(PING_COMBO_DICT["eq_liyue3"].sources,VODYA_LEAD_ELEM, 10)
    if shenhe_c >= 6:
        sources = _tag_charged(sources)
        sources = tag_first(sources, SHENHE_QUILL, 10)
    else:
        charges = 10 if shenhe_c >= 1 else 7
        sources = tag_first(sources, SHENHE_QUILL, charges)
    return with_rotation(PING_KIT, sources=_tag_shenhe(
        sources, shenhe_c))


def make_team(name: str = NAME, shenhe_c: int = 1) -> Team:
    ganyu = Build(
        character=_ganyu(shenhe_c), constellation=1,
        weapon=SONG_OF_STILLNESS.at(5), artifacts=(BLIZZARD,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466 * 3, "dmg_bonus.cryo": 0.466,
            S.CRIT_VALUE: 0.622}), time=GANYU_TIME)
    shenhe = Build(
        character=SHENHE_COMBO_DICT["support"], constellation=shenhe_c,
        weapon=FAV_LANCE.at(5), artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466 * 3}),
        time=SHENHE_TIME)
    ping = Build(
        character=_ping(shenhe_c), constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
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
        builds={
            GANYU_NAME: lambda b: add_state_tags(b, TTDS),
            SHENHE_NAME: lambda b: b,
            PING_NAME: lambda b: b,
        },
        rotation=ROTATION,
    )
    return Team(
        name=name, builds=[ganyu, shenhe, ping, vodya],
        enemy=Enemy(res={"cryo": 0.1, "hydro": 0.1},
                    def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config(), phases=(phase,))


def all_teams():
    return {NAME: make_team()}
