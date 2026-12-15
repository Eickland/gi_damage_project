"""Фабрика отрядов «Крио ГГ — звёздный проводник».

Особенности:
  * в отряде обязателен саппорт, наносящий урон SC (Одетта, Анастасия,
    Митя, Яэ) или анемо-саппорт Сахароза;
  * с Сахарозой используется отдельное комбо ``cmc_sc_dd_e_combo``;
  * если в отряде 3 крио, Одетта использует взрыв стихий (Q);
  * ротация Крио ГГ дополняется N2 до минимального времени отката
    саппортов (максимальный откат в отряде).
"""

from __future__ import annotations

from .family import TeamFamily
from .._shared.artifact_priority import unique_element_score

import math
from dataclasses import replace
from itertools import product
from typing import Dict, Sequence, Tuple

from ...core.buffs import TEAM, Buff
from ...core.engine import Config, Team
from ...core.entities import Build, Enemy
from ...core.stats import S
from ...core.utilits import merge_dicts
from ...data.artifacts import (
    AUBADE,
    DISENCHANTMENT,
    GILDED,
    HEART_OF_FORGE,
    INSTRUCTOR,
    MILLELITH,
    NOBLESSE,
    STELLAR_SET,
    VIRIDESCENT,
)
from ...data.artifacts_presets import STANDART_SUBSTAT_PRESET
from ...data.tags import NOBLE, SUCROSE_PASSIVE
from ...data.characters.anastasia import ANASTASIA_COMBO_DICT
from ...data.characters.cryo_mc import (
    CMC_COMBO_DICT,
    CMC_N2_TIME,
    CMC_SC_DD_E_TIME,
    CMC_SC_DD_TIME,
    cmc_extra_n2,
)
from ...data.characters.danika import (
    C2_ACTIVE_STACKS,
    C2_OTHER_STACKS,
    add_tags,
)
from ...data.characters.odette import (
    ODETTE_BURST_SOURCES,
    ODETTE_BURST_TIME,
    ODETTE_COMBO_DICT,
    odette_burst_buffs,
)
from ...data.characters.sucrose import SUCROSE_COMBO_DICT
from ...data.weapons import (
    ATONEMENT,
    BREEZEBORNE_BOW,
    ECHOES,
    EXAIPHANES,
    FAV_BOW,
    FAV_GREATSWORD,
    FAV_LANCE,
    FAV_SWORD,
    PROTOTYPE_AMBER,
    SILVER_LIGHT,
    TTDS_CATALYSATOR,
    WANDERING_STAR,
)
from .sandrone_dd_sc import (
    SupportSpec,
    UNIQUE_SUPPORT_SETS,
    _alyosha_build,
    _art,
    _danika_build,
    _diona_build,
    _four_piece_names,
    _mitya_build,
    _qiqi_build,
    _tag_c2,
    _vodya_build,
    _yae_build,
    yae_combo_for_time,
)

MAIN_ATK = {S.ATK_PCT: 0.466 * 2, S.CRIT_VALUE: 0.622}
MAIN_EM = {S.BASE_EM: 187.0 * 3}

SUPPORT_TIME = {
    "Одетта": 2.4,
    "Анастасия": 3.5,
    "Ци Ци": 1.5,
    "Диона": 2.3,
    "Митя": 1.5,
    "Даника": 3.25,
    "Яэ Мико": 2.4,
    "Алеша": 1.9,
    "Водяница": 1.6,
    "Сахароза": 3.5,
}

#: Минимальное время ротации по откату способностей.
SUPPORT_COOLDOWN = {
    "Одетта": 15.0,
    "Анастасия": 18.0,
    "Ци Ци": 15.0,
    "Диона": 20.5,
    "Митя": 18.0,
    "Даника": 18.0,
    "Яэ Мико": 15.0,
    "Алеша": 18.0,
    "Водяница": 18.0,
    "Сахароза": 0.0,
}

SUPPORT_ACTION = {
    "Одетта": "Одетта EE",
    "Анастасия": "Анастасия EQ",
    "Ци Ци": "Ци Ци E",
    "Диона": "Диона EQ",
    "Митя": "Митя E",
    "Даника": "Даника EQ",
    "Яэ Мико": "Яэ EEE",
    "Алеша": "Алеша EQ",
    "Водяница": "Водяница E",
    "Сахароза": "Сахароза Ed",
}

SUPPORT_SLUG = {
    "Одетта": "odette",
    "Анастасия": "anastasia",
    "Ци Ци": "qiqi",
    "Диона": "diona",
    "Митя": "mitya",
    "Даника": "danika",
    "Яэ Мико": "yae",
    "Алеша": "alyosha",
    "Водяница": "vodya",
    "Сахароза": "sucrose",
}

SUPPORT_ORDER = (
    "Одетта", "Анастасия", "Ци Ци", "Диона", "Митя", "Даника",
    "Яэ Мико", "Алеша", "Водяница", "Сахароза",
)

#: Эти саппорты наносят урон SC, Сахароза — обязательный анемо-саппорт.
REQUIRED_SC_SUPPORTS = frozenset({"Одетта", "Анастасия", "Митя", "Яэ Мико", "Сахароза"})
#: В отряде Крио ГГ-ДД должен быть хотя бы один электро-саппорт.
ELECTRO_SUPPORTS = frozenset({"Митя", "Даника", "Яэ Мико", "Алеша"})


def _odette_cmc_build(
    constellation: int = 0,
    weapon=SILVER_LIGHT,
    artifacts: Sequence = (HEART_OF_FORGE,),
    extra_buffs: Sequence[Buff] = (),
    use_burst: bool = False,
) -> Build:
    return Build(
        character=ODETTE_COMBO_DICT["odette_ssc_short_combo_cryo_mc"],
        constellation=constellation,
        weapon=weapon,
        artifacts=tuple(artifacts),
        extra_stats=merge_dicts(MAIN_ATK, STANDART_SUBSTAT_PRESET),
        extra_sources=ODETTE_BURST_SOURCES if use_burst else (),
        extra_buffs=tuple(extra_buffs) + (
            odette_burst_buffs(constellation) if use_burst else ()
        ),
        time=SUPPORT_TIME["Одетта"] + (ODETTE_BURST_TIME if use_burst else 0.0),
    )


def _anastasia_cmc_build(
    constellation: int = 0,
    weapon=BREEZEBORNE_BOW.at(1),
    artifacts: Sequence = (HEART_OF_FORGE,),
    extra_buffs: Sequence[Buff] = (),
) -> Build:
    return Build(
        character=ANASTASIA_COMBO_DICT["support_sc_short"],
        constellation=constellation,
        weapon=weapon,
        artifacts=tuple(artifacts),
        extra_stats=merge_dicts(MAIN_ATK, STANDART_SUBSTAT_PRESET),
        extra_buffs=tuple(extra_buffs),
        time=SUPPORT_TIME["Анастасия"],
    )


def _sucrose_cmc_build(
    constellation: int = 6,
    weapon=TTDS_CATALYSATOR.at(5),
    artifacts: Sequence = (VIRIDESCENT,),
    extra_buffs: Sequence[Buff] = (),
) -> Build:
    return Build(
        character=SUCROSE_COMBO_DICT["cryo_burst_combo"],
        constellation=constellation,
        weapon=weapon,
        artifacts=tuple(artifacts),
        extra_stats=merge_dicts(MAIN_EM, STANDART_SUBSTAT_PRESET),
        extra_buffs=tuple(extra_buffs),
        time=SUPPORT_TIME["Сахароза"],
    )


SUPPORT_SPECS: Dict[str, SupportSpec] = {
    "Одетта": SupportSpec(
        "Одетта", "odette", 0, SILVER_LIGHT,
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(STELLAR_SET)),
        _odette_cmc_build,
    ),
    "Анастасия": SupportSpec(
        "Анастасия", "anastasia", 0, BREEZEBORNE_BOW.at(1),
        (_art(HEART_OF_FORGE), _art(MILLELITH)),
        _anastasia_cmc_build,
    ),
    "Ци Ци": SupportSpec(
        "Ци Ци", "qiqi", 0, FAV_SWORD,
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(NOBLESSE)),
        _qiqi_build,
    ),
    "Диона": SupportSpec(
        "Диона", "diona", 6, FAV_BOW.at(5),
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(NOBLESSE)),
        _diona_build,
    ),
    "Митя": SupportSpec(
        "Митя", "mitya", 0, TTDS_CATALYSATOR,
        (
            _art(HEART_OF_FORGE),
            _art(MILLELITH),
            _art(AUBADE.at(2), GILDED.at(2)),
            _art(DISENCHANTMENT),
        ),
        _mitya_build,
    ),
    "Даника": SupportSpec(
        "Даника", "danika", 0, ATONEMENT,
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(NOBLESSE)),
        _danika_build,
    ),
    "Яэ Мико": SupportSpec(
        "Яэ Мико", "yae", 1, ECHOES.at(5),
        (_art(DISENCHANTMENT), _art(HEART_OF_FORGE), _art(MILLELITH)),
        _yae_build,
    ),
    "Алеша": SupportSpec(
        "Алеша", "alyosha", 6, FAV_LANCE,
        (_art(HEART_OF_FORGE), _art(NOBLESSE)),
        _alyosha_build,
    ),
    "Водяница": SupportSpec(
        "Водяница", "vodya", 0, TTDS_CATALYSATOR,
        (_art(MILLELITH),),
        _vodya_build,
    ),
    "Сахароза": SupportSpec(
        "Сахароза", "sucrose", 6, TTDS_CATALYSATOR.at(5),
        (_art(VIRIDESCENT), _art(INSTRUCTOR)),
        _sucrose_cmc_build,
    ),
}


def _assign_artifacts(supports: Sequence[str]) -> Dict[str, Tuple]:
    specs = [SUPPORT_SPECS[s] for s in supports]
    index = {s.name: i for i, s in enumerate(specs)}
    best: tuple | None = None
    for combo in product(*(s.artifact_options for s in specs)):
        names = [name for arts in combo for name in _four_piece_names(arts)]
        if len(names) != len(set(names)):
            continue
        if HEART_OF_FORGE.name not in names:
            continue

        support_count = sum(1 for name in names if name in UNIQUE_SUPPORT_SETS)
        heart_idx = next(
            i for i, arts in enumerate(combo)
            if HEART_OF_FORGE.name in _four_piece_names(arts)
        )
        heart_holder = specs[heart_idx].name
        if heart_holder in {"Даника", "Одетта", "Яэ Мико", "Анастасия"}:
            heart_priority = 3
        elif heart_holder == "Митя":
            heart_priority = 2
        else:
            heart_priority = 1

        odette_idx = index.get("Одетта")
        odette_stellar = (
            1 if odette_idx is None
            else int(STELLAR_SET.name in _four_piece_names(combo[odette_idx]))
        )
        mitya_idx = index.get("Митя")
        mitya_support = (
            1 if mitya_idx is None
            else int(any(name in UNIQUE_SUPPORT_SETS
                         for name in _four_piece_names(combo[mitya_idx])))
        )
        danika_idx = index.get("Даника")
        danika_heart = (
            1 if danika_idx is None
            else int(HEART_OF_FORGE.name in _four_piece_names(combo[danika_idx]))
        )

        score = (
            odette_stellar,
            support_count,
            int(heart_priority == 3),
            unique_element_score(heart_holder, ("Крио ГГ", *supports))
            if heart_priority < 3 else 0,
            heart_priority,
            mitya_support,
            danika_heart,
        )
        if best is None or score > best[0]:
            best = (score, combo)
    if best is None:
        raise ValueError(f"Не удалось раздать сеты саппортам: {supports}")
    return {spec.name: arts for spec, arts in zip(specs, best[1])}


def _rotation(supports: Sequence[str], odette_burst: bool, sucrose: bool,
              extra_n2: int) -> str:
    if not sucrose:
        parts = [
            ("Одетта EQE" if s == "Одетта" and odette_burst else SUPPORT_ACTION[s])
            for s in supports
        ]
        parts.append("Крио ГГ N2 P N2 N2 C N2 Q N2 N2")
        if extra_n2:
            parts.append(f"+ N2×{extra_n2}")
        return " / ".join(parts)

    others = [s for s in supports if s not in {"Сахароза", "Одетта"}]
    parts = [SUPPORT_ACTION[s] for s in others]
    parts += ["Крио ГГ E N2", "Сахароза Ed"]
    if "Одетта" in supports:
        parts.append("Одетта EQE" if odette_burst else "Одетта EE")
    parts += ["Сахароза N1E(Q)", "Крио ГГ N2 C Q N2"]
    if extra_n2:
        parts.append(f"+ N2×{extra_n2}")
    return " / ".join(parts)


def enemy() -> Enemy:
    return Enemy(
        res={"anemo": 0.10, "cryo": 0.10, "electro": 0.10},
        def_mult=0.4875,
        elevation=0.0,
    )


def module_for(supports: Sequence[str]) -> dict:
    supports = tuple(supports)
    if len(supports) != 3 or len(set(supports)) != 3:
        raise ValueError(f"Нужны три разных саппорта, а не {supports!r}")
    unknown = [s for s in supports if s not in SUPPORT_SPECS]
    if unknown:
        raise ValueError(f"Неизвестные саппорты: {unknown!r}")
    if "Крио ГГ" in supports:
        raise ValueError("Крио ГГ — ДД, а не саппорт")
    if not (set(supports) & REQUIRED_SC_SUPPORTS):
        raise ValueError("Нужен SC-саппорт (Одетта/Анастасия/Митя/Яэ) или Сахароза")
    if not (set(supports) & ELECTRO_SUPPORTS):
        raise ValueError("В отряде Крио ГГ-ДД нужен хотя бы один электро-саппорт")

    specs = [SUPPORT_SPECS[s] for s in supports]
    artifacts = _assign_artifacts(supports)
    cryo_count = 1 + sum(1 for s in supports if s in {"Одетта", "Анастасия", "Ци Ци", "Диона"})
    odette_burst = "Одетта" in supports and cryo_count >= 3
    has_sucrose = "Сахароза" in supports
    if has_sucrose and cryo_count < 2:
        raise ValueError("С Сахарозой нужен ещё один крио-персонаж, кроме Крио ГГ")

    support_times = {
        s: SUPPORT_TIME[s] + (ODETTE_BURST_TIME if s == "Одетта" and odette_burst else 0.0)
        for s in supports
    }
    base_time = CMC_SC_DD_E_TIME if has_sucrose else CMC_SC_DD_TIME
    base_combo = "cmc_sc_dd_e_combo" if has_sucrose else "cmc_sc_dd_combo"
    target = max((SUPPORT_COOLDOWN[s] for s in supports), default=0.0)
    before = base_time + sum(support_times.values())
    extra_n2 = (
        max(0, math.ceil((target - before) / CMC_N2_TIME - 1e-9))
        if before < target else 0
    )
    cmc_time = base_time + extra_n2 * CMC_N2_TIME
    cmc_char = cmc_extra_n2(CMC_COMBO_DICT[base_combo], extra_n2)
    rotation_time = cmc_time + sum(support_times.values())
    yae_combo = (
        yae_combo_for_time(rotation_time) if "Яэ Мико" in supports else None
    )

    weapons = {s.name: s.default_weapon for s in specs}
    if "Митя" in supports and (has_sucrose or "Водяница" in supports):
        weapons["Митя"] = WANDERING_STAR.at(1)
    if "Водяница" in supports and has_sucrose:
        weapons["Водяница"] = PROTOTYPE_AMBER.at(5)
    if "Даника" in supports:
        electro_support = [s for s in supports if s in {"Митя", "Яэ Мико", "Алеша"}]
        if not electro_support:
            weapons["Даника"] = FAV_GREATSWORD

    electro_count = sum(1 for s in supports if s in {"Митя", "Даника", "Яэ Мико", "Алеша"})
    resonance = 0.15 if electro_count >= 2 else 0.30
    team_buffs = (
        Buff(
            S.CRIT_VALUE, resonance, target=TEAM,
            source=(
                "Крио резонанс: +15% крит. шанса (0.30 крит-вэлью)"
                if resonance == 0.30 else
                "Крио резонанс (ослаблен ×0.5: 2 электро): +7.5% крит. шанса "
                "(0.15 крит-вэлью)"
            ),
        ),
    )

    def _support_build(spec: SupportSpec, constellation: int, weapon,
                       artifact_sets, extra_buffs: Sequence[Buff] = ()) -> Build:
        if spec.name == "Одетта":
            out = _odette_cmc_build(
                constellation, weapon, artifact_sets, extra_buffs,
                use_burst=odette_burst,
            )
        elif spec.name == "Сахароза":
            out = _sucrose_cmc_build(constellation, weapon, artifact_sets, extra_buffs)
        elif spec.name == "Яэ Мико":
            out = _yae_build(constellation, weapon, artifact_sets, extra_buffs,
                             combo=yae_combo)
        else:
            out = spec.builder(constellation, weapon, artifact_sets, extra_buffs)
        if spec.name == "Митя":
            out = replace(out, time=SUPPORT_TIME["Митя"])
        if spec.name == "Водяница":
            out = replace(out, time=SUPPORT_TIME["Водяница"])
        return _tag_c2(out, C2_OTHER_STACKS)

    def _cmc_build(
        constellation: int = 6,
        weapon=EXAIPHANES.at(5),
        artifacts: Sequence = (DISENCHANTMENT,),
        extra_buffs: Sequence[Buff] = (),
    ) -> Build:
        return Build(
            character=cmc_char,
            constellation=constellation,
            weapon=weapon,
            artifacts=tuple(artifacts),
            extra_stats=merge_dicts(MAIN_ATK, STANDART_SUBSTAT_PRESET),
            extra_buffs=tuple(extra_buffs),
            time=cmc_time,
        )

    def team_name() -> str:
        parts = ["C6R5 Крио ГГ"]
        for spec in specs:
            w = weapons[spec.name]
            parts.append(f"C{spec.default_constellation}R{w.refinement} {spec.name}")
        return ", ".join(parts)

    base_name = team_name()
    rotation_text = _rotation(supports, odette_burst, has_sucrose, extra_n2)

    def make_team(name: str = "") -> Team:
        team_label = name or base_name
        builds = [_cmc_build()]
        for spec in specs:
            builds.append(_support_build(
                spec,
                spec.default_constellation,
                weapons[spec.name],
                artifacts[spec.name],
            ))
        return Team(
            name=team_label,
            builds=builds,
            enemy=enemy(),
            buffs=team_buffs,
            rotation=rotation_text,
            config=Config(),
            dd="Крио ГГ",
        )

    def all_teams() -> Dict[str, Team]:
        return {base_name: make_team(base_name)}

    times = {"Крио ГГ": cmc_time,
             **{s: support_times[s] for s in supports}}

    generated = {
        "SUPPORTS": supports,
        "SLUG": "_".join(SUPPORT_SLUG[s] for s in supports),
        "TIMES": times,
        "ROTATION": rotation_text,
        "TEAM_BUFFS": team_buffs,
        "VARIANTS": ({},),
        "BASE_NAME": base_name,
        "team_name": team_name,
        "make_team": make_team,
        "all_teams": all_teams,
        "enemy": enemy,
        "cryo_mc_build": _cmc_build,
    }
    for spec in specs:
        def _build(
            constellation: int = spec.default_constellation,
            weapon=weapons[spec.name],
            artifacts=artifacts[spec.name],
            extra_buffs: Sequence[Buff] = (),
            _spec=spec,
        ) -> Build:
            return _support_build(_spec, constellation, weapon, artifacts, extra_buffs)

        _build.__name__ = f"{spec.key}_build"
        _build.__qualname__ = _build.__name__
        generated[_build.__name__] = _build

    return generated


def make_module(supports: Sequence[str]) -> dict:
    return module_for(supports)


# --- семейство для scripts.generate_teams --------------------------------- #
FAMILY_CRYO = ("Одетта", "Анастасия", "Ци Ци", "Диона")
FAMILY_ELECTRO = ("Митя", "Даника", "Яэ Мико", "Алеша")
FAMILY_POOL = FAMILY_CRYO + FAMILY_ELECTRO + ("Водяница", "Сахароза")


def _family_allowed(supports: frozenset[str]) -> bool:
    return (
        bool(supports & REQUIRED_SC_SUPPORTS)
        and bool(supports & ELECTRO_SUPPORTS)
        and not (
            "Сахароза" in supports
            and not (supports & frozenset(FAMILY_CRYO))
        )
    )


FAMILY = TeamFamily(
    key="cryo_mc_dd_sc",
    title="Крио ГГ (ДД, SC)",
    prefix="cryo_mc_dd_",
    pool=FAMILY_POOL,
    support_order=SUPPORT_ORDER,
    support_slug=SUPPORT_SLUG,
    allowed=_family_allowed,
)
