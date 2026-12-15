"""Фабрика отрядов «Даника-ДД».

Ограничения:
  * без Сахарозы;
  * в отряде минимум два электро (Даника + электро-саппорт).

Комбо Даники: E N1N2 N2 sE Q sE N3N4 sE N4 sE N4 sE (13.5 с).
"""

from __future__ import annotations

from ._family import TeamFamily
from ._shared.artifact_priority import unique_element_score

from dataclasses import replace
from itertools import product
from typing import Dict, Mapping, Sequence, Tuple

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
    MILLELITH,
    NOBLESSE,
    STELLAR_SET,
)
from ..data.artifacts_presets import STANDART_SUBSTAT_PRESET
from ..data.tags import NOBLE
from ..data.characters.danika import (
    C2_ACTIVE_STACKS,
    C2_OTHER_STACKS,
    DANIKA_COMBO_DICT,
    DANIKA_DD_TIME,
    add_tags,
)
from ..data.weapons import (
    ATONEMENT,
    BREEZEBORNE_BOW,
    ECHOES,
    FAV_BOW,
    FAV_LANCE,
    FAV_SWORD,
    FINALE,
    SILVER_LIGHT,
    TTDS_CATALYSATOR,
)
from ._sandrone_dd_sc_factory import (
    SupportSpec,
    UNIQUE_SUPPORT_SETS,
    _alyosha_build,
    _anastasia_build,
    _art,
    _diona_build,
    _four_piece_names,
    _mitya_build,
    _odette_build,
    _qiqi_build,
    _tag_c2,
    _yae_build,
    yae_combo_for_time,
)
from ._cyno_dd_sc_factory import _valera_build

MAIN_ATK = {S.ATK_PCT: 0.466 * 2, S.CRIT_VALUE: 0.622}

SUPPORT_TIME = {
    "Одетта": 2.4,
    "Анастасия": 3.5,
    "Ци Ци": 1.5,
    "Диона": 2.3,
    "Митя": 1.5,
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
    "Яэ Мико": "yae",
    "Алеша": "alyosha",
    "Валера": "valera",
}

SUPPORT_ORDER = (
    "Одетта", "Анастасия", "Ци Ци", "Диона", "Митя",
    "Яэ Мико", "Алеша", "Валера",
)

ELECTRO_SUPPORTS = frozenset({"Митя", "Яэ Мико", "Алеша", "Валера"})

SUPPORT_SPECS: Dict[str, SupportSpec] = {
    "Одетта": SupportSpec(
        "Одетта", "odette", 0, SILVER_LIGHT,
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(STELLAR_SET)),
        _odette_build,
    ),
    "Анастасия": SupportSpec(
        "Анастасия", "anastasia", 0, BREEZEBORNE_BOW.at(1),
        (_art(HEART_OF_FORGE), _art(MILLELITH), _art(NOBLESSE)),
        _anastasia_build,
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


def _assign_artifacts(supports: Sequence[str], danika_heart: bool) -> Dict[str, Tuple]:
    specs = [SUPPORT_SPECS[s] for s in supports]
    index = {s.name: i for i, s in enumerate(specs)}
    best: tuple | None = None
    for combo in product(*(s.artifact_options for s in specs)):
        names = [name for arts in combo for name in _four_piece_names(arts)]
        if len(names) != len(set(names)):
            continue
        has_heart = HEART_OF_FORGE.name in names
        if danika_heart and has_heart:
            continue
        if not danika_heart and not has_heart:
            continue

        support_count = sum(1 for name in names if name in UNIQUE_SUPPORT_SETS)
        heart_idx = next(
            (i for i, arts in enumerate(combo)
             if HEART_OF_FORGE.name in _four_piece_names(arts)),
            None,
        )
        heart_holder = specs[heart_idx].name if heart_idx is not None else ""
        heart_unique = (
            unique_element_score(heart_holder, ("Даника", *supports))
            if heart_holder else 0
        )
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
        score = (odette_stellar, support_count, heart_unique, mitya_support)
        if best is None or score > best[0]:
            best = (score, combo)
    if best is None:
        raise ValueError(f"Не удалось раздать сеты саппортам: {supports}")
    return {spec.name: arts for spec, arts in zip(specs, best[1])}


def _rotation_order(supports: Sequence[str], weapons: Mapping[str, object]) -> list[str]:
    ttds = [s for s in supports
            if weapons[s].name in {"Эпос"}]
    rest = [s for s in supports if s not in ttds]
    return rest + ttds


def rotation_for(supports: Sequence[str], weapons: Mapping[str, object]) -> str:
    ordered = _rotation_order(supports, weapons)
    return " / ".join(
        [SUPPORT_ACTION[s] for s in ordered]
        + ["Даника E N1N2 N2 sE Q sE N3N4 sE N4 sE N4 sE"]
    )


def enemy() -> Enemy:
    return Enemy(
        res={"anemo": 0.10, "cryo": 0.10, "electro": 0.10},
        def_mult=0.4875,
        elevation=0.0,
    )


def _danika_build(
    constellation: int = 0,
    weapon=ATONEMENT,
    artifacts: Sequence = (DISENCHANTMENT,),
    extra_buffs: Sequence[Buff] = (),
) -> Build:
    return Build(
        character=DANIKA_COMBO_DICT["dd_combo"],
        constellation=constellation,
        weapon=weapon,
        artifacts=tuple(artifacts),
        extra_stats=merge_dicts(MAIN_ATK, STANDART_SUBSTAT_PRESET),
        extra_buffs=tuple(extra_buffs),
        time=DANIKA_DD_TIME,
    )


def module_for(supports: Sequence[str]) -> dict:
    supports = tuple(supports)
    if len(supports) != 3 or len(set(supports)) != 3:
        raise ValueError(f"Нужны три разных саппорта, а не {supports!r}")
    unknown = [s for s in supports if s not in SUPPORT_SPECS]
    if unknown:
        raise ValueError(f"Неизвестные саппорты: {unknown!r}")
    if "Сахароза" in supports:
        raise ValueError("Отряды Даники-ДД не играют с Сахарозой")
    if "Даника" in supports:
        raise ValueError("Даника — ДД, а не саппорт")
    if "Водяница" in supports:
        raise ValueError("Водяница не используется в отрядах Даники-ДД")
    if not (set(supports) & ELECTRO_SUPPORTS):
        raise ValueError("Нужен второй электро в отряде Даники-ДД")

    specs = [SUPPORT_SPECS[s] for s in supports]
    danika_heart = "Одетта" in supports or "Яэ Мико" in supports
    artifacts = _assign_artifacts(supports, danika_heart)
    total_time = DANIKA_DD_TIME + sum(SUPPORT_TIME[s] for s in supports)
    yae_combo = (
        yae_combo_for_time(total_time) if "Яэ Мико" in supports else None
    )
    has_noble = any(
        NOBLESSE.name in _four_piece_names(arts) for arts in artifacts.values()
    )

    weapons = {s.name: s.default_weapon for s in specs}
    danika_weapon = ATONEMENT

    electro_count = 1 + sum(1 for s in supports if s in ELECTRO_SUPPORTS)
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
        if spec.name == "Яэ Мико":
            out = _yae_build(constellation, weapon, artifact_sets, extra_buffs,
                             combo=yae_combo)
        else:
            out = spec.builder(constellation, weapon, artifact_sets, extra_buffs)
        if spec.name == "Митя":
            out = replace(out, time=SUPPORT_TIME["Митя"])
        if has_noble:
            out = add_tags(out, NOBLE)
        return _tag_c2(out, C2_OTHER_STACKS)

    def team_name() -> str:
        parts = ["C0R5 Даника"]
        for spec in specs:
            w = weapons[spec.name]
            parts.append(f"C{spec.default_constellation}R{w.refinement} {spec.name}")
        return ", ".join(parts)

    base_name = team_name()
    rotation_text = rotation_for(supports, weapons)

    def make_team(name: str = "") -> Team:
        team_label = name or base_name
        builds = [
            _danika_build(
                0, danika_weapon,
                (HEART_OF_FORGE if danika_heart else DISENCHANTMENT,),
            )
        ]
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
            dd="Даника",
        )

    def all_teams() -> Dict[str, Team]:
        return {base_name: make_team(base_name)}

    times = {"Даника": DANIKA_DD_TIME,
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
        "danika_build": _danika_build,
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
FAMILY_ELECTRO = ("Митя", "Яэ Мико", "Алеша", "Валера")
FAMILY_POOL = FAMILY_CRYO + FAMILY_ELECTRO


def _family_allowed(supports: frozenset[str]) -> bool:
    return bool(supports & ELECTRO_SUPPORTS)


FAMILY = TeamFamily(
    key="danika_dd_sc",
    title="Даника (ДД, SC)",
    prefix="danika_dd_",
    pool=FAMILY_POOL,
    support_order=SUPPORT_ORDER,
    support_slug=SUPPORT_SLUG,
    allowed=_family_allowed,
)
