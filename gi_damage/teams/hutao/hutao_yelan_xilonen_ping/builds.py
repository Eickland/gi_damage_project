"""Вариант с Мадам Пин: замена Син Цю в отряде hutao_yelan_xilonen_xingqiu."""

from __future__ import annotations

from ..._shared.ping_variants import make_ping_variant
from ..._shared.builders.hutao_yelan_xilonen_xingqiu import make_team as make_base

TEAM_NAME = 'C1R0 Ху Тао, C0R0 Е Лань, C0R0 Шилонен, C0R0 Мадам Пин'


def all_teams(rotation: str | None = None):
    return {TEAM_NAME: make_ping_variant(
        make_base("base", rotation=rotation), 'Син Цю', TEAM_NAME)}
