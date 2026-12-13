"""Общие данные для скриптов Ли Юэ: список папок отрядов."""

from __future__ import annotations

import importlib
import pkgutil
from typing import List

import gi_damage.teams as TEAMS
from gi_damage.data.factions import LIYUE


def discover_liyue_folders() -> List[str]:
    """Папки gi_damage/teams, где есть хотя бы один персонаж Ли Юэ."""
    found: List[str] = []
    for module_info in pkgutil.iter_modules(TEAMS.__path__):
        try:
            module = importlib.import_module(
                f"gi_damage.teams.{module_info.name}.builds")
        except ModuleNotFoundError:
            continue
        all_teams = getattr(module, "all_teams", None)
        if all_teams is None:
            continue
        if any(b.character.faction == LIYUE
               for team in all_teams().values() for b in team.builds):
            found.append(module_info.name)
    return sorted(found)
