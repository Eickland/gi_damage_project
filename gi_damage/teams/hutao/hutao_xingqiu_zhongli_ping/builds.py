"""Вариант с Мадам Пин: замена Е Лань в отряде hutao_xingqiu_zhongli_yelan."""

from __future__ import annotations

from ..._shared.ping_variants import make_ping_variant
from ..._shared.builders.hutao_xingqiu_zhongli_yelan import make_team as make_base

TEAM_NAME = 'C1R0 Ху Тао, C6R0 Син Цю, C0R0 Чжунли, C0R0 Мадам Пин'


def all_teams(rotation: str | None = None):
    return {TEAM_NAME: make_ping_variant(
        make_base("base", rotation=rotation), 'Е Лань', TEAM_NAME)}
