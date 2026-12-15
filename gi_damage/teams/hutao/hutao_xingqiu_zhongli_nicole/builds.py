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
from ....data.characters.hutao import HUTAO_COMBO_DICT, HUTAO_NAME
from ....data.characters.nicole import NICOLE_COMBO_DICT, NICOLE_NAME
from ....data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ....data.characters.zhongli import (ZHONGLI_COMBO_DICT, ZHONGLI_NAME,
                                        ZHONGLI_TIME)
from ....data.tags import NOBLE, ON, PARAMITA, THEOSIS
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

# Время на поле, округлённое до 0.1 с.
PHASE_A_TIMES = {HUTAO_NAME: 13.1, XINGQIU_NAME: 4.4,
                 ZHONGLI_NAME: 1.6, NICOLE_NAME: 2.7}
PHASE_B_TIMES = {HUTAO_NAME: 11.7, XINGQIU_NAME: 5.8,
                 ZHONGLI_NAME: 1.6, NICOLE_NAME: 2.7}

ROTATION = (
    'Син Цю E Q / Чжунли hE / Николь E Q / Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2'
)
ROTATION_B = (
    'Син Цю E Q / Чжунли hE / Николь E Q / Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2'
)

TEAM_BUFFS = (
    Buff(S.ATK_PCT, 0.25, target=TEAM,
         source="Пиро резонанс: +25% АТК"),
)

#: Темповые баффы Ху Тао в этом отряде:
#: NOBLE — Знать; THEOSIS — +300 АТК Николь; PARAMITA — окно E.
HUTAO_TAGS = (ON, PARAMITA, THEOSIS, NOBLE)


def enemy() -> Enemy:
    return Enemy(res={"pyro": 0.10, "hydro": 0.10, "geo": 0.10},
                 def_mult=0.4875, elevation=0.0)


def hutao_build() -> Build:
    return Build(character=HUTAO_COMBO_DICT["c1_q"], constellation=1,
                 weapon=BALLAD_OF_THE_FJORDS.at(1),
                 artifacts=(SHIMENAWA,), extra_stats=stats_with_preset(HUTAO_MAIN_STATS),
                 time=PHASE_A_TIMES[HUTAO_NAME])


def xingqiu_build() -> Build:
    return Build(character=XINGQIU_COMBO_DICT["burst_combo"], constellation=6,
                 weapon=FAV_SWORD.at(5), artifacts=(NOBLESSE,),
                 extra_stats=stats_with_preset(XINGQIU_MAIN_STATS),
                 time=PHASE_A_TIMES[XINGQIU_NAME])


def zhongli_build() -> Build:
    return Build(character=ZHONGLI_COMBO_DICT["hold_e"], constellation=0,
                 weapon=DEATHMATCH.at(1), artifacts=(EMPYREAN,),
                 extra_stats=stats_with_preset(ZHONGLI_MAIN_STATS), time=ZHONGLI_TIME)


def nicole_build() -> Build:
    return Build(character=NICOLE_COMBO_DICT["burst_support"], constellation=0,
                 weapon=OATHSWORN_EYE.at(5), artifacts=(CELESTIAL_GIFT,),
                 extra_stats=stats_with_preset(NICOLE_MAIN_STATS), time=PHASE_A_TIMES[NICOLE_NAME])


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


def nicole_phase(b: Build) -> Build:
    b = replace(b, character=NICOLE_COMBO_DICT["burst_support"],
                time=PHASE_A_TIMES[NICOLE_NAME])
    return add_state_tags(b, NOBLE)


def make_team(name: str) -> Team:
    base = Team(
        name=name,
        builds=[hutao_build(), xingqiu_build(), zhongli_build(), nicole_build()],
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
            NICOLE_NAME: nicole_phase,
        },
        rotation=ROTATION,
    )
    phase_b = Phase(
        "Ротация 2: без Q Ху Тао", 1,
        builds={
            HUTAO_NAME: hutao_phase("c1_no_q", PHASE_B_TIMES[HUTAO_NAME]),
            XINGQIU_NAME: xingqiu_phase(PHASE_B_TIMES[XINGQIU_NAME]),
            ZHONGLI_NAME: zhongli_phase,
            NICOLE_NAME: nicole_phase,
        },
        rotation=ROTATION_B,
    )
    return replace(base, phases=(phase_a, phase_b))


def team_name() -> str:
    return "C1R0 Ху Тао, C6R0 Син Цю, C0R0 Чжунли, C0R0 Николь"


BASE_NAME = team_name()


def all_teams() -> Dict[str, Team]:
    return {BASE_NAME: make_team(BASE_NAME)}
