"""Отряд Ху Тао / Син Цю / Сахароза / Николь.

Две ротации: первая — со взрывом Ху Тао и взрывом Сахарозы, вторая — без
взрыва Ху Тао и без взрыва Сахарозы. Время и число ударов взяты из журнала
gcsim (`sample_hutao.json`, 4 цикла → первые две ротации).

Сетап как в конфиге:
    Ху Тао   — C1, Баллада фьордов R1, Воспоминания Симэнавы 4ч;
    Син Цю   — C6, Меч фавония R5, Знать 4ч;
    Сахароза — C6, Эпос R5, Изумрудная тень 4ч;
    Николь   — C0, Око клятвы R5, Дар небес 4ч.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Dict

from ...core.buffs import TEAM, Buff
from ...core.cycle import Phase
from ...core.engine import Config, Team
from ...core.entities import Build, Enemy, add_state_tags
from ...core.stats import S
from ...data.artifacts import CELESTIAL_GIFT, NOBLESSE, SHIMENAWA, VIRIDESCENT
from ...data.artifacts_presets import stats_with_preset
from ...data.characters.hutao import HUTAO_COMBO_DICT, HUTAO_NAME
from ...data.characters.nicole import NICOLE_COMBO_DICT, NICOLE_NAME
from ...data.characters.sucrose import SUCROSE_COMBO_DICT
from ...data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ...data.tags import (INST, NOBLE, ON, PARAMITA, SUCROSE_PASSIVE,
                          THEOSIS, TTDS_FULL, VV_HYDRO, VV_PYRO)
from ...data.weapons import (BALLAD_OF_THE_FJORDS, FAV_SWORD, OATHSWORN_EYE,
                             TTDS_FULL_CATALYSATOR)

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

# Время на поле по двум первым ротациям gcsim.
PHASE_A_TIMES = {HUTAO_NAME: 13.13, XINGQIU_NAME: 4.35,
                 "Сахароза": 1.01, NICOLE_NAME: 2.67}
PHASE_B_TIMES = {HUTAO_NAME: 11.67, XINGQIU_NAME: 5.82,
                 "Сахароза": 1.01, NICOLE_NAME: 2.67}

ROTATION = (
    'Син Цю E dash N1 Q N1 / Николь E Q N1 / Сахароза E dash Q / Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2 / Син Цю N4'
)
ROTATION_B = (
    'Син Цю E dash N1 Q N1 / Николь E Q N1 / Сахароза E dash / Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2 / Син Цю N4'
)

#: Пирорезонанс: Ху Тао + Николь.
TEAM_BUFFS = (
    Buff(S.ATK_PCT, 0.25, target=TEAM,
         source="Пиро резонанс: +25% АТК"),
)

#: Теги, которые получают все удары Ху Тао:
#:   NOBLE          — Знать 4ч (Син Цю), +20% АТК;
#:   VV_HYDRO/PYRO  — Изумрудная тень 4ч (Сахароза), -40% сопр.;
#:   TTDS_FULL      — Эпос R5 (Сахароза), +48% АТК;
#:   INST           — окно A4 Сахарозы: +20% её МС отряду;
#:   SUCROSE_PASSIVE— A1 Сахарозы: +50 МС после рассеивания;
#:   THEOSIS        — +300 АТК от Николь;
#:   PARAMITA       — окно E Ху Тао, бонус АТК от HP.
HUTAO_TAGS = (ON, PARAMITA, THEOSIS, NOBLE, TTDS_FULL, VV_HYDRO, VV_PYRO,
              INST, SUCROSE_PASSIVE)


def enemy() -> Enemy:
    return Enemy(res={"pyro": 0.10, "hydro": 0.10, "anemo": 0.10},
                 def_mult=0.4875, elevation=0.0)


def hutao_build() -> Build:
    return Build(
        character=HUTAO_COMBO_DICT["c1_q_no_liyue"],
        constellation=1,
        weapon=BALLAD_OF_THE_FJORDS.at(1),
        artifacts=(SHIMENAWA,),
        extra_stats=stats_with_preset(HUTAO_MAIN_STATS),
        time=PHASE_A_TIMES[HUTAO_NAME],
    )


def xingqiu_build() -> Build:
    return Build(
        character=XINGQIU_COMBO_DICT["vv_burst_combo"],
        constellation=6,
        weapon=FAV_SWORD.at(5),
        artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset(XINGQIU_MAIN_STATS),
        time=PHASE_A_TIMES[XINGQIU_NAME],
    )


def sucrose_build() -> Build:
    return Build(
        character=SUCROSE_COMBO_DICT["vv_q"],
        constellation=6,
        weapon=TTDS_FULL_CATALYSATOR.at(5),
        artifacts=(VIRIDESCENT,),
        extra_stats=stats_with_preset(SUCROSE_MAIN_STATS),
        time=PHASE_A_TIMES["Сахароза"],
    )


def nicole_build() -> Build:
    return Build(
        character=NICOLE_COMBO_DICT["burst_support"],
        constellation=0,
        weapon=OATHSWORN_EYE.at(5),
        artifacts=(CELESTIAL_GIFT,),
        extra_stats=stats_with_preset(NICOLE_MAIN_STATS),
        time=PHASE_A_TIMES[NICOLE_NAME],
    )


# --------------------------------------------------------------------------- #
#  Патчи фаз                                                                  #
# --------------------------------------------------------------------------- #
def hutao_phase(combo: str, time_value: float):
    def patch(b: Build) -> Build:
        b = replace(b, character=HUTAO_COMBO_DICT[combo], time=time_value)
        return add_state_tags(b, *HUTAO_TAGS)
    return patch


def sucrose_phase(combo: str):
    def patch(b: Build) -> Build:
        b = replace(b, character=SUCROSE_COMBO_DICT[combo],
                    time=PHASE_A_TIMES["Сахароза"])
        # Ноблесс активируется взрывом Син Цю до действий Сахарозы.
        return add_state_tags(b, NOBLE)
    return patch


def nicole_patch(b: Build) -> Build:
    b = replace(b, character=NICOLE_COMBO_DICT["burst_support"],
                time=PHASE_A_TIMES[NICOLE_NAME])
    return add_state_tags(b, NOBLE)


def xingqiu_phase(time_value: float):
    def patch(b: Build) -> Build:
        return replace(b, character=XINGQIU_COMBO_DICT["vv_burst_combo"],
                       time=time_value)
    return patch


# --------------------------------------------------------------------------- #
def make_team(name: str) -> Team:
    base = Team(
        name=name,
        builds=[hutao_build(), xingqiu_build(), sucrose_build(), nicole_build()],
        enemy=enemy(),
        buffs=TEAM_BUFFS,
        rotation=ROTATION,
        config=Config(),
    )
    phase_a = Phase(
        "Ротация 1: Q Ху Тао + Q Сахарозы", 1,
        builds={
            HUTAO_NAME: hutao_phase("c1_q_no_liyue",
                                    PHASE_A_TIMES[HUTAO_NAME]),
            XINGQIU_NAME: xingqiu_phase(PHASE_A_TIMES[XINGQIU_NAME]),
            "Сахароза": sucrose_phase("vv_q"),
            NICOLE_NAME: nicole_patch,
        },
        rotation=ROTATION,
    )
    phase_b = Phase(
        "Ротация 2: без Q Ху Тао и без Q Сахарозы", 1,
        builds={
            HUTAO_NAME: hutao_phase("c1_no_q_no_liyue",
                                    PHASE_B_TIMES[HUTAO_NAME]),
            XINGQIU_NAME: xingqiu_phase(PHASE_B_TIMES[XINGQIU_NAME]),
            "Сахароза": sucrose_phase("vv_no_q"),
            NICOLE_NAME: nicole_patch,
        },
        rotation=ROTATION_B,
    )
    return replace(base, phases=(phase_a, phase_b))


def team_name() -> str:
    return ("C1R0 Ху Тао, C6R0 Син Цю, C6R0 Сахароза, C0R0 Николь")


BASE_NAME = team_name()


def all_teams() -> Dict[str, Team]:
    return {BASE_NAME: make_team(BASE_NAME)}
