"""Ху Тао / Е Лань / Мона / Фишль."""

from __future__ import annotations

from dataclasses import replace

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy
from ....core.stats import S
from ....data.artifacts import (CELESTIAL_GIFT, GOLDEN_TROUPE, NOBLESSE,
                               SHIMENAWA, MILLELITH, EMPYREAN)
from ....data.artifacts_presets import stats_with_preset, STANDART_SUBSTAT_FULL_ATK_PRESET
from ....data.characters.fischl import (FISCHL_COMBO_DICT, FISCHL_KIT,
                                       FISCHL_NAME)
from ....data.characters.hutao import (HUTAO_COMBO_DICT, HUTAO_NAME,
                                       HUTAO_TEAM_ROTATIONS, resolve_rotation,
                                       rotation_patch)
from ....data.characters.mona import (MONA_COMBO_DICT, MONA_KIT, MONA_NAME)
from ....data.characters.yelan import (YELAN_COMBO_DICT, YELAN_KIT,
                                      YELAN_NAME)
from ....data.tags import TTDS
from ....data.weapons import (BALLAD_OF_THE_FJORDS, CODEX_FAVONIUS, FAV_BOW,
                             ARTEMISIA, TTDS_CATALYSATOR)

NAME = "C1R0 Ху Тао, C0R0 Е Лань, C4R0 Мона, C6R0 Фишль"
TEAM_KEY = "yelan_mona_fischl"


def make_team(name: str = NAME, rotation: str | None = None) -> Team:
    selected = rotation or HUTAO_TEAM_ROTATIONS[TEAM_KEY]
    profile, times = resolve_rotation(
        selected,
        (HUTAO_NAME, YELAN_NAME, MONA_NAME, FISCHL_NAME),
        phases=1,
    )
    first = times[0]
    hutao = Build(
        character=HUTAO_COMBO_DICT[profile.phases[0].combo], constellation=1,
        weapon=BALLAD_OF_THE_FJORDS.at(1), artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset({
            S.BASE_EM: 187, "dmg_bonus.pyro": 0.466,
            S.CRIT_VALUE: 0.311 * 2}), time=first[HUTAO_NAME])
    yelan = Build(
        character=YELAN_COMBO_DICT["noble_burst"], constellation=0,
        weapon=FAV_BOW.at(5), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({
            S.HP_PCT: 0.466, "dmg_bonus.hydro": 0.466,
            S.CRIT_VALUE: 0.622}), time=first[YELAN_NAME])
    mona = Build(
        character=MONA_COMBO_DICT["mona_support"], constellation=4,
        weapon=TTDS_CATALYSATOR.at(5), artifacts=(CELESTIAL_GIFT,),
        extra_stats=stats_with_preset({
            S.CRIT_VALUE: 0.1,},
            preset=STANDART_SUBSTAT_FULL_ATK_PRESET),
        time=first[MONA_NAME])
    fischl = Build(
        character=FISCHL_COMBO_DICT["support"], constellation=6,
        weapon=ARTEMISIA.at(1), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466 , "dmg_bonus.electro": 0.466,
            S.CRIT_VALUE: 0.622}), time=first[FISCHL_NAME])

    phases = tuple(
        Phase(
            phase.name, 1,
            builds={
                HUTAO_NAME: rotation_patch(phase, phase_times[HUTAO_NAME]),
                YELAN_NAME: lambda b, t=phase_times[YELAN_NAME]: replace(
                    b, character=YELAN_COMBO_DICT["noble_burst"], time=t),
                MONA_NAME: lambda b, t=phase_times[MONA_NAME]: replace(
                    b, character=MONA_COMBO_DICT["mona_support"], time=t),
                FISCHL_NAME: lambda b, t=phase_times[FISCHL_NAME]: replace(
                    b, character=FISCHL_COMBO_DICT["support"], time=t),
            },
            rotation=phase.rotation,
        )
        for phase, phase_times in zip(profile.phases, times)
    )
    return Team(
        name=name, builds=[hutao, yelan, mona, fischl],
        enemy=Enemy(res={"pyro": 0.1, "hydro": 0.1, "electro": 0.1},
                    def_mult=0.4875, elevation=0.0),
        rotation=profile.phases[0].rotation, config=Config(), phases=phases)


def all_teams(rotation: str | None = None):
    return {NAME: make_team(rotation=rotation)}
