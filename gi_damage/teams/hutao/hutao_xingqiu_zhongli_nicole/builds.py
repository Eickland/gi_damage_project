"""Отряд Ху Тао / Син Цю / Чжунли / Николь.

Две ротации:
    1) Xingqiu E Q / Zhongli hE / Nicole E Q / Hu Tao combo с Q;
    2) то же, но без Q Ху Тао.

Сетап:
    Ху Тао  — C1, Баллада фьордов R1, Воспоминания Симэнавы 4ч;
    Син Цю  — C6, Меч фавония R5, Знать 4ч;
    Чжунли  — C0, Копьё фавония R5, Миллелит 4ч;
    Николь  — C0, Клятва ока R5, Дар небес 4ч.

Время персонажей и отряда округлено до одного знака после запятой.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Dict

from ....core.buffs import TEAM, Buff
from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags
from ....core.stats import S
from ....data.artifacts import CELESTIAL_GIFT, EMPYREAN, NOBLESSE, SHIMENAWA
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.hutao import (HUTAO_COMBO_DICT, HUTAO_NAME,
                                       HUTAO_TEAM_ROTATIONS, resolve_rotation,
                                       rotation_patch)
from ....data.characters.nicole import NICOLE_COMBO_DICT, NICOLE_NAME
from ....data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ....data.characters.zhongli import ZHONGLI_COMBO_DICT, ZHONGLI_NAME
from ....data.tags import NOBLE
from ....data.weapons import (BALLAD_OF_THE_FJORDS, FAV_LANCE, FAV_SWORD,DEATHMATCH,
                             OATHSWORN_EYE)

# Главные статы. Сабстаты добавляются пресетом (стандартным), а не
# копируются из конфига симулятора.
HUTAO_MAIN_STATS = {
    S.BASE_EM: 187,
    "dmg_bonus.pyro": 0.466,
    S.CRIT_VALUE: 0.311 * 2,
}
XINGQIU_MAIN_STATS = {
    "dmg_bonus.hydro": 0.466,
    S.CRIT_VALUE: 0.311 * 2,
}
NICOLE_MAIN_STATS = {
    S.ATK_PCT: 0.466 * 3,
}
# Чжунли: главные статы — HP%.
ZHONGLI_MAIN_STATS = {
    S.HP_PCT: 0.466 * 3,
}

TEAM_KEY = "xingqiu_zhongli_nicole"

TEAM_BUFFS = (
    Buff(S.ATK_PCT, 0.25, target=TEAM,
         source="Пиро резонанс: +25% АТК"),
)

def enemy() -> Enemy:
    return Enemy(res={"pyro": 0.10, "hydro": 0.10, "geo": 0.10},
                 def_mult=0.4875, elevation=0.0)


def hutao_build(phase, time_value: float) -> Build:
    return Build(character=HUTAO_COMBO_DICT[phase.combo], constellation=1,
                 weapon=BALLAD_OF_THE_FJORDS.at(1),
                 artifacts=(SHIMENAWA,), extra_stats=stats_with_preset(HUTAO_MAIN_STATS),
                 time=time_value)


def xingqiu_build(time_value: float) -> Build:
    return Build(character=XINGQIU_COMBO_DICT["burst_combo"], constellation=6,
                 weapon=FAV_SWORD.at(5), artifacts=(NOBLESSE,),
                 extra_stats=stats_with_preset(XINGQIU_MAIN_STATS),
                 time=time_value)


def zhongli_build(time_value: float) -> Build:
    return Build(character=ZHONGLI_COMBO_DICT["hold_e"], constellation=0,
                 weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
                 extra_stats=stats_with_preset(ZHONGLI_MAIN_STATS),
                 time=time_value)


def nicole_build(time_value: float) -> Build:
    return Build(character=NICOLE_COMBO_DICT["burst_support"], constellation=0,
                 weapon=OATHSWORN_EYE.at(5), artifacts=(CELESTIAL_GIFT,),
                 extra_stats=stats_with_preset(NICOLE_MAIN_STATS),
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


def nicole_phase(time_value: float):
    def patch(b: Build) -> Build:
        b = replace(b, character=NICOLE_COMBO_DICT["burst_support"],
                    time=time_value)
        return add_state_tags(b, NOBLE)
    return patch


def make_team(name: str, rotation: str | None = None) -> Team:
    selected = rotation or HUTAO_TEAM_ROTATIONS[TEAM_KEY]
    profile, times = resolve_rotation(
        selected,
        (HUTAO_NAME, XINGQIU_NAME, ZHONGLI_NAME, NICOLE_NAME),
        phases=2,
    )
    first = times[0]
    base = Team(
        name=name,
        builds=[
            hutao_build(profile.phases[0], first[HUTAO_NAME]),
            xingqiu_build(first[XINGQIU_NAME]),
            zhongli_build(first[ZHONGLI_NAME]),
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
                ZHONGLI_NAME: zhongli_phase(phase_times[ZHONGLI_NAME]),
                NICOLE_NAME: nicole_phase(phase_times[NICOLE_NAME]),
            },
            rotation=phase.rotation,
        )
        for phase, phase_times in zip(profile.phases, times)
    )
    return replace(base, phases=phases)


def team_name() -> str:
    return "C1R0 Ху Тао, C6R0 Син Цю, C0R0 Чжунли, C0R0 Николь"


BASE_NAME = team_name()


def all_teams(rotation: str | None = None) -> Dict[str, Team]:
    return {BASE_NAME: make_team(BASE_NAME, rotation=rotation)}
