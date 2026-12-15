"""Ху Тао / Сянь Юнь / Е Лань / Мадам Пин — падающие атаки."""

from __future__ import annotations

from dataclasses import replace

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy
from ....core.stats import S
from ....data.artifacts import (EMPYREAN, NOBLESSE, SHIMENAWA, VIRIDESCENT)
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.hutao import (HUTAO_COMBO_DICT, HUTAO_NAME,
                                       HUTAO_TEAM_ROTATIONS, resolve_rotation,
                                       rotation_patch)
from ....data.characters.ping import PING_COMBO_DICT, PING_NAME
from ....data.characters.xianyun import XIANYUN_COMBO_DICT, XIANYUN_NAME
from ....data.characters.yelan import YELAN_COMBO_DICT, YELAN_NAME
from ....data.weapons import (BALLAD_OF_THE_FJORDS, DEATHMATCH, FAV_BOW,
                             OATHSWORN_EYE)

NAME = "C1R0 Ху Тао, C1R0 Сянь Юнь, C0R0 Е Лань, C0R0 Мадам Пин"
TEAM_KEY = "xianyun_yelan_ping"


def make_team(name: str = NAME, rotation: str | None = None) -> Team:
    selected = rotation or HUTAO_TEAM_ROTATIONS[TEAM_KEY]
    profile, times = resolve_rotation(
        selected,
        (HUTAO_NAME, XIANYUN_NAME, YELAN_NAME, PING_NAME),
        phases=1,
    )
    first = times[0]
    hutao = Build(
        character=HUTAO_COMBO_DICT[profile.phases[0].combo],
        constellation=1,
        weapon=BALLAD_OF_THE_FJORDS.at(1), artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset({
            S.BASE_EM: 187, "dmg_bonus.pyro": 0.466,
            S.CRIT_VALUE: 0.311 * 2}),
        time=first[HUTAO_NAME])
    xianyun = Build(
        character=XIANYUN_COMBO_DICT["support"], constellation=1,
        weapon=OATHSWORN_EYE.at(5), artifacts=(VIRIDESCENT,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466 * 3}),
        time=first[XIANYUN_NAME])
    yelan = Build(
        character=YELAN_COMBO_DICT["xianyun"], constellation=0,
        weapon=FAV_BOW.at(5), artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset({
            S.HP_PCT: 0.466, "dmg_bonus.hydro": 0.466,
            S.CRIT_VALUE: 0.622}),
        time=first[YELAN_NAME])
    ping = Build(
        character=PING_COMBO_DICT["eq_liyue2"], constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466,
                                       "dmg_bonus.hydro": 0.466,
                                       S.CRIT_VALUE: 0.622}),
        time=first[PING_NAME])

    phases = tuple(
        Phase(
            phase.name, 1,
            builds={
                HUTAO_NAME: rotation_patch(phase, phase_times[HUTAO_NAME]),
                XIANYUN_NAME: lambda b, t=phase_times[XIANYUN_NAME]: replace(
                    b, character=XIANYUN_COMBO_DICT["support"], time=t),
                YELAN_NAME: lambda b, t=phase_times[YELAN_NAME]: replace(
                    b, character=YELAN_COMBO_DICT["xianyun"], time=t),
                PING_NAME: lambda b, t=phase_times[PING_NAME]: replace(
                    b, character=PING_COMBO_DICT["eq_liyue2"], time=t),
            },
            rotation=phase.rotation,
        )
        for phase, phase_times in zip(profile.phases, times)
    )
    return Team(
        name=name, builds=[hutao, xianyun, yelan, ping],
        enemy=Enemy(res={"pyro": 0.1, "hydro": 0.1, "anemo": 0.1},
                    def_mult=0.4875, elevation=0.0),
        rotation=profile.phases[0].rotation, config=Config(), phases=phases)


def all_teams(rotation: str | None = None):
    return {NAME: make_team(rotation=rotation)}
