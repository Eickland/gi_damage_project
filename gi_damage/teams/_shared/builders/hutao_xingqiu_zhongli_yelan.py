"""Отряд Ху Тао / Син Цю / Чжунли / Е Лань.

Две ротации:
    1) с Q Ху Тао;
    2) без Q Ху Тао.

Сетап:
    Ху Тао  — C1, Баллада фьордов R1, Симэнава 4ч;
    Син Цю  — C6, Меч фавония R5, Милеллит 4ч;
    Чжунли  — C0, Копьё фавония R5, Миллелит 4ч;
    Е Лань  — C0, Лук фавония R3, Знать 4ч.

У Ху Тао, Син Цю, Чжунли и Е Лань — старые комбо из их файлов.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Dict

from ....core.buffs import TEAM, Buff
from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy
from ....core.stats import S
from ....data.artifacts import EMPYREAN, MILLELITH, NOBLESSE, SHIMENAWA
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.hutao import (HUTAO_COMBO_DICT, HUTAO_NAME,
                                       HUTAO_TEAM_ROTATIONS, resolve_rotation,
                                       rotation_patch)
from ....data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ....data.characters.yelan import YELAN_COMBO_DICT, YELAN_NAME
from ....data.characters.zhongli import ZHONGLI_COMBO_DICT, ZHONGLI_NAME
from ....data.weapons import (BALLAD_OF_THE_FJORDS, FAV_BOW, FAV_LANCE,DEATHMATCH,
                             FAV_SWORD)

HUTAO_MAIN_STATS = {
    S.BASE_EM: 187,
    "dmg_bonus.pyro": 0.466,
    S.CRIT_VALUE: 0.311 * 2,
}
XINGQIU_MAIN_STATS = {
    S.ATK_PCT: 0.466,
    "dmg_bonus.hydro": 0.466,
    S.CRIT_VALUE: 0.622,
}
YELAN_MAIN_STATS = {
    S.HP_PCT: 0.466,
    "dmg_bonus.hydro": 0.466,
    S.CRIT_VALUE: 0.622,
}
ZHONGLI_MAIN_STATS = {
    S.HP_PCT: 0.466 * 3,
}

TEAM_KEY = "xingqiu_zhongli_yelan"

TEAM_BUFFS = (
    Buff(S.HP_PCT, 0.25, target=TEAM,
         source="Гидро резонанс: +25% макс. HP"),
)

def enemy() -> Enemy:
    return Enemy(res={"pyro": 0.10, "hydro": 0.10, "geo": 0.10},
                 def_mult=0.4875, elevation=0.0)


def hutao_build(phase, time_value: float) -> Build:
    return Build(character=HUTAO_COMBO_DICT[phase.combo], constellation=1,
                 weapon=BALLAD_OF_THE_FJORDS.at(1),
                 artifacts=(SHIMENAWA,),
                 extra_stats=stats_with_preset(HUTAO_MAIN_STATS),
                 time=time_value)


def xingqiu_build(time_value: float, artifacts=(NOBLESSE,)) -> Build:
    return Build(character=XINGQIU_COMBO_DICT["burst_combo"], constellation=6,
                 weapon=FAV_SWORD.at(5),
                 artifacts=artifacts,
                 extra_stats=stats_with_preset(XINGQIU_MAIN_STATS),
                 time=time_value)


def zhongli_build(time_value: float) -> Build:
    return Build(character=ZHONGLI_COMBO_DICT["hold_e"], constellation=0,
                 weapon=DEATHMATCH.at(1), artifacts=(MILLELITH,),
                 extra_stats=stats_with_preset(ZHONGLI_MAIN_STATS),
                 time=time_value)


def yelan_build(time_value: float, artifacts=(EMPYREAN,)) -> Build:
    return Build(character=YELAN_COMBO_DICT["noble_burst"], constellation=0,
                 weapon=FAV_BOW.at(5), artifacts=artifacts,
                 extra_stats=stats_with_preset(YELAN_MAIN_STATS),
                 time=time_value)


def xingqiu_phase(time_value: float):
    def patch(b: Build) -> Build:
        return replace(b, character=XINGQIU_COMBO_DICT["burst_combo"],
                       time=time_value)
    return patch


def zhongli_phase(time_value: float):
    def patch(b: Build) -> Build:
        return replace(b, character=ZHONGLI_COMBO_DICT["hold_e"],
                       time=time_value)
    return patch


def yelan_phase(time_value: float):
    def patch(b: Build) -> Build:
        return replace(b, character=YELAN_COMBO_DICT["noble_burst"],
                       time=time_value)
    return patch


def make_team(name: str, rotation: str | None = None,
              xingqiu_artifacts=(NOBLESSE,),
              yelan_artifacts=(EMPYREAN,)) -> Team:
    selected = rotation or HUTAO_TEAM_ROTATIONS[TEAM_KEY]
    profile, times = resolve_rotation(
        selected,
        (HUTAO_NAME, XINGQIU_NAME, ZHONGLI_NAME, YELAN_NAME),
    )
    first = times[0]
    base = Team(
        name=name,
        builds=[
            hutao_build(profile.phases[0], first[HUTAO_NAME]),
            xingqiu_build(first[XINGQIU_NAME], xingqiu_artifacts),
            zhongli_build(first[ZHONGLI_NAME]),
            yelan_build(first[YELAN_NAME], yelan_artifacts),
        ],
        enemy=enemy(),
        buffs=TEAM_BUFFS,
        rotation=profile.phases[0].rotation,
        config=Config(),
    )
    phases = tuple(
        Phase(
            phase.name, 1,
            builds={
                HUTAO_NAME: rotation_patch(phase, phase_times[HUTAO_NAME]),
                XINGQIU_NAME: xingqiu_phase(phase_times[XINGQIU_NAME]),
                ZHONGLI_NAME: zhongli_phase(phase_times[ZHONGLI_NAME]),
                YELAN_NAME: yelan_phase(phase_times[YELAN_NAME]),
            },
            rotation=phase.rotation,
        )
        for phase, phase_times in zip(profile.phases, times)
    )
    return replace(base, phases=phases)


def team_name() -> str:
    return "C1R0 Ху Тао, C6R0 Син Цю, C0R0 Чжунли, C0R0 Е Лань"


BASE_NAME = team_name()


def all_teams(rotation: str | None = None) -> Dict[str, Team]:
    return {BASE_NAME: make_team(BASE_NAME, rotation=rotation)}
