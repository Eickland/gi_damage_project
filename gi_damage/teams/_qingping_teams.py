"""Общая сборка отрядов Ху Тао / Мадам Пин / Цин Пин / <четвёртый>."""

from __future__ import annotations

from dataclasses import replace
from typing import Callable, Mapping, Sequence

from ..core.buffs import TEAM, Buff
from ..core.cycle import Phase
from ..core.engine import Config, Team
from ..core.entities import Build, Enemy, add_state_tags
from ..core.stats import S
from ..data.artifacts import (EMPYREAN, GLADIATOR, MILLELITH, NOBLESSE,
                              SHIMENAWA, CELESTIAL_GIFT)
from ..data.artifacts_presets import stats_with_preset
from ..data.characters.hutao import HUTAO_COMBO_DICT, HUTAO_NAME
from ..data.characters.nicole import NICOLE_COMBO_DICT, NICOLE_NAME
from ..data.characters.ping import PING_COMBO_DICT, PING_NAME
from ..data.characters.qingping import QING_COMBO_DICT, QING_NAME
from ..data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ..data.characters.yelan import YELAN_COMBO_DICT, YELAN_NAME
from ..data.characters.zhongli import (ZHONGLI_COMBO_DICT, ZHONGLI_NAME,
                                        ZHONGLI_TIME)
from ..data.tags import NOBLE, ON, PARAMITA, TTDS_FULL, TTDS_HALF
from ..data.weapons import (BALLAD_OF_THE_FJORDS, DEATHMATCH, FAV_BOW,
                            FAV_LANCE, FAV_SWORD, OATHSWORN_EYE,
                            TTDS_FULL_CATALYSATOR,
                            TTDS_HALF_CATALYSATOR)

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

PING_TIME = 2.5
QING_TIME = 1.6

HUTAO_TAGS = (ON, PARAMITA, NOBLE, TTDS_FULL)
HUTAO_TAGS_HALF = (ON, PARAMITA, NOBLE, TTDS_HALF)


def hutao(time_a: float, time_b: float) -> tuple[Build, Build]:
    base = Build(
        character=HUTAO_COMBO_DICT["c1_q"], constellation=1,
        weapon=BALLAD_OF_THE_FJORDS.at(1), artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset(HUTAO_MAIN_STATS), time=time_a)
    second = replace(base, character=HUTAO_COMBO_DICT["c1_no_q"],
                     time=time_b)
    return base, second


def ping() -> Build:
    return Build(character=PING_COMBO_DICT["eq_liyue2"], constellation=0,
                 weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
                 extra_stats=stats_with_preset(PING_MAIN_STATS),
                 time=PING_TIME)


def qing(ttds_half: bool = False, millelith: bool = False) -> Build:
    weapon = (TTDS_HALF_CATALYSATOR.at(5) if ttds_half
              else TTDS_FULL_CATALYSATOR.at(5))
    artifacts = (MILLELITH,) if millelith else (NOBLESSE,)
    return Build(character=QING_COMBO_DICT["eq"], constellation=6,
                 weapon=weapon, artifacts=artifacts,
                 extra_stats=stats_with_preset(QING_MAIN_STATS),
                 time=QING_TIME)


def yelan() -> Build:
    return Build(character=YELAN_COMBO_DICT["noble_burst"], constellation=0,
                 weapon=FAV_BOW.at(3), artifacts=(NOBLESSE,),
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


def _patch(combo, time_value: float, tags: Sequence[str] = ()):
    def apply(b: Build) -> Build:
        b = replace(b, character=combo, time=time_value)
        return add_state_tags(b, *tags) if tags else b
    return apply


def make_qingping_team(name: str, fourth: Build,
                       fourth_combo_a, fourth_combo_b,
                       times_a: Mapping[str, float],
                       times_b: Mapping[str, float],
                       rotation: str,
                       rotation_b: str | None = None,
                       hydro_resonance: bool = False,
                       ttds_half: bool = False,
                       qing_millelith: bool = False) -> Team:
    hu_a, hu_b = hutao(times_a[HUTAO_NAME], times_b[HUTAO_NAME])
    p = ping()
    q = qing(ttds_half, qing_millelith)
    f_a = replace(fourth, character=fourth_combo_a,
                  time=times_a[fourth.name])
    f_b = replace(fourth, character=fourth_combo_b,
                  time=times_b[fourth.name])
    builds = [hu_a, p, q, f_a]

    buffs = ()
    if hydro_resonance:
        buffs = (Buff(S.HP_PCT, 0.25, target=TEAM,
                      source="Гидро резонанс: +25% макс. HP"),)

    tags = HUTAO_TAGS_HALF if ttds_half else HUTAO_TAGS
    phase_a = Phase(
        "Ротация 1: Q Ху Тао", 1,
        builds={
            HUTAO_NAME: _patch(HUTAO_COMBO_DICT["c1_q"],
                               times_a[HUTAO_NAME], tags),
            PING_NAME: _patch(PING_COMBO_DICT["eq_liyue2"], PING_TIME),
            QING_NAME: _patch(QING_COMBO_DICT["eq"], QING_TIME),
            fourth.name: _patch(fourth_combo_a, times_a[fourth.name]),
        },
        rotation=rotation,
    )
    phase_b = Phase(
        "Ротация 2: без Q Ху Тао", 1,
        builds={
            HUTAO_NAME: _patch(HUTAO_COMBO_DICT["c1_no_q"],
                               times_b[HUTAO_NAME], tags),
            PING_NAME: _patch(PING_COMBO_DICT["eq_liyue2"], PING_TIME),
            QING_NAME: _patch(QING_COMBO_DICT["eq"], QING_TIME),
            fourth.name: _patch(fourth_combo_b, times_b[fourth.name]),
        },
        rotation=rotation_b or rotation,
    )
    return Team(name=name, builds=builds,
                enemy=Enemy(res={"pyro": 0.1, "hydro": 0.1, "cryo": 0.1,
                                  "geo": 0.1},
                            def_mult=0.4875, elevation=0.0),
                buffs=buffs, rotation=rotation, config=Config(),
                phases=(phase_a, phase_b))
