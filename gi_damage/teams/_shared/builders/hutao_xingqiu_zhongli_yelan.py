"""Отряд Ху Тао / Син Цю / Чжунли / Е Лань.

Две ротации:
    1) с Q Ху Тао;
    2) без Q Ху Тао.

Сетап:
    Ху Тао  — C1, Баллада фьордов R1, Симэнава 4ч;
    Син Цю  — C6, Меч фавония R5, Гладиатор 2ч + Знать 2ч;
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
from ....core.entities import Build, Enemy, add_state_tags
from ....core.stats import S
from ....data.artifacts import EMPYREAN, GLADIATOR, NOBLESSE, SHIMENAWA
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.hutao import HUTAO_COMBO_DICT, HUTAO_NAME
from ....data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ....data.characters.yelan import YELAN_COMBO_DICT, YELAN_NAME
from ....data.characters.zhongli import (ZHONGLI_COMBO_DICT, ZHONGLI_NAME,
                                        ZHONGLI_TIME)
from ....data.tags import NOBLE, ON, PARAMITA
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

PHASE_A_TIMES = {HUTAO_NAME: 13.1, XINGQIU_NAME: 4.4,
                 ZHONGLI_NAME: 1.6, YELAN_NAME: 3.6}
PHASE_B_TIMES = {HUTAO_NAME: 11.7, XINGQIU_NAME: 5.8,
                 ZHONGLI_NAME: 1.6, YELAN_NAME: 3.6}

ROTATION = (
    'Син Цю E Q / Чжунли hE / Е Лань E Q / Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2'
)
ROTATION_B = (
    'Син Цю E Q / Чжунли hE / Е Лань E Q / Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2'
)

TEAM_BUFFS = (
    Buff(S.HP_PCT, 0.25, target=TEAM,
         source="Гидро резонанс: +25% макс. HP"),
)

#: Ху Тао получает Знать от взрыва Е Лань, PARAMITA — своё окно E.
HUTAO_TAGS = (ON, PARAMITA, NOBLE)


def enemy() -> Enemy:
    return Enemy(res={"pyro": 0.10, "hydro": 0.10, "geo": 0.10},
                 def_mult=0.4875, elevation=0.0)


def hutao_build() -> Build:
    return Build(character=HUTAO_COMBO_DICT["c1_q"], constellation=1,
                 weapon=BALLAD_OF_THE_FJORDS.at(1),
                 artifacts=(SHIMENAWA,),
                 extra_stats=stats_with_preset(HUTAO_MAIN_STATS),
                 time=PHASE_A_TIMES[HUTAO_NAME])


def xingqiu_build() -> Build:
    return Build(character=XINGQIU_COMBO_DICT["burst_combo"], constellation=6,
                 weapon=FAV_SWORD.at(5),
                 artifacts=(GLADIATOR, NOBLESSE.at(2)),
                 extra_stats=stats_with_preset(XINGQIU_MAIN_STATS),
                 time=PHASE_A_TIMES[XINGQIU_NAME])


def zhongli_build() -> Build:
    return Build(character=ZHONGLI_COMBO_DICT["hold_e"], constellation=0,
                 weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
                 extra_stats=stats_with_preset(ZHONGLI_MAIN_STATS),
                 time=ZHONGLI_TIME)


def yelan_build() -> Build:
    return Build(character=YELAN_COMBO_DICT["noble_burst"], constellation=0,
                 weapon=FAV_BOW.at(5), artifacts=(NOBLESSE,),
                 extra_stats=stats_with_preset(YELAN_MAIN_STATS),
                 time=PHASE_A_TIMES[YELAN_NAME])


def hutao_phase(combo: str, time_value: float):
    def patch(b: Build) -> Build:
        b = replace(b, character=HUTAO_COMBO_DICT[combo], time=time_value)
        return add_state_tags(b, *HUTAO_TAGS)
    return patch


def xingqiu_phase(time_value: float):
    def patch(b: Build) -> Build:
        return replace(b, character=XINGQIU_COMBO_DICT["burst_combo"],
                       time=time_value)
    return patch


def zhongli_phase(b: Build) -> Build:
    return replace(b, character=ZHONGLI_COMBO_DICT["hold_e"],
                   time=ZHONGLI_TIME)


def yelan_phase(b: Build) -> Build:
    return replace(b, character=YELAN_COMBO_DICT["noble_burst"],
                   time=PHASE_A_TIMES[YELAN_NAME])


def make_team(name: str) -> Team:
    base = Team(
        name=name,
        builds=[hutao_build(), xingqiu_build(), zhongli_build(), yelan_build()],
        enemy=enemy(),
        buffs=TEAM_BUFFS,
        rotation=ROTATION,
        config=Config(),
    )
    phase_a = Phase(
        "Ротация 1: Q Ху Тао", 1,
        builds={
            HUTAO_NAME: hutao_phase("c1_q", PHASE_A_TIMES[HUTAO_NAME]),
            XINGQIU_NAME: xingqiu_phase(PHASE_A_TIMES[XINGQIU_NAME]),
            ZHONGLI_NAME: zhongli_phase,
            YELAN_NAME: yelan_phase,
        },
        rotation=ROTATION,
    )
    phase_b = Phase(
        "Ротация 2: без Q Ху Тао", 1,
        builds={
            HUTAO_NAME: hutao_phase("c1_no_q", PHASE_B_TIMES[HUTAO_NAME]),
            XINGQIU_NAME: xingqiu_phase(PHASE_B_TIMES[XINGQIU_NAME]),
            ZHONGLI_NAME: zhongli_phase,
            YELAN_NAME: yelan_phase,
        },
        rotation=ROTATION_B,
    )
    return replace(base, phases=(phase_a, phase_b))


def team_name() -> str:
    return "C1R0 Ху Тао, C6R0 Син Цю, C0R0 Чжунли, C0R0 Е Лань"


BASE_NAME = team_name()


def all_teams() -> Dict[str, Team]:
    return {BASE_NAME: make_team(BASE_NAME)}
