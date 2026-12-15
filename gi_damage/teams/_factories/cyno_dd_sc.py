"""Фабрика отрядов «Сайно — звёздный проводник».

Сайно — электро-ДД, комбо ``sc_combo``. В отряде нужен крио-саппорт
и второй электро-саппорт. Пул саппортов:
Одетта, Анастасия, Ци Ци, Диона, Митя, Даника, Яэ, Алеша, Валера.

Особенности:
  * в комбо Сайно нет TTDS — Митя играет со «Скитающейся звездой»;
  * Одетта использует ``odette_ssc_combo_cyno``;
  * Сердце горна обязательно, саппорт-сеты не повторяются.
"""

from __future__ import annotations

from .family import TeamFamily
from .._shared.artifact_priority import unique_element_score

from dataclasses import replace
from itertools import product
from typing import Dict, Mapping, Sequence, Tuple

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
    MILLELITH,
    NOBLESSE,
    STELLAR_SET,
)
from ...data.artifacts_presets import HIGH_SUBSTAT_PRESET, STANDART_SUBSTAT_PRESET
from ...data.tags import NOBLE
from ...data.characters.cyno import (
    CYNO_COMBO_DICT,
    CYNO_SC_TIME,
    cyno_main_stats,
)
from ...data.characters.danika import (
    C2_ACTIVE_STACKS,
    C2_OTHER_STACKS,
    add_tags,
)
from ...data.characters.odette import ODETTE_COMBO_DICT
from ...data.characters.valera import VALERA_COMBO_DICT
from ...data.weapons import (
    ATONEMENT,
    BREEZEBORNE_BOW,
    DEATHMATCH,
    ECHOES,
    FAV_BOW,
    FAV_LANCE,
    FAV_SWORD,
    FINALE,
    SILVER_LIGHT,
    WANDERING_STAR,
)
from .sandrone_dd_sc import (
    SupportSpec,
    UNIQUE_SUPPORT_SETS,
    _alyosha_build,
    _anastasia_build,
    _art,
    _danika_build,
    _diona_build,
    _four_piece_names,
    _mitya_build,
    _odette_build,
    _qiqi_build,
    _tag_c2,
    _yae_build,
    yae_combo_for_time,
)

SUPPORT_TIME = {
    "Одетта": 2.4,
    "Анастасия": 3.5,
    "Ци Ци": 1.5,
    "Диона": 2.3,
    "Митя": 1.5,
    "Даника": 3.25,
    "Яэ Мико": 2.4,
    "Алеша": 1.9,
    "Валера": 3.5,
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
    "Валера": "Валера EQ CA",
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
    "Валера": "valera",
}

SUPPORT_ORDER = (
    "Одетта", "Анастасия", "Ци Ци", "Диона",
    "Митя", "Даника", "Яэ Мико", "Алеша", "Валера",
)


def _valera_build(
    constellation: int = 6,
    weapon=FINALE.at(5),
    artifacts: Sequence = (NOBLESSE,),
    extra_buffs: Sequence[Buff] = (),
) -> Build:
    return Build(
        character=VALERA_COMBO_DICT["support_eq_ca"],
        constellation=constellation,
        weapon=weapon,
        artifacts=tuple(artifacts),
        extra_stats=merge_dicts({S.ATK_PCT: 0.466 * 3}, STANDART_SUBSTAT_PRESET),
        extra_buffs=tuple(extra_buffs),
        time=SUPPORT_TIME["Валера"],
    )


SUPPORT_SPECS: Dict[str, SupportSpec] = {
    "Одетта": SupportSpec(
        "Одетта", "odette", 0, SILVER_LIGHT,
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(STELLAR_SET)),
        _odette_build,
    ),
    "Анастасия": SupportSpec(
        "Анастасия", "anastasia", 0, BREEZEBORNE_BOW.at(1),
        (_art(HEART_OF_FORGE), _art(MILLELITH)),
        _anastasia_build,
    ),
    "Ци Ци": SupportSpec(
        "Ци Ци", "qiqi", 0, FAV_SWORD,
        (_art(HEART_OF_FORGE), _art(MILLELITH)),
        _qiqi_build,
    ),
    "Диона": SupportSpec(
        "Диона", "diona", 6, FAV_BOW.at(5),
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(NOBLESSE)),
        _diona_build,
    ),
    "Митя": SupportSpec(
        "Митя", "mitya", 0, WANDERING_STAR.at(1),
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
    "Валера": SupportSpec(
        "Валера", "valera", 6, FINALE.at(5),
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(NOBLESSE)),
        _valera_build,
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
            unique_element_score(heart_holder, ("Сайно", *supports))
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


def _rotation_order(supports: Sequence[str]) -> list[str]:
    return list(supports)


def rotation_for(supports: Sequence[str]) -> str:
    return " / ".join(
        [SUPPORT_ACTION[s] for s in supports]
        + ["Сайно QE (N2 CA N4 E)×3"]
    )


def enemy() -> Enemy:
    return Enemy(
        res={"anemo": 0.10, "cryo": 0.10, "electro": 0.10},
        def_mult=0.4875,
        elevation=0.0,
    )


def _cyno_build(
    constellation: int = 1,
    weapon=DEATHMATCH.at(1),
    artifacts: Sequence = (DISENCHANTMENT,),
    extra_buffs: Sequence[Buff] = (),
) -> Build:
    return Build(
        character=CYNO_COMBO_DICT["sc_combo"],
        constellation=constellation,
        weapon=weapon,
        artifacts=tuple(artifacts),
        extra_stats=merge_dicts(cyno_main_stats(weapon), HIGH_SUBSTAT_PRESET),
        extra_buffs=tuple(extra_buffs),
        time=CYNO_SC_TIME,
    )


def _post(build: Build, noble: bool) -> Build:
    if noble:
        build = add_tags(build, NOBLE)
    return build


def module_for(supports: Sequence[str]) -> dict:
    supports = tuple(supports)
    if len(supports) != 3 or len(set(supports)) != 3:
        raise ValueError(f"Нужны три разных саппорта, а не {supports!r}")
    unknown = [s for s in supports if s not in SUPPORT_SPECS]
    if unknown:
        raise ValueError(f"Неизвестные саппорты: {unknown!r}")
    if "Сайно" in supports:
        raise ValueError("Сайно — ДД, а не саппорт")

    specs = [SUPPORT_SPECS[s] for s in supports]
    artifacts = _assign_artifacts(supports)
    has_noble = any(
        NOBLESSE.name in _four_piece_names(arts) for arts in artifacts.values()
    )
    total_time = CYNO_SC_TIME + sum(SUPPORT_TIME[s] for s in supports)
    yae_combo = yae_combo_for_time(total_time) if "Яэ Мико" in supports else None

    electro_count = 1 + sum(
        1 for s in supports if s in {"Митя", "Даника", "Яэ Мико", "Алеша", "Валера"}
    )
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

    weapons = {s.name: s.default_weapon for s in specs}
    cryo_supports = {"Одетта", "Анастасия", "Ци Ци", "Диона"}
    if "Анастасия" in supports and sum(
        1 for s in supports if s in cryo_supports
    ) == 1:
        # Анастасия — единственный крио в отряде.
        weapons["Анастасия"] = FAV_BOW.at(5)
    if "Митя" in supports:
        # В sc_combo Сайно нет тегов TTDS, поэтому Митя без Эпоса.
        weapons["Митя"] = WANDERING_STAR.at(1)

    def _support_build(spec: SupportSpec, constellation: int, weapon,
                       artifact_sets, extra_buffs: Sequence[Buff] = ()) -> Build:
        if spec.name == "Яэ Мико":
            out = _yae_build(constellation, weapon, artifact_sets, extra_buffs,
                             combo=yae_combo)
        else:
            out = spec.builder(constellation, weapon, artifact_sets, extra_buffs)
        if spec.name == "Одетта":
            out = replace(out, character=ODETTE_COMBO_DICT["odette_ssc_combo_cyno"])
        if spec.name == "Митя":
            out = replace(out, time=SUPPORT_TIME["Митя"])
        out = _post(out, noble=has_noble)
        return _tag_c2(out, C2_OTHER_STACKS)

    def team_name() -> str:
        parts = ["C1R1 Сайно"]
        for spec in specs:
            w = weapons[spec.name]
            parts.append(f"C{spec.default_constellation}R{w.refinement} {spec.name}")
        return ", ".join(parts)

    base_name = team_name()
    rotation_text = rotation_for(supports)

    def make_team(name: str = "") -> Team:
        team_label = name or base_name
        builds = [_cyno_build()]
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
            dd="Сайно",
        )

    def all_teams() -> Dict[str, Team]:
        return {base_name: make_team(base_name)}

    times = {"Сайно": CYNO_SC_TIME,
             **{s: SUPPORT_TIME[s] for s in supports}}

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
        "cyno_build": _cyno_build,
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
FAMILY_ELECTRO = ("Митя", "Даника", "Яэ Мико", "Алеша", "Валера")
FAMILY_POOL = FAMILY_CRYO + FAMILY_ELECTRO


def _family_allowed(supports: frozenset[str]) -> bool:
    return (
        bool(supports & frozenset(FAMILY_CRYO))
        and bool(supports & frozenset(FAMILY_ELECTRO))
    )


FAMILY = TeamFamily(
    key="cyno_dd_sc",
    title="Сайно (ДД, SC)",
    prefix="cyno_dd_",
    pool=FAMILY_POOL,
    support_order=SUPPORT_ORDER,
    support_slug=SUPPORT_SLUG,
    allowed=_family_allowed,
)
