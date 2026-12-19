"""Ху Тао / Е Лань / Мона / Фишль."""

from __future__ import annotations

from dataclasses import replace

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy
from ....core.stats import S
from ....data.artifacts import (CELESTIAL_GIFT, DISENCHANTMENT, HEART_OF_FORGE,
                               SHIMENAWA, MILLELITH, EMPYREAN)
from ....data.artifacts_presets import stats_with_preset, STANDART_SUBSTAT_FULL_ATK_PRESET
from ....data.characters.fischl import (FISCHL_COMBO_DICT, FISCHL_KIT,
                                       FISCHL_NAME)
from ....data.characters.yanfei import (YANFEI_COMBO_DICT, YANFEI_NAME,
                                       YANFEI_ROTATION_TIMES,)
from ....data.characters.mona import (MONA_COMBO_DICT, MONA_KIT, MONA_NAME)
from ....data.characters.ping import (PING_COMBO_DICT, PING_KIT, PING_NAME)
from ....data.tags import TTDS
from ....data.weapons import (DEATHMATCH, WANDERER_SONG, CODEX_FAVONIUS, FAV_BOW,
                             ARTEMISIA, TTDS_CATALYSATOR)

NAME = "C6R0 Янь Фэй, C0R0 Мадам Пин, C4R0 Мона, C6R0 Фишль"
ROTATION = ("Мадам Пин EQ /Фишль E(Q) /Мона EQN1 /Янь Фэй E N1C (N2C)6")
TEAM_KEY = "ping_mona_fischl"

MONA_TIME = 2.87
PING_TIME = 2.1
FISCHL_TIME = 1.2


def make_team(name: str = NAME) -> Team:
    ping = Build(
        character=PING_COMBO_DICT["eq"], constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466,
            S.CRIT_VALUE: 0.622}), time=PING_TIME)
    mona = Build(
        character=MONA_COMBO_DICT["mona_support"], constellation=4,
        weapon=TTDS_CATALYSATOR.at(5), artifacts=(CELESTIAL_GIFT,),
        extra_stats=stats_with_preset({
            S.CRIT_VALUE: 0.1,},
            preset=STANDART_SUBSTAT_FULL_ATK_PRESET),
        time=MONA_TIME)
    fischl = Build(
        character=FISCHL_COMBO_DICT["support"], constellation=6,
        weapon=FAV_BOW.at(5), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466 , "dmg_bonus.electro": 0.466,
            S.CRIT_VALUE: 0.622}), time=FISCHL_TIME)
    yanfei = Build(
        character=YANFEI_COMBO_DICT["n2_ca_7"], constellation=6,
        weapon=WANDERER_SONG.at(5), artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466, "dmg_bonus.pyro": 0.466,
            S.CRIT_VALUE: 0.622}),
        time=YANFEI_ROTATION_TIMES["n2_ca_7"])

    return Team(
        name=name, builds=[ping, fischl, mona, yanfei],
        enemy=Enemy(res={"pyro": 0.1}, def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config())


def all_teams():
    return {NAME: make_team()}
