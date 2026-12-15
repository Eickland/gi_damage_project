"""Общая сборка отрядов Ху Тао / Мадам Пин / Цин Пин / <четвёртый>."""

from __future__ import annotations

from dataclasses import replace

from ...core.buffs import TEAM, Buff
from ...core.cycle import Phase
from ...core.engine import Config, Team
from ...core.entities import Build, Enemy
from ...core.stats import S
from ...data.artifacts import (EMPYREAN, GLADIATOR, MILLELITH, NOBLESSE,
                              SHIMENAWA, CELESTIAL_GIFT)
from ...data.artifacts_presets import stats_with_preset
from ...data.characters.hutao import (HUTAO_COMBO_DICT, HUTAO_NAME,
                                      resolve_rotation, rotation_patch)
from ...data.characters.nicole import NICOLE_COMBO_DICT, NICOLE_NAME
from ...data.characters.ping import PING_COMBO_DICT, PING_NAME
from ...data.characters.qingping import QING_COMBO_DICT, QING_NAME
from ...data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ...data.characters.yelan import YELAN_COMBO_DICT, YELAN_NAME
from ...data.characters.zhongli import (ZHONGLI_COMBO_DICT, ZHONGLI_NAME,
                                        ZHONGLI_TIME)
from ...data.weapons import (BALLAD_OF_THE_FJORDS, DEATHMATCH, FAV_BOW,
                            FAV_LANCE, FAV_SWORD, OATHSWORN_EYE,
                            TTDS_CATALYSATOR)

HUTAO_MAIN_STATS = {
    S.BASE_EM: 187,
    "dmg_bonus.pyro": 0.466,
    S.CRIT_VALUE: 0.311 * 2,
}
PING_MAIN_STATS = {S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466,
                   S.CRIT_VALUE: 0.622}
QING_MAIN_STATS = {S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466,
                   S.CRIT_VALUE: 0.622}
YELAN_MAIN_STATS = {
    S.HP_PCT: 0.466,
    "dmg_bonus.hydro": 0.466,
    S.CRIT_VALUE: 0.622,
}
XINGQIU_MAIN_STATS = {
    S.ATK_PCT: 0.466,
    "dmg_bonus.hydro": 0.466,
    S.CRIT_VALUE: 0.622,
}
NICOLE_MAIN_STATS = {S.ATK_PCT: 0.466 * 3}
ZHONGLI_MAIN_STATS = {S.HP_PCT: 0.466 * 3}


def ping(time_value: float) -> Build:
    return Build(character=PING_COMBO_DICT["eq_liyue2"], constellation=0,
                 weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
                 extra_stats=stats_with_preset(PING_MAIN_STATS),
                 time=time_value)


def qing(millelith: bool, time_value: float) -> Build:
    weapon = TTDS_CATALYSATOR.at(5)
    artifacts = (MILLELITH,) if millelith else (NOBLESSE,)
    return Build(character=QING_COMBO_DICT["eq"], constellation=6,
                 weapon=weapon, artifacts=artifacts,
                 extra_stats=stats_with_preset(QING_MAIN_STATS),
                 time=time_value)


def yelan() -> Build:
    return Build(character=YELAN_COMBO_DICT["noble_burst"], constellation=0,
                 weapon=FAV_BOW.at(5), artifacts=(NOBLESSE,),
                 extra_stats=stats_with_preset(YELAN_MAIN_STATS))


def zhongli() -> Build:
    return Build(character=ZHONGLI_COMBO_DICT["hold_e"], constellation=0,
                 weapon=FAV_LANCE.at(5),
                 artifacts=(MILLELITH,),
                 extra_stats=stats_with_preset(ZHONGLI_MAIN_STATS),
                 time=ZHONGLI_TIME)


def nicole() -> Build:
    return Build(character=NICOLE_COMBO_DICT["burst_support"], constellation=0,
                 weapon=OATHSWORN_EYE.at(5),
                 artifacts=(CELESTIAL_GIFT,),
                 extra_stats=stats_with_preset(NICOLE_MAIN_STATS))


def xingqiu() -> Build:
    return Build(character=XINGQIU_COMBO_DICT["burst_combo"], constellation=6,
                 weapon=FAV_SWORD.at(1),
                 artifacts=(GLADIATOR, NOBLESSE.at(2)),
                 extra_stats=stats_with_preset(XINGQIU_MAIN_STATS))


def _patch(combo, time_value: float):
    def apply(b: Build) -> Build:
        return replace(b, character=combo, time=time_value)
    return apply


def make_qingping_team(name: str, fourth: Build,
                       fourth_combo_a, fourth_combo_b,
                       rotation: str,
                       hydro_resonance: bool = False,
                       qing_millelith: bool = False) -> Team:
    profile, times = resolve_rotation(
        rotation,
        (HUTAO_NAME, PING_NAME, QING_NAME, fourth.name),
        phases=2,
    )
    first = times[0]
    hu_a = Build(
        character=HUTAO_COMBO_DICT[profile.phases[0].combo], constellation=1,
        weapon=BALLAD_OF_THE_FJORDS.at(1), artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset(HUTAO_MAIN_STATS), time=first[HUTAO_NAME])
    p = ping(first[PING_NAME])
    q = qing(qing_millelith, first[QING_NAME])
    f_a = replace(fourth, character=fourth_combo_a,
                  time=first[fourth.name])
    builds = [hu_a, p, q, f_a]

    buffs = ()
    if hydro_resonance:
        buffs = (Buff(S.HP_PCT, 0.25, target=TEAM,
                      source="Гидро резонанс: +25% макс. HP"),)

    phases = tuple(
        Phase(
            phase.name, 1,
            builds={
                HUTAO_NAME: rotation_patch(phase, phase_times[HUTAO_NAME]),
                PING_NAME: _patch(PING_COMBO_DICT["eq_liyue2"],
                                  phase_times[PING_NAME]),
                QING_NAME: _patch(QING_COMBO_DICT["eq"],
                                  phase_times[QING_NAME]),
                fourth.name: _patch(
                    fourth_combo_a if index == 0 else fourth_combo_b,
                    phase_times[fourth.name],
                ),
            },
            rotation=phase.rotation,
        )
        for index, (phase, phase_times) in enumerate(zip(profile.phases, times))
    )
    return Team(name=name, builds=builds,
                enemy=Enemy(res={"pyro": 0.1, "hydro": 0.1, "cryo": 0.1,
                                  "geo": 0.1},
                            def_mult=0.4875, elevation=0.0),
                buffs=buffs, rotation=profile.phases[0].rotation,
                config=Config(), phases=phases)
