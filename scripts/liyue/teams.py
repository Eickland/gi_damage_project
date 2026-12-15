"""Общие данные для скриптов Ли Юэ: список папок отрядов из каталога."""

from __future__ import annotations

from typing import List

from gi_damage.teams.catalog import liyue_slugs


def discover_liyue_folders() -> List[str]:
    """Папки отрядов Ли Юэ из единого каталога."""
    return list(liyue_slugs())
