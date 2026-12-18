"""Сяо / Мадам Пин / Фарузан / Сянь Юнь — падающие атаки."""

from __future__ import annotations

from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags
from ....core.stats import S
from ....data.artifacts import EMPYREAN, LONG_NIGHT_OATH, MILLELITH, NOBLESSE
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.faruzan import FARUZAN_COMBO_DICT
from ....data.characters.ping import PING_COMBO_DICT, PING_NAME
from ....data.characters.xianyun import XIANYUN_COMBO_DICT, XIANYUN_NAME
from ....data.characters.xiao import (XIAO_COMBO_DICT, XIAO_NAME,
                                      XIAO_ROTATION_TIMES)
from ....data.tags import NOBLE
from ....data.weapons import (DEATHMATCH, FAV_BOW, FAV_LANCE,
                              TTDS_CATALYSATOR)

FARUZAN_NAME = "Фарузан"
NAME = "C1R0 Сяо, C0R0 Мадам Пин, C6R0 Фарузан, C1R0 Сянь Юнь"
ROTATION = ("Мадам Пин E Q / Фарузан E Q / Сянь Юнь E Q / "
            "Сяо E Q E 10P")

PING_TIME = 2.1
FARUZAN_TIME = 2.7
XIANYUN_TIME = 3.0
XIAO_TIME = XIAO_ROTATION_TIMES["2e_10p_accord"]


def make_team(name: str = NAME) -> Team:
    ping = Build(
        character=PING_COMBO_DICT["eq_liyue3"], constellation=0,
        weapon=FAV_LANCE.at(5), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466,
            S.CRIT_VALUE: 0.622}),
        time=PING_TIME)
    faruzan = Build(
        character=FARUZAN_COMBO_DICT["ssw_combo"], constellation=6,
        weapon=FAV_BOW.at(5), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.446, S.CRIT_VALUE: 0.311,
            "dmg_bonus.anemo": 0.466}),
        time=FARUZAN_TIME)
    xianyun = Build(
        character=XIANYUN_COMBO_DICT["support"], constellation=1,
        weapon=TTDS_CATALYSATOR.at(5), artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466 * 3}),
        time=XIANYUN_TIME)
    xiao = add_state_tags(Build(
        character=XIAO_COMBO_DICT["2e_10p_accord"], constellation=1,
        weapon=DEATHMATCH.at(1), artifacts=(LONG_NIGHT_OATH,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466, "dmg_bonus.anemo": 0.466,
            S.CRIT_VALUE: 0.622}),
        time=XIAO_TIME), NOBLE)

    return Team(
        name=name, builds=[ping, faruzan, xianyun, xiao],
        enemy=Enemy(res={"anemo": 0.1}, def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config())


def all_teams():
    return {NAME: make_team()}
