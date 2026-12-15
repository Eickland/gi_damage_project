"""Отряд Ху Тао / Син Цю / Сахароза / Николь.

Две ротации: первая — со взрывом Ху Тао и взрывом Сахарозы, вторая — без
взрыва Ху Тао и без взрыва Сахарозы. Время и число ударов взяты из журнала
gcsim (`sample_hutao.json`, 4 цикла → первые две ротации).
Баффы Ху Тао размечены пофазно и поударно по `sample.gz` (gcsim): у каждого
вхождения свои теги NOBLE/VV/TTDS/INST/SUCROSE_PASSIVE/THEOSIS/PARAMITA,
включая физические удары после окончания E и внеполевые тики Blood Blossom.

Источники и баффы этих двух фаз лежат в `data/characters/hutao.py`
(комбо `nicole_sucrose_q` / `nicole_sucrose_no_q`).

Сетап как в конфиге:
    Ху Тао   — C1, Баллада фьордов R1, Воспоминания Симэнавы 4ч;
    Син Цю   — C6, Меч фавония R5, Знать 4ч;
    Сахароза — C6, Эпос R5, Изумрудная тень 4ч;
    Николь   — C0, Око клятвы R5, Дар небес 4ч.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Dict

from ....core.buffs import TEAM, Buff
from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags
from ....core.stats import S
from ....data.artifacts import CELESTIAL_GIFT, NOBLESSE, SHIMENAWA, VIRIDESCENT
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.hutao import (HUTAO_COMBO_DICT, HUTAO_NAME,
                                       HUTAO_TEAM_ROTATIONS, resolve_rotation,
                                       rotation_patch)
from ....data.characters.nicole import NICOLE_COMBO_DICT, NICOLE_NAME
from ....data.characters.sucrose import SUCROSE_COMBO_DICT
from ....data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ....data.tags import NOBLE
from ....data.weapons import (BALLAD_OF_THE_FJORDS, FAV_SWORD, OATHSWORN_EYE,
                             TTDS_CATALYSATOR)

# Главные статы из конфига. Сабстаты добавляются пресетом (по умолчанию
# стандартный), а не копируются из конфига симулятора.
HUTAO_MAIN_STATS = {
    S.BASE_EM: 187,
    "dmg_bonus.pyro": 0.466,
    S.CRIT_VALUE: 0.311 * 2,
}
XINGQIU_MAIN_STATS = {
    "dmg_bonus.hydro": 0.466,
    S.CRIT_VALUE: 0.311 * 2,
}
SUCROSE_MAIN_STATS = {
    S.BASE_EM: 187 * 3,
}
NICOLE_MAIN_STATS = {
    S.ATK_PCT: 0.466 * 3,
}

SUCROSE_NAME = "Сахароза"
TEAM_KEY = "nicole_sucrose_xingqiu"
#: Комбо Сахарозы следует за Q-фазой Ху Тао, а не за номером фазы в билдере.
SUCROSE_COMBO_BY_HUTAO = {
    "nicole_sucrose_q": "vv_q",
    "nicole_sucrose_no_q": "vv_no_q",
}

#: Пирорезонанс: Ху Тао + Николь.
TEAM_BUFFS = (
    Buff(S.ATK_PCT, 0.25, target=TEAM,
         source="Пиро резонанс: +25% АТК"),
)


def enemy() -> Enemy:
    return Enemy(res={"pyro": 0.10, "hydro": 0.10, "anemo": 0.10},
                 def_mult=0.4875, elevation=0.0)


def hutao_build(phase, time_value: float) -> Build:
    return Build(
        character=HUTAO_COMBO_DICT[phase.combo],
        constellation=1,
        weapon=BALLAD_OF_THE_FJORDS.at(1),
        artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset(HUTAO_MAIN_STATS),
        time=time_value,
    )


def xingqiu_build(time_value: float) -> Build:
    return Build(
        character=XINGQIU_COMBO_DICT["vv_burst_combo"],
        constellation=6,
        weapon=FAV_SWORD.at(5),
        artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset(XINGQIU_MAIN_STATS),
        time=time_value,
    )


def sucrose_build(combo: str, time_value: float) -> Build:
    return Build(
        character=SUCROSE_COMBO_DICT[combo],
        constellation=6,
        weapon=TTDS_CATALYSATOR.at(5),
        artifacts=(VIRIDESCENT,),
        extra_stats=stats_with_preset(SUCROSE_MAIN_STATS),
        time=time_value,
    )


def nicole_build(time_value: float) -> Build:
    return Build(
        character=NICOLE_COMBO_DICT["burst_support"],
        constellation=0,
        weapon=OATHSWORN_EYE.at(5),
        artifacts=(CELESTIAL_GIFT,),
        extra_stats=stats_with_preset(NICOLE_MAIN_STATS),
        time=time_value,
    )


# --------------------------------------------------------------------------- #
#  Патчи фаз                                                                  #
# --------------------------------------------------------------------------- #
def xingqiu_phase(time_value: float):
    def patch(b: Build) -> Build:
        return replace(b, character=XINGQIU_COMBO_DICT["vv_burst_combo"],
                       time=time_value)
    return patch


def sucrose_phase(combo: str, time_value: float):
    def patch(b: Build) -> Build:
        b = replace(b, character=SUCROSE_COMBO_DICT[combo],
                    time=time_value)
        # Ноблесс активируется взрывом Син Цю до действий Сахарозы.
        return add_state_tags(b, NOBLE)
    return patch


def nicole_phase(time_value: float):
    def patch(b: Build) -> Build:
        b = replace(b, character=NICOLE_COMBO_DICT["burst_support"],
                    time=time_value)
        return add_state_tags(b, NOBLE)
    return patch


# --------------------------------------------------------------------------- #
def make_team(name: str, rotation: str | None = None) -> Team:
    selected = rotation or HUTAO_TEAM_ROTATIONS[TEAM_KEY]
    profile, times = resolve_rotation(
        selected,
        (HUTAO_NAME, XINGQIU_NAME, SUCROSE_NAME, NICOLE_NAME),
    )
    first = times[0]
    base = Team(
        name=name,
        builds=[
            hutao_build(profile.phases[0], first[HUTAO_NAME]),
            xingqiu_build(first[XINGQIU_NAME]),
            sucrose_build(SUCROSE_COMBO_BY_HUTAO[profile.phases[0].combo],
                          first[SUCROSE_NAME]),
            nicole_build(first[NICOLE_NAME]),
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
                SUCROSE_NAME: sucrose_phase(
                    SUCROSE_COMBO_BY_HUTAO[phase.combo],
                    phase_times[SUCROSE_NAME]),
                NICOLE_NAME: nicole_phase(phase_times[NICOLE_NAME]),
            },
            rotation=phase.rotation,
        )
        for phase, phase_times in zip(profile.phases, times)
    )
    return replace(base, phases=phases)


def team_name() -> str:
    return ("C1R0 Ху Тао, C6R0 Син Цю, C6R0 Сахароза, C0R0 Николь")


BASE_NAME = team_name()


def all_teams(rotation: str | None = None) -> Dict[str, Team]:
    return {BASE_NAME: make_team(BASE_NAME, rotation=rotation)}
