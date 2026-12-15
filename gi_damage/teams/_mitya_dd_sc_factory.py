"""Фабрика отрядов «Митя-ДД».

Митя — электро-ДД в режиме перегрузки. Пул саппортов:
Одетта, Анастасия, Даника, Яэ, Валера, Сахароза.

Нужен крио-саппорт и электро-саппорт. С Сахарозой используется
``dd_overload_sucrose`` и отдельная ротация с двумя выходами Сахарозы;
без неё — ``dd_overload``.
"""

from __future__ import annotations

from ._family import TeamFamily
from ._shared.artifact_priority import unique_element_score

from dataclasses import replace
from itertools import product
from typing import Dict, Sequence, Tuple

from ..core.buffs import TEAM, Buff
from ..core.engine import Config, Team
from ..core.entities import Build, Enemy
from ..core.stats import S
from ..core.utilits import merge_dicts
from ..data.artifacts import (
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
from ..data.artifacts_presets import STANDART_SUBSTAT_PRESET_EM_SCALE
from ..data.tags import NOBLE, SUCROSE_PASSIVE
from ..data.characters.danika import (
    C2_ACTIVE_STACKS,
    C2_OTHER_STACKS,
    add_tags,
)
from ..data.characters.mitya import DD_TIME, MITYA_COMBO_DICT
from ..data.weapons import (
    ATONEMENT,
    BREEZEBORNE_BOW,
    ECHOES,
    FAV_BOW,
    FINALE,
    SACFRAG,
    SILVER_LIGHT,
    SPINDLELUTE,
)
from ._sandrone_dd_sc_factory import (
    SupportSpec,
    UNIQUE_SUPPORT_SETS,
    _anastasia_build,
    _art,
    _danika_build,
    _four_piece_names,
    _odette_build,
    _sucrose_build,
    _tag_c2,
    _yae_build,
    yae_combo_for_time,
)
from ._cyno_dd_sc_factory import _valera_build

MAIN_EM = {S.BASE_EM: 187.0 * 2, S.CRIT_VALUE: 0.622}

SUPPORT_TIME = {
    "Одетта": 2.4,
    "Анастасия": 3.5,
    "Даника": 3.25,
    "Яэ Мико": 2.4,
    "Валера": 3.5,
    "Сахароза": 2.4,
}

SUPPORT_ACTION = {
    "Одетта": "Одетта EE",
    "Анастасия": "Анастасия EQ",
    "Даника": "Даника EQ",
    "Яэ Мико": "Яэ EEE",
    "Валера": "Валера Q E CA",
    "Сахароза": "Сахароза EdQ",
}

SUPPORT_SLUG = {
    "Одетта": "odette",
    "Анастасия": "anastasia",
    "Даника": "danika",
    "Яэ Мико": "yae",
    "Валера": "valera",
    "Сахароза": "sucrose",
}

SUPPORT_ORDER = ("Одетта", "Анастасия", "Даника", "Яэ Мико", "Валера", "Сахароза")

#: Исключение: у этой ротации 17.4 с, но состав оставляем как есть.
SHORT_ROTATION_EXCEPTION = frozenset({"Одетта", "Яэ Мико", "Сахароза"})

#: Отдельные длительности Мити: у Одетты/Яэ/Сахарозы ротация 18.0 с —
#: ровно под откат способностей Мити.
MITYA_TIME_OVERRIDES = {
    frozenset({"Одетта", "Яэ Мико", "Сахароза"}): 10.8,
}


def yae_combo_for_team(supports: Sequence[str], seconds: float) -> str:
    """Для Мити — отдельные long/short-комбо; <18 с — wrio-комбо."""
    if seconds < 18.0:
        return "yae_sc_wrio_combo"
    if seconds < 21.0:
        return "yae_sc_short_combo_mitya"
    return "yae_sc_long_combo_mitya"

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
    "Валера": SupportSpec(
        "Валера", "valera", 6, FINALE.at(5),
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(NOBLESSE)),
        _valera_build,
    ),
    "Сахароза": SupportSpec(
        "Сахароза", "sucrose", 6, SACFRAG.at(5),
        (_art(VIRIDESCENT), _art(INSTRUCTOR)),
        _sucrose_build,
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
        else:
            heart_priority = 1

        odette_idx = index.get("Одетта")
        odette_stellar = (
            1 if odette_idx is None
            else int(STELLAR_SET.name in _four_piece_names(combo[odette_idx]))
        )
        danika_idx = index.get("Даника")
        danika_heart = (
            1 if danika_idx is None
            else int(HEART_OF_FORGE.name in _four_piece_names(combo[danika_idx]))
        )

        score = (
            odette_stellar, support_count, int(heart_priority == 3),
            unique_element_score(heart_holder, ("Митя", *supports))
            if heart_priority < 3 else 0,
            heart_priority, danika_heart,
        )
        if best is None or score > best[0]:
            best = (score, combo)
    if best is None:
        raise ValueError(f"Не удалось раздать сеты саппортам: {supports}")
    return {spec.name: arts for spec, arts in zip(specs, best[1])}


def _mitya_build(
    constellation: int = 0,
    weapon=SPINDLELUTE,
    artifacts: Sequence = (AUBADE.at(2), GILDED.at(2)),
    extra_buffs: Sequence[Buff] = (),
    with_sucrose: bool = False,
    time: float = DD_TIME,
) -> Build:
    return Build(
        character=MITYA_COMBO_DICT[
            "dd_overload_sucrose" if with_sucrose else "dd_overload"
        ],
        constellation=constellation,
        weapon=weapon,
        artifacts=tuple(artifacts),
        extra_stats=merge_dicts(MAIN_EM, STANDART_SUBSTAT_PRESET_EM_SCALE),
        extra_buffs=tuple(extra_buffs),
        time=time,
    )


def _mitya_sucrose_rotation(supports: Sequence[str]) -> str:
    others = [s for s in supports if s != "Сахароза"]
    parts = [SUPPORT_ACTION[s] for s in others]
    parts += [
        "Сахароза EdQ",
        "Митя hE CA Q",
        "Сахароза Ed",
        "Митя CA CA",
    ]
    return " / ".join(parts)


def _rotation(supports: Sequence[str]) -> str:
    return " / ".join(
        [SUPPORT_ACTION[s] for s in supports] + ["Митя hE CA Q CA CA"]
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


def module_for(supports: Sequence[str]) -> dict:
    supports = tuple(supports)
    if len(supports) != 3 or len(set(supports)) != 3:
        raise ValueError(f"Нужны три разных саппорта, а не {supports!r}")
    unknown = [s for s in supports if s not in SUPPORT_SPECS]
    if unknown:
        raise ValueError(f"Неизвестные саппорты: {unknown!r}")
    if "Митя" in supports:
        raise ValueError("Митя — ДД, а не саппорт")

    specs = [SUPPORT_SPECS[s] for s in supports]
    artifacts = _assign_artifacts(supports)
    has_sucrose = "Сахароза" in supports
    has_noble = any(
        NOBLESSE.name in _four_piece_names(arts) for arts in artifacts.values()
    )

    mitya_time = MITYA_TIME_OVERRIDES.get(frozenset(supports), DD_TIME)
    total_time = mitya_time + sum(SUPPORT_TIME[s] for s in supports)
    yae_combo = (
        yae_combo_for_team(supports, total_time) if "Яэ Мико" in supports else None
    )

    electro_count = 1 + sum(
        1 for s in supports if s in {"Даника", "Яэ Мико", "Валера"}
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
    cryo_supports = {"Одетта", "Анастасия"}
    if "Анастасия" in supports and sum(
        1 for s in supports if s in cryo_supports
    ) == 1:
        # Анастасия — единственный крио в отряде.
        weapons["Анастасия"] = FAV_BOW.at(5)

    def _support_build(spec: SupportSpec, constellation: int, weapon,
                       artifact_sets, extra_buffs: Sequence[Buff] = ()) -> Build:
        if spec.name == "Яэ Мико":
            out = _yae_build(constellation, weapon, artifact_sets, extra_buffs,
                             combo=yae_combo)
        else:
            out = spec.builder(constellation, weapon, artifact_sets, extra_buffs)
        if spec.name == "Сахароза":
            out = replace(out, time=SUPPORT_TIME["Сахароза"])
        out = _post(out, noble=has_noble, sucrose=has_sucrose)
        return _tag_c2(out, C2_OTHER_STACKS)

    def team_name() -> str:
        parts = ["C0R5 Митя"]
        for spec in specs:
            w = weapons[spec.name]
            parts.append(f"C{spec.default_constellation}R{w.refinement} {spec.name}")
        return ", ".join(parts)

    base_name = team_name()
    rotation_text = (
        _mitya_sucrose_rotation(supports) if has_sucrose else _rotation(supports)
    )

    def make_team(name: str = "") -> Team:
        team_label = name or base_name
        builds = [_mitya_build(with_sucrose=has_sucrose, time=mitya_time)]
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
            dd="Митя",
        )

    def all_teams() -> Dict[str, Team]:
        return {base_name: make_team(base_name)}

    def mitya_build(
        constellation: int = 0,
        weapon=SPINDLELUTE,
        artifacts: Sequence = (AUBADE.at(2), GILDED.at(2)),
        extra_buffs: Sequence[Buff] = (),
    ) -> Build:
        return _mitya_build(
            constellation, weapon, artifacts, extra_buffs,
            with_sucrose=has_sucrose, time=mitya_time,
        )

    times = {"Митя": mitya_time,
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
        "mitya_build": mitya_build,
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
FAMILY_ELECTRO = ("Даника", "Яэ Мико", "Валера")
FAMILY_POOL = FAMILY_CRYO + FAMILY_ELECTRO + ("Сахароза",)


def _family_allowed(supports: frozenset[str]) -> bool:
    return (
        bool(supports & frozenset(FAMILY_CRYO))
        and bool(supports & frozenset(FAMILY_ELECTRO))
        and not (
            "Яэ Мико" in supports
            and supports != SHORT_ROTATION_EXCEPTION
            and DD_TIME + sum(SUPPORT_TIME[x] for x in supports) < 18
        )
    )


FAMILY = TeamFamily(
    key="mitya_dd_sc",
    title="Митя-ДД",
    prefix="mitya_dd_",
    pool=FAMILY_POOL,
    support_order=SUPPORT_ORDER,
    support_slug=SUPPORT_SLUG,
    allowed=_family_allowed,
)
