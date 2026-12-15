"""Фабрика отрядов «Ризли — звёздный проводник».

Ограничения Ризли:
  * в отряде нет Алеши, Ци Ци, Дионы и Водяницы;
  * основной ДД — Ризли, комбо ``sc_4n5ca_n3``;
  * нужен второй крио-саппорт и электро-саппорт;
  * Сердце горна обязательно, саппорт-сеты не повторяются.

Сахароза в этих отрядах работает через теги ``instructor`` и
``sucrose_passive``, которые уже размечены в ``sc_4n5ca_n3``.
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
    INSTRUCTOR,
    MILLELITH,
    NOBLESSE,
    STELLAR_SET,
    VIRIDESCENT,
)
from ...data.artifacts_presets import STANDART_SUBSTAT_PRESET
from ...data.tags import NOBLE, SUCROSE_PASSIVE
from ...data.characters.danika import (
    C2_ACTIVE_STACKS,
    C2_OTHER_STACKS,
    add_tags,
)
from ...data.characters.wriothesley import WRIO_4N5CA_N3_TIME, WRIO_COMBO_DICT
from ...data.weapons import (
    ATONEMENT,
    BREEZEBORNE_BOW,
    ECHOES,
    FAV_GREATSWORD,
    SILVER_LIGHT,
    TTDS_CATALYSATOR,
    WANDERER_SONG_CRYO,
    WANDERING_STAR,
)
from .sandrone_dd_sc import (
    SupportSpec,
    UNIQUE_SUPPORT_SETS,
    _anastasia_build,
    _art,
    _danika_build,
    _four_piece_names,
    _mitya_build,
    _odette_build,
    _sucrose_build,
    _tag_c2,
    _yae_build,
    yae_combo_for_time,
)

MAIN_ATK = {S.ATK_PCT: 0.466 * 2, S.CRIT_VALUE: 0.622}

SUPPORT_TIME = {
    "Одетта": 2.4,
    "Анастасия": 3.5,
    "Митя": 1.2,
    "Даника": 3.25,
    "Сахароза": 1.5,
    "Яэ Мико": 2.4,
}

SUPPORT_ACTION = {
    "Одетта": "Одетта EE",
    "Анастасия": "Анастасия EQ",
    "Митя": "Митя E",
    "Даника": "Даника EQ",
    "Сахароза": "Сахароза EQ",
    "Яэ Мико": "Яэ EEE",
}

SUPPORT_SLUG = {
    "Одетта": "odette",
    "Анастасия": "anastasia",
    "Митя": "mitya",
    "Даника": "danika",
    "Сахароза": "sucrose",
    "Яэ Мико": "yae",
}

SUPPORT_ORDER = ("Одетта", "Анастасия", "Митя", "Даника", "Сахароза", "Яэ Мико")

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
    "Сахароза": SupportSpec(
        "Сахароза", "sucrose", 6, TTDS_CATALYSATOR,
        (_art(VIRIDESCENT), _art(INSTRUCTOR)),
        _sucrose_build,
    ),
    "Яэ Мико": SupportSpec(
        "Яэ Мико", "yae", 1, ECHOES.at(5),
        (_art(DISENCHANTMENT), _art(HEART_OF_FORGE), _art(MILLELITH)),
        _yae_build,
    ),
}


def _assign_artifacts(supports: Sequence[str]) -> Dict[str, Tuple]:
    """Сеты по приоритетам: Сердце обязательно, саппорт-сеты уникальны."""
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
            unique_element_score(heart_holder, ("Ризли", *supports))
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


TTDS_NAMES = {TTDS_CATALYSATOR.name}


def _rotation_order(supports: Sequence[str], weapons: Mapping[str, object]) -> list[str]:
    ttds = [s for s in supports if weapons[s].name in TTDS_NAMES]
    sucrose = [s for s in supports if s == "Сахароза" and s not in ttds]
    rest = [s for s in supports if s not in ttds and s != "Сахароза"]
    return rest + sucrose + ttds


def rotation_for(supports: Sequence[str], weapons: Mapping[str, object]) -> str:
    ordered = _rotation_order(supports, weapons)
    return " / ".join(
        [SUPPORT_ACTION[s] for s in ordered] + ["Ризли 4×(N5 CA) N3"]
    )


def enemy() -> Enemy:
    return Enemy(
        res={"anemo": 0.10, "cryo": 0.10, "electro": 0.10},
        def_mult=0.4875,
        elevation=0.0,
    )


def _post(build: Build, noble: bool, sucrose: bool) -> Build:
    if noble:
        build = add_tags(build, NOBLE)
    if sucrose:
        build = add_tags(build, SUCROSE_PASSIVE)
    return build


def _wrio_build(
    constellation: int = 1,
    weapon=WANDERER_SONG_CRYO.at(5),
    artifacts: Sequence = (STELLAR_SET,),
    extra_buffs: Sequence[Buff] = (),
) -> Build:
    build = Build(
        character=WRIO_COMBO_DICT["sc_4n5ca_n3"],
        constellation=constellation,
        weapon=weapon,
        artifacts=tuple(artifacts),
        extra_stats=merge_dicts(MAIN_ATK, STANDART_SUBSTAT_PRESET),
        extra_buffs=tuple(extra_buffs),
        time=WRIO_4N5CA_N3_TIME,
    )
    return _tag_c2(build, C2_ACTIVE_STACKS)


def module_for(supports: Sequence[str]) -> dict:
    """Сгенерировать атрибуты ``builds.py`` для тройки саппортов."""
    supports = tuple(supports)
    if len(supports) != 3 or len(set(supports)) != 3:
        raise ValueError(f"Нужны три разных саппорта, а не {supports!r}")
    unknown = [s for s in supports if s not in SUPPORT_SPECS]
    if unknown:
        raise ValueError(f"Неизвестные саппорты: {unknown!r}")
    if any(s in {"Алеша", "Ци Ци", "Диона", "Водяница"} for s in supports):
        raise ValueError("Ризли не играет с Алешей, Ци Ци, Дионой и Водяницей")
    if "Ризли" in supports:
        raise ValueError("Ризли — ДД, а не саппорт")

    specs = [SUPPORT_SPECS[s] for s in supports]
    artifacts = _assign_artifacts(supports)
    has_sucrose = "Сахароза" in supports
    has_noble = any(
        NOBLESSE.name in _four_piece_names(arts) for arts in artifacts.values()
    )

    total_time = WRIO_4N5CA_N3_TIME + sum(SUPPORT_TIME[s] for s in supports)
    yae_combo = yae_combo_for_time(total_time) if "Яэ Мико" in supports else None

    weapons = {s.name: s.default_weapon for s in specs}
    if "Митя" in supports:
        # Сахароза забирает Эпос себе, Митя переходит на Скитающуюся звезду.
        weapons["Митя"] = (
            WANDERING_STAR.at(1) if has_sucrose else TTDS_CATALYSATOR
        )
    if has_sucrose:
        weapons["Сахароза"] = TTDS_CATALYSATOR

    electro_count = sum(1 for s in supports if s in {"Митя", "Даника", "Яэ Мико"})
    if "Даника" in supports and electro_count == 1:
        weapons["Даника"] = FAV_GREATSWORD

    resonance = 0.15 if electro_count >= 2 else 0.30
    team_buffs = (
        Buff(
            S.CRIT_VALUE, resonance, target=TEAM,
            source=(
                "Крио резонанс: +15% крит. шанса (0.30 крит-вэлью)"
                if resonance == 0.30 else
                "Крио резонанс: +15% крит. шанса (0.15 крит-вэлью)"
            ),
        ),
    )

    def _support_build(spec: SupportSpec, constellation: int, weapon,
                       artifact_sets, extra_buffs: Sequence[Buff] = ()) -> Build:
        if spec.name == "Яэ Мико":
            out = _yae_build(constellation, weapon, artifact_sets, extra_buffs,
                             combo=yae_combo)
        else:
            out = spec.builder(constellation, weapon, artifact_sets, extra_buffs)
        if spec.name == "Митя":
            out = replace(out, time=SUPPORT_TIME["Митя"])
        if spec.name == "Сахароза":
            out = replace(out, time=SUPPORT_TIME["Сахароза"])
        out = _post(out, noble=has_noble, sucrose=has_sucrose)
        return _tag_c2(out, C2_OTHER_STACKS)

    def team_name() -> str:
        parts = ["C1R5 Ризли"]
        for spec in specs:
            w = weapons[spec.name]
            parts.append(f"C{spec.default_constellation}R{w.refinement} {spec.name}")
        return ", ".join(parts)

    base_name = team_name()
    rotation_text = rotation_for(supports, weapons)

    def make_team(name: str = "") -> Team:
        team_label = name or base_name
        builds = [_wrio_build()]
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
            dd="Ризли",
        )

    def all_teams() -> Dict[str, Team]:
        return {base_name: make_team(base_name)}

    times = {"Ризли": WRIO_4N5CA_N3_TIME,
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
        "wriothesley_build": _wrio_build,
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
FAMILY_CRYO = ("Одетта", "Анастасия")
FAMILY_ELECTRO = ("Митя", "Даника", "Яэ Мико")
FAMILY_POOL = FAMILY_CRYO + FAMILY_ELECTRO + ("Сахароза",)


def _family_allowed(supports: frozenset[str]) -> bool:
    return (
        bool(supports & frozenset(FAMILY_CRYO))
        and bool(supports & frozenset(FAMILY_ELECTRO))
    )


FAMILY = TeamFamily(
    key="wriothesley_dd_sc",
    title="Ризли (ДД, SC)",
    prefix="wriothesley_dd_",
    pool=FAMILY_POOL,
    support_order=SUPPORT_ORDER,
    support_slug=SUPPORT_SLUG,
    allowed=_family_allowed,
)
