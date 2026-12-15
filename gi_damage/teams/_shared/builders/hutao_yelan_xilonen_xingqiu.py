"""Отряд Ху Тао / Е Лань / Шилонен / Син Цю.

Две ротации:
    1) с взрывом Ху Тао;
    2) без взрыва Ху Тао.

Сетап как в конфиге HuTaoElanXinXilonen:
    Ху Тао  — C1, Баллада фьордов R1, Симэнава 4ч;
    Е Лань  — C0, Лук фавония R3, Знать 4ч;
    Шилонен — C0, Меч фавония R3, Свиток героя 4ч;
    Син Цю  — C6, Меч фавония R1, Гладиатор 2ч + Знать 2ч.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Dict

from ....core.buffs import TEAM, Buff
from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy
from ....core.stats import S
from ....data.artifacts import GLADIATOR, HERO_SCROLL, NOBLESSE, SHIMENAWA
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.hutao import HUTAO_COMBO_DICT, HUTAO_NAME
from ....data.characters.xilonen import XILONEN_COMBO_DICT, XILONEN_NAME
from ....data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ....data.characters.yelan import YELAN_COMBO_DICT, YELAN_NAME
from ....data.weapons import BALLAD_OF_THE_FJORDS, FAV_BOW, FAV_SWORD

# Главные статы; сабстаты — из стандартного пресета.
HUTAO_MAIN_STATS = {
    S.BASE_EM: 187,
    "dmg_bonus.pyro": 0.466,
    S.CRIT_VALUE: 0.311 * 2,
}
YELAN_MAIN_STATS = {
    S.HP_PCT: 0.466,
    "dmg_bonus.hydro": 0.466,
    S.CRIT_VALUE: 0.622,
}
XILONEN_MAIN_STATS = {
    S.DEF_PCT: 0.583 * 2,
    S.CRIT_VALUE: 0.311 * 2,
}
XINGQIU_MAIN_STATS = {
    S.ATK_PCT: 0.466,
    "dmg_bonus.hydro": 0.466,
    S.CRIT_VALUE: 0.622,
}

# Время на поле, округлённое до 0.1 с.
PHASE_A_TIMES = {HUTAO_NAME: 13.3, YELAN_NAME: 3.6,
                 XILONEN_NAME: 1.3, XINGQIU_NAME: 3.2}
PHASE_B_TIMES = {HUTAO_NAME: 11.9, YELAN_NAME: 3.6,
                 XILONEN_NAME: 1.3, XINGQIU_NAME: 3.4}

ROTATION = (
    'Е Лань E Q / Шилонен E N2 / Син Цю E Q / Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2'
)
ROTATION_B = (
    'Е Лань E Q / Шилонен E N2 / Син Цю E Q / Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2'
)

#: Гидрорезонанс: Е Лань + Син Цю.
TEAM_BUFFS = (
    Buff(S.HP_PCT, 0.25, target=TEAM,
         source="Гидро резонанс: +25% макс. HP"),
)


def enemy() -> Enemy:
    return Enemy(res={"pyro": 0.10, "hydro": 0.10, "geo": 0.10},
                 def_mult=0.4875, elevation=0.0)


def hutao_build() -> Build:
    return Build(character=HUTAO_COMBO_DICT["c1_q"], constellation=1,
                 weapon=BALLAD_OF_THE_FJORDS.at(1),
                 artifacts=(SHIMENAWA,),
                 extra_stats=stats_with_preset(HUTAO_MAIN_STATS),
                 time=PHASE_A_TIMES[HUTAO_NAME])


def yelan_build() -> Build:
    return Build(character=YELAN_COMBO_DICT["noble_burst"], constellation=0,
                 weapon=FAV_BOW.at(5), artifacts=(NOBLESSE,),
                 extra_stats=stats_with_preset(YELAN_MAIN_STATS),
                 time=PHASE_A_TIMES[YELAN_NAME])


def xilonen_build() -> Build:
    return Build(character=XILONEN_COMBO_DICT["skill_n2"], constellation=0,
                 weapon=FAV_SWORD.at(3), artifacts=(HERO_SCROLL,),
                 extra_stats=stats_with_preset(XILONEN_MAIN_STATS),
                 time=PHASE_A_TIMES[XILONEN_NAME])


def xingqiu_build() -> Build:
    return Build(character=XINGQIU_COMBO_DICT["burst_combo"], constellation=6,
                 weapon=FAV_SWORD.at(1),
                 artifacts=(GLADIATOR, NOBLESSE.at(2)),
                 extra_stats=stats_with_preset(XINGQIU_MAIN_STATS),
                 time=PHASE_A_TIMES[XINGQIU_NAME])


def hutao_phase(combo: str, time_value: float):
    def patch(b: Build) -> Build:
        return replace(b, character=HUTAO_COMBO_DICT[combo], time=time_value)
    return patch


def yelan_phase(b: Build) -> Build:
    return replace(b, character=YELAN_COMBO_DICT["noble_burst"],
                   time=PHASE_A_TIMES[YELAN_NAME])


def xilonen_phase(b: Build) -> Build:
    return replace(b, character=XILONEN_COMBO_DICT["skill_n2"],
                   time=PHASE_A_TIMES[XILONEN_NAME])


def xingqiu_phase(time_value: float):
    def patch(b: Build) -> Build:
        return replace(b, character=XINGQIU_COMBO_DICT["burst_combo"],
                       time=time_value)
    return patch


def make_team(name: str) -> Team:
    base = Team(
        name=name,
        builds=[hutao_build(), yelan_build(), xilonen_build(), xingqiu_build()],
        enemy=enemy(),
        buffs=TEAM_BUFFS,
        rotation=ROTATION,
        config=Config(),
    )
    phase_a = Phase(
        "Ротация 1: Q Ху Тао", 1,
        builds={
            HUTAO_NAME: hutao_phase("c1_q", PHASE_A_TIMES[HUTAO_NAME]),
            YELAN_NAME: yelan_phase,
            XILONEN_NAME: xilonen_phase,
            XINGQIU_NAME: xingqiu_phase(PHASE_A_TIMES[XINGQIU_NAME]),
        },
        rotation=ROTATION,
    )
    phase_b = Phase(
        "Ротация 2: без Q Ху Тао", 1,
        builds={
            HUTAO_NAME: hutao_phase("c1_no_q", PHASE_B_TIMES[HUTAO_NAME]),
            YELAN_NAME: yelan_phase,
            XILONEN_NAME: xilonen_phase,
            XINGQIU_NAME: xingqiu_phase(PHASE_B_TIMES[XINGQIU_NAME]),
        },
        rotation=ROTATION_B,
    )
    return replace(base, phases=(phase_a, phase_b))


def team_name() -> str:
    return "C1R0 Ху Тао, C0R0 Е Лань, C0R0 Шилонен, C6R0 Син Цю"


BASE_NAME = team_name()


def all_teams() -> Dict[str, Team]:
    return {BASE_NAME: make_team(BASE_NAME)}
