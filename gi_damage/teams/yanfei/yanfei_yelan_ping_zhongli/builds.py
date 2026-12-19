"""Ху Тао / Е Лань / Мона / Фишль."""

from __future__ import annotations

from dataclasses import replace

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy
from ....core.stats import S
from ....data.artifacts import (NOBLESSE, DISENCHANTMENT, HEART_OF_FORGE,
                               SHIMENAWA, MILLELITH, EMPYREAN)
from ....data.artifacts_presets import STANDART_SUBSTAT_PRESET, stats_with_preset, STANDART_SUBSTAT_FULL_ATK_PRESET
from ....data.characters.zhongli import (ZHONGLI_COMBO_DICT, ZHONGLI_KIT,
                                       ZHONGLI_NAME)
from ....data.characters.yanfei import (YANFEI_COMBO_DICT, YANFEI_NAME,
                                       YANFEI_ROTATION_TIMES,)
from ....data.characters.ping import (PING_COMBO_DICT, PING_KIT, PING_NAME)
from ....data.characters.yelan import (YELAN_COMBO_DICT, YELAN_KIT,
                                      YELAN_NAME)
from ....data.tags import TTDS
from ....data.weapons import (WANDERER_SONG, DEATHMATCH, FAV_BOW,
                             ARTEMISIA, TTDS_CATALYSATOR)

NAME = "C6R0 Янь Фэй, C0R0 Е Лань, C0R0 мадам Пин, C0R0 Чжун Ли"
ROTATION = ("Чжун Ли hE /мадам Пин EQ /Е Лань EQ /Янь Фэй E N1C (N2C)6")

PING_TIME = 2.1
YELAN_TIME = 2.9
ZHONGLI_TIME = 1.6


def make_team(name: str = NAME) -> Team:
    yelan = Build(
        character=YELAN_COMBO_DICT["noble_burst"], constellation=0,
        weapon=FAV_BOW.at(5), artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset({
            S.HP_PCT: 0.466, "dmg_bonus.hydro": 0.466,
            S.CRIT_VALUE: 0.622}), time=YELAN_TIME)
    ping = Build(
        character=PING_COMBO_DICT["eq_liyue3"], constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466,
            S.CRIT_VALUE:  0.622,},
            preset=STANDART_SUBSTAT_PRESET),
        time=PING_TIME)
    zhongli = Build(
        character=ZHONGLI_COMBO_DICT["hold_e"], constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset({
            S.HP_PCT: 0.466 , "dmg_bonus.geo": 0.466,
            S.CRIT_VALUE: 0.622}), time=ZHONGLI_TIME)
    yanfei = Build(
        character=YANFEI_COMBO_DICT["n2_ca_7"], constellation=6,
        weapon=WANDERER_SONG.at(5), artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset({
            S.BASE_EM: 187, "dmg_bonus.pyro": 0.466,
            S.CRIT_VALUE: 0.622}),
        time=YANFEI_ROTATION_TIMES["n2_ca_7"])

    return Team(
        name=name, builds=[yelan, zhongli, ping, yanfei],
        enemy=Enemy(res={"pyro": 0.1}, def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config())


def all_teams():
    return {NAME: make_team()}
