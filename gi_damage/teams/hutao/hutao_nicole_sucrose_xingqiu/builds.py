"""Отряд Ху Тао / Син Цю / Сахароза / Николь.

Две ротации: первая — со взрывом Ху Тао и взрывом Сахарозы, вторая — без
взрыва Ху Тао и без взрыва Сахарозы. Время и число ударов взяты из журнала
gcsim (`sample_hutao.json`, 4 цикла → первые две ротации).
Баффы Ху Тао размечены пофазно и поударно по `sample.gz` (gcsim): у каждого
вхождения свои теги NOBLE/VV/TTDS/INST/SUCROSE_PASSIVE/THEOSIS/PARAMITA,
включая физические удары после окончания E и внеполевые тики Blood Blossom.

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
from ....core.entities import (Build, Character, Enemy, add_state_tags,
                              with_rotation)
from ....core.reactions import VAPORIZE_PYRO
from ....core.sources import elemental, occ
from ....core.stats import S
from ....data.artifacts import CELESTIAL_GIFT, NOBLESSE, SHIMENAWA, VIRIDESCENT
from ....data.artifacts_presets import stats_with_preset
from ....data.characters.hutao import (BLOOD_BLOSSOM_MV, BURST_LOW_HP_MV,
                                      CHARGED_MV, HUTAO_KIT, HUTAO_NAME,
                                      NA_MV, NICOLE_PROJECTION_MV, umbra_mv)
from ....data.characters.nicole import NICOLE_COMBO_DICT, NICOLE_NAME
from ....data.characters.sucrose import SUCROSE_COMBO_DICT
from ....data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME
from ....data.tags import (ARCANE_PROJECTION, CLEANSING, INST, NOBLE, OFF, ON,
                          PARAMITA, SUCROSE_PASSIVE, THEOSIS, TTDS,
                          VV_PYRO)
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

#: Баффы Ху Тао размечены по `sample.gz` (gcsim): у каждого вхождения
#: свой набор тегов, а не один общий на всю фазу.
#: Коды в таблицах ниже:
#:   P — PARAMITA, N — NOBLE, T — TTDS, I — INST (A4 Сахарозы),
#:   S — SUCROSE_PASSIVE (A1 Сахарозы), G — THEOSIS, V — VV_PYRO,
#:   C — CLEANSING (для имени источника «Очищение»; Пин в отряде нет).
_HUTAO_TAG = {
    "P": PARAMITA,
    "N": NOBLE,
    "T": TTDS,
    "I": INST,
    "S": SUCROSE_PASSIVE,
    "G": THEOSIS,
    "V": VV_PYRO,
    "C": CLEANSING,
}


def _hu_hits(*groups):
    """Occurrence из таблицы (count, on_field, vape, коды тегов)."""
    out = []
    for count, on_field, vape, codes in groups:
        tags = [ON if on_field else OFF]
        tags.extend(_HUTAO_TAG[c] for c in codes)
        out.append(occ(count, *tags,
                       amplifying=VAPORIZE_PYRO if vape else None))
    return out


def _hutao_c1_sources(two_stacks, three_stacks):
    return (
        elemental("C1: Умбра (2 стака)", "atk", umbra_mv(0.60), "pyro", "charged",
                  _hu_hits(*two_stacks)),
        elemental("C1: Умбра (3 стака)", "atk", umbra_mv(0.90), "pyro", "charged",
                  _hu_hits(*three_stacks)),
    )


def _hutao_phase_a() -> Character:
    """Ротация 1: Q Ху Тао + Q Сахарозы.

    Phase A по sample.gz: VV_PYRO нет (Сахароза рассеивает только гидро),
    A1 не даёт +50 МС Ху Тао (рассеян не пиро); Theosis включается с 3-го
    удара фазы; после окончания E последний N2 — физический.
    """
    sources = (
        elemental("N1", "atk", NA_MV[1], "pyro", "normal", _hu_hits(
            (4, True, False, "GINPT"),
            (1, True, False, "GIP"),
            (2, True, False, "INPT"),
            (2, True, True, "GINPT"),
            (1, True, True, "GIPT"),
            (1, True, True, "INPT"),
        )),
        elemental("N2", "atk", NA_MV[2], "pyro", "normal", _hu_hits(
            (4, True, False, "GINPT"),
            (1, True, False, "GIPT"),
            (2, True, False, "INPT"),
            (2, True, True, "GINPT"),
            (1, True, True, "INPT"),
        )),
        elemental("N2 (вне E)", "atk", NA_MV[2], "physical", "normal",
                  _hu_hits((1, True, False, "GI"))),
        elemental("N3", "atk", NA_MV[3], "pyro", "normal",
                  _hu_hits((1, True, False, "GIPT"))),
        elemental("Заряженная атака (Очищение)", "atk", CHARGED_MV,
                  "pyro", "charged", _hu_hits(
                      (2, True, True, "CINPT"),
                      (6, True, True, "CGINPT"),
                  ), extra_tags=(CLEANSING,)),
        elemental("Заряженная атака", "atk", CHARGED_MV, "pyro", "charged",
                  _hu_hits(
                      (1, True, True, "GINPT"),
                      (1, True, True, "GIPT"),
                  )),
        elemental("Кровавый цветок", "atk", BLOOD_BLOSSOM_MV, "pyro",
                  "skill", _hu_hits(
                      (1, True, True, "GINPT"),
                      (1, True, True, "GIPT"),
                  )),
        elemental("Проекция священного таинства (Ху Тао)", "atk",
                  NICOLE_PROJECTION_MV, "pyro", "burst", _hu_hits(
                      (1, True, False, "GINPT"),
                      (1, True, False, "GIPT"),
                      (1, True, False, "INPT"),
                  ), extra_tags=(ARCANE_PROJECTION,)),
        elemental("Взрыв", "atk", BURST_LOW_HP_MV, "pyro", "burst",
                  _hu_hits((1, True, True, "GIPT"))),
    )
    c1 = _hutao_c1_sources(
        ((2, True, True, "INPT"), (7, True, True, "GINPT")),
        ((1, True, True, "GIPT"),),
    )
    return with_rotation(HUTAO_KIT, sources=sources,
                         constellation_sources={1: c1})


def _hutao_phase_b() -> Character:
    """Ротация 2: без Q Ху Тао и без Q Сахарозы.

    Phase B по sample.gz: VV_PYRO после рассеивания пиро; A1 и A4 работают
    до истечения окна; Theosis включается с 3-го удара фазы; последние
    N1/N2 — физические, часть Blood Blossom тикает вне поля.
    """
    sources = (
        elemental("N1", "atk", NA_MV[1], "pyro", "normal", _hu_hits(
            (4, True, False, "GINPSTV"),
            (2, True, False, "INPSTV"),
            (2, True, True, "GINPSTV"),
            (1, True, True, "GPTV"),
            (1, True, True, "INPSTV"),
        )),
        elemental("N1 (вне E)", "atk", NA_MV[1], "physical", "normal",
                  _hu_hits((1, True, False, "GTV"))),
        elemental("N2", "atk", NA_MV[2], "pyro", "normal", _hu_hits(
            (4, True, False, "GINPSTV"),
            (1, True, False, "GPTV"),
            (2, True, False, "INPSTV"),
            (2, True, True, "GINPSTV"),
            (1, True, True, "INPSTV"),
        )),
        elemental("N2 (вне E)", "atk", NA_MV[2], "physical", "normal",
                  _hu_hits((1, True, False, "GTV"))),
        elemental("N3", "atk", NA_MV[3], "pyro", "normal",
                  _hu_hits((1, True, False, "GPTV"))),
        elemental("Заряженная атака (Очищение)", "atk", CHARGED_MV,
                  "pyro", "charged", _hu_hits(
                      (2, True, True, "CINPSTV"),
                      (6, True, True, "CGINPSTV"),
                  ), extra_tags=(CLEANSING,)),
        elemental("Заряженная атака", "atk", CHARGED_MV, "pyro", "charged",
                  _hu_hits(
                      (1, True, True, "GINPSTV"),
                      (1, True, True, "GPTV"),
                  )),
        elemental("Кровавый цветок", "atk", BLOOD_BLOSSOM_MV, "pyro",
                  "skill", _hu_hits(
                      (1, False, True, ""),
                      (1, False, False, "N"),
                      (1, True, True, "GINPSTV"),
                      (1, True, True, "GTV"),
                  )),
        elemental("Проекция священного таинства (Ху Тао)", "atk",
                  NICOLE_PROJECTION_MV, "pyro", "burst", _hu_hits(
                      (1, True, False, "GINPSTV"),
                      (1, True, False, "GPTV"),
                      (1, True, False, "INPSTV"),
                  ), extra_tags=(ARCANE_PROJECTION,)),
    )
    c1 = _hutao_c1_sources(
        ((2, True, True, "INPSTV"), (7, True, True, "GINPSTV")),
        ((1, True, True, "GPTV"),),
    )
    return with_rotation(HUTAO_KIT, sources=sources,
                         constellation_sources={1: c1})


HUTAO_PHASE_A = _hutao_phase_a()
HUTAO_PHASE_B = _hutao_phase_b()


def enemy() -> Enemy:
    return Enemy(res={"pyro": 0.10, "hydro": 0.10, "anemo": 0.10},
                 def_mult=0.4875, elevation=0.0)


def hutao_build() -> Build:
    return Build(
        character=HUTAO_PHASE_A,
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
        weapon=TTDS_CATALYSATOR.at(5),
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
def hutao_phase(with_burst: bool, time_value: float):
    def patch(b: Build) -> Build:
        return replace(
            b,
            character=(HUTAO_PHASE_A if with_burst else HUTAO_PHASE_B),
            time=time_value,
        )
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
            HUTAO_NAME: hutao_phase(True, PHASE_A_TIMES[HUTAO_NAME]),
            XINGQIU_NAME: xingqiu_phase(PHASE_A_TIMES[XINGQIU_NAME]),
            "Сахароза": sucrose_phase("vv_q"),
            NICOLE_NAME: nicole_patch,
        },
        rotation=ROTATION,
    )
    phase_b = Phase(
        "Ротация 2: без Q Ху Тао и без Q Сахарозы", 1,
        builds={
            HUTAO_NAME: hutao_phase(False, PHASE_B_TIMES[HUTAO_NAME]),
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
