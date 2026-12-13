"""Ху Тао / Е Лань / Мона / Фишль."""

from __future__ import annotations

from ...core.cycle import Phase
from ...core.engine import Config, Team
from ...core.entities import Build, Enemy, add_state_tags
from ...core.stats import S
from ...data.artifacts import (CELESTIAL_GIFT, GOLDEN_TROUPE, NOBLESSE,
                               SHIMENAWA, MILLELITH, EMPYREAN)
from ...data.artifacts_presets import stats_with_preset, STANDART_SUBSTAT_FULL_ATK_PRESET
from ...data.characters.fischl import (FISCHL_COMBO_DICT, FISCHL_KIT,
                                       FISCHL_NAME)
from ...data.characters.hutao import HUTAO_COMBO_DICT, HUTAO_NAME
from ...data.characters.mona import (MONA_COMBO_DICT, MONA_KIT, MONA_NAME)
from ...data.characters.yelan import (YELAN_COMBO_DICT, YELAN_KIT,
                                      YELAN_NAME)
from ...data.tags import TTDS_HALF
from ...data.weapons import (BALLAD_OF_THE_FJORDS, CODEX_FAVONIUS, FAV_BOW,
                             ARTEMISIA, TTDS_HALF_CATALYSATOR)

NAME = "C1R0 Ху Тао, C0R0 Е Лань, C4R0 Мона, C6R0 Фишль"
ROTATION = ("Е Лань E Q N2 / Фишль E/Q / Мона E Q N1 / "
            "Ху Тао E 3(N2W N2C) 5(N2C)")

HUTAO_TIME = 11.38
YELAN_TIME = 2.9
MONA_TIME = 2.87
FISCHL_TIME = 1.2


def make_team(name: str = NAME) -> Team:
    hutao = Build(
        character=HUTAO_COMBO_DICT["n2w_n2c"], constellation=1,
        weapon=BALLAD_OF_THE_FJORDS.at(1), artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset({
            S.BASE_EM: 187, "dmg_bonus.pyro": 0.466,
            S.CRIT_VALUE: 0.311 * 2}), time=HUTAO_TIME)
    yelan = Build(
        character=YELAN_COMBO_DICT["burst_wave"], constellation=0,
        weapon=FAV_BOW.at(5), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({
            S.HP_PCT: 0.466, "dmg_bonus.hydro": 0.466,
            S.CRIT_VALUE: 0.622}), time=YELAN_TIME)
    mona = Build(
        character=MONA_COMBO_DICT["mona_support"], constellation=4,
        weapon=TTDS_HALF_CATALYSATOR.at(5), artifacts=(CELESTIAL_GIFT,),
        extra_stats=stats_with_preset({
            S.CRIT_VALUE: 0.1,},preset=STANDART_SUBSTAT_FULL_ATK_PRESET), time=MONA_TIME)
    fischl = Build(
        character=FISCHL_COMBO_DICT["support"], constellation=6,
        weapon=ARTEMISIA.at(1), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466 , "dmg_bonus.electro": 0.466,
            S.CRIT_VALUE: 0.622}), time=FISCHL_TIME)

    phase = Phase(
        "Единая ротация", 1,
        builds={HUTAO_NAME: lambda b: b,
                YELAN_NAME: lambda b: b,
                MONA_NAME: lambda b: b, FISCHL_NAME: lambda b: b},
        rotation=ROTATION,
    )
    return Team(
        name=name, builds=[hutao, yelan, mona, fischl],
        enemy=Enemy(res={"pyro": 0.1, "hydro": 0.1, "electro": 0.1},
                    def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config(), phases=(phase,))


def all_teams():
    return {NAME: make_team()}
