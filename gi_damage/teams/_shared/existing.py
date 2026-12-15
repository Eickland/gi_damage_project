"""Наборы уже существующих нефабричных отрядов из каталога.

Нужны verify-скриптам: они проверяют сгенерированные отряды семейств и не
должны считать дублями сами себя. Источник списка отрядов — единый каталог;
фабричные отряды (и сгенерированные, и ручные варианты семейства)
исключаются, чтобы не считать дублем намеренный вариант того же семейства.
"""

from __future__ import annotations

import importlib
from functools import lru_cache
from typing import Iterator

from gi_damage.core.engine import Team
from gi_damage.teams import catalog


def _non_factory_teams() -> Iterator[Team]:
    for entry in catalog.all_entries():
        if entry.generated or entry.family:
            continue
        try:
            builds = importlib.import_module(
                f"gi_damage.teams.{entry.slug}.builds")
        except Exception:
            continue
        yield from builds.all_teams().values()


@lru_cache(maxsize=1)
def _character_sets() -> tuple[frozenset[str], ...]:
    return tuple(
        frozenset(b.name for b in team.builds)
        for team in _non_factory_teams()
    )


@lru_cache(maxsize=1)
def _support_sets_by_dd() -> dict[str, frozenset[frozenset[str]]]:
    result: dict[str, set[frozenset[str]]] = {}
    for team in _non_factory_teams():
        names = {b.name for b in team.builds}
        result.setdefault(team.dd_name(), set()).add(
            frozenset(names - {team.dd_name()}))
    return {dd: frozenset(sets) for dd, sets in result.items()}


def existing_character_sets() -> set[frozenset[str]]:
    return set(_character_sets())


def existing_support_sets(dd_name: str) -> set[frozenset[str]]:
    return set(_support_sets_by_dd().get(dd_name, ()))
