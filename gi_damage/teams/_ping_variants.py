"""Общая сборка вариантов отрядов с Мадам Пин.

В существующем отряде заменяет одного персонажа (Е Лань или Син Цю)
на Пин, сохраняя остальные комбо и добавляя её баффы.
"""

from __future__ import annotations

import importlib
from dataclasses import replace
from typing import Optional

from ..core.engine import Team
from ..core.entities import Build
from ..core.stats import S
from ..data.artifacts import EMPYREAN, MILLELITH
from ..data.artifacts_presets import stats_with_preset
from ..data.characters.ping import PING_COMBO_DICT, PING_NAME, PING_TIME
from ..data.weapons import DEATHMATCH

PING_MAIN_STATS = {
    S.ATK_PCT: 0.466,
    "dmg_bonus.hydro": 0.466,
    S.CRIT_VALUE: 0.622,
}

PING_TEAM_BUILD = Build(
    character=PING_COMBO_DICT["eq_liyue2"],
    constellation=0,
    weapon=DEATHMATCH.at(1),
    artifacts=(EMPYREAN,),
    extra_stats=stats_with_preset(PING_MAIN_STATS),
    time=PING_TIME,
)


def _keep_zhongli_millelith(builds):
    """Новый сет Чжунли — только в базовых отрядах без Пин."""
    out = []
    for b in builds:
        if b.name == "Чжунли" and any(a.name == EMPYREAN.name
                                       for a in b.artifacts):
            b = replace(b, artifacts=(MILLELITH,))
        out.append(b)
    return out


def _ping_phase(build: Build) -> Build:
    """Сохранить изменения сборки (созвездие/оружие/сет), обновив только время."""
    return replace(build, time=PING_TIME)


def _swap_removed(text: str, remove: str) -> str:
    return text.replace(remove, PING_NAME) if text else text


def make_ping_variant(base_folder: str, remove: str, team_name: str,
                      rotation: Optional[str] = None) -> Team:
    module = importlib.import_module(f"gi_damage.teams.{base_folder}.builds")
    base = next(iter(module.all_teams().values()))
    if not any(b.name == remove for b in base.builds):
        raise ValueError(f"{base_folder}: нет персонажа {remove}")

    builds = _keep_zhongli_millelith(
        [PING_TEAM_BUILD if b.name == remove else b for b in base.builds])
    phases = []
    for phase in base.phases:
        mapping = dict(phase.builds)
        mapping.pop(remove, None)
        mapping[PING_NAME] = _ping_phase
        phases.append(replace(
            phase,
            builds=mapping,
            rotation=rotation or _swap_removed(phase.rotation, remove),
        ))
    return replace(
        base,
        name=team_name,
        builds=builds,
        phases=tuple(phases),
        rotation=rotation or _swap_removed(base.rotation, remove),
    )
