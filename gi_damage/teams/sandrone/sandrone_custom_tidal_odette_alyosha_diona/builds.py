"""Кастомный отряд Сандроне:

    C0 Сандроне — Тень волны R5 / Разочарование
    C2R1 Одетта — Морозное перо белого озера R1 / Разочарование
    C6 Алеша — Копьё фавония / Сердце горна
    C6 Диона — Напевы ветра R3 / Знать
"""

from __future__ import annotations

from dataclasses import replace

from ....data import artifacts as A
from ....data import weapons as W
from ..._factories.sandrone_dd_sc import make_module

SUPPORTS = ("Одетта", "Алеша", "Диона")

_m = make_module(SUPPORTS)
_base = next(iter(_m["all_teams"]().values()))

TEAM = replace(
    _base,
    builds=(
        _m["sandrone_build"](0, W.TIDAL_SHADOW.at(5), (A.DISENCHANTMENT,)),
        _m["odette_build"](2, W.FROSTFEATHER.at(1), (A.DISENCHANTMENT,)),
        _m["alyosha_build"](6, W.FAV_LANCE, (A.HEART_OF_FORGE,)),
        _m["diona_build"](6, W.BREEZEBORNE_BOW.at(3), (A.NOBLESSE,)),
    ),
    name="C0 Сандроне (Тень волны), C2R1 Одетта, C6 Алеша, C6 Диона",
)

TIMES = _m["TIMES"]
ROTATION = TEAM.rotation
TEAM_BUFFS = TEAM.buffs
BASE_NAME = TEAM.name
VARIANTS = ({},)

#: Build-функции нужны стандартным ростерам.
sandrone_build = _m["sandrone_build"]
odette_build = _m["odette_build"]
alyosha_build = _m["alyosha_build"]
diona_build = _m["diona_build"]


def enemy():
    return TEAM.enemy


def make_team(name: str = "") -> object:
    return replace(TEAM, name=name or TEAM.name)


def all_teams():
    return {TEAM.name: TEAM}
