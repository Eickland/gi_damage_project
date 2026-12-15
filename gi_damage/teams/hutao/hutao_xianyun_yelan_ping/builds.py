"""Ху Тао / Сянь Юнь / Е Лань / Мадам Пин — падающие атаки."""

from __future__ import annotations

from dataclasses import replace

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags
from ....core.stats import S
from ....data.artifacts import (EMPYREAN, NOBLESSE, SHIMENAWA, VIRIDESCENT)
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.hutao import HUTAO_COMBO_DICT, HUTAO_NAME
from ....data.characters.ping import PING_COMBO_DICT, PING_NAME
from ....data.characters.xianyun import (XIANYUN_COMBO_DICT, XIANYUN_NAME,
                                        XIANYUN_TIME)
from ....data.characters.yelan import YELAN_COMBO_DICT, YELAN_NAME
from ....data.tags import NOBLE, ON, PARAMITA
from ....data.weapons import (BALLAD_OF_THE_FJORDS, DEATHMATCH, FAV_BOW,
                             OATHSWORN_EYE)

NAME = "C1R0 Ху Тао, C1R0 Сянь Юнь, C0R0 Е Лань, C0R0 Мадам Пин"
ROTATION = ("Мадам Пин E Q / Сянь Юнь E Q / Е Лань E Q / "
            "Ху Тао E: 3×(N1N2 + P + N1 + CA + P)")

HUTAO_TIME = 10.6
YELAN_TIME = 2.9
PING_TIME = 2.5
HUTAO_TAGS = (ON, PARAMITA, NOBLE)


def make_team(name: str = NAME) -> Team:
    hutao = Build(
        character=HUTAO_COMBO_DICT["xianyun_plunge"], constellation=1,
        weapon=BALLAD_OF_THE_FJORDS.at(1), artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset({
            S.BASE_EM: 187, "dmg_bonus.pyro": 0.466,
            S.CRIT_VALUE: 0.311 * 2}),
        time=HUTAO_TIME)
    xianyun = Build(
        character=XIANYUN_COMBO_DICT["support"], constellation=1,
        weapon=OATHSWORN_EYE.at(5), artifacts=(VIRIDESCENT,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466 * 3}),
        time=XIANYUN_TIME)
    yelan = Build(
        character=YELAN_COMBO_DICT["xianyun"], constellation=0,
        weapon=FAV_BOW.at(5), artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset({
            S.HP_PCT: 0.466, "dmg_bonus.hydro": 0.466,
            S.CRIT_VALUE: 0.622}),
        time=YELAN_TIME)
    ping = Build(
        character=PING_COMBO_DICT["eq_liyue2"], constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466,
                                       "dmg_bonus.hydro": 0.466,
                                       S.CRIT_VALUE: 0.622}),
        time=PING_TIME)

    phase = Phase(
        "Единая ротация", 1,
        builds={
            HUTAO_NAME: lambda b: add_state_tags(
                replace(b, character=HUTAO_COMBO_DICT["xianyun_plunge"]),
                *HUTAO_TAGS),
            XIANYUN_NAME: lambda b: replace(
                b, character=XIANYUN_COMBO_DICT["support"]),
            YELAN_NAME: lambda b: replace(
                b, character=YELAN_COMBO_DICT["xianyun"]),
            PING_NAME: lambda b: replace(
                b, character=PING_COMBO_DICT["eq_liyue2"]),
        },
        rotation=ROTATION,
    )
    return Team(
        name=name, builds=[hutao, xianyun, yelan, ping],
        enemy=Enemy(res={"pyro": 0.1, "hydro": 0.1, "anemo": 0.1},
                    def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config(), phases=(phase,))


def all_teams():
    return {NAME: make_team()}
