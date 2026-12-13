"""Вариант с Мадам Пин: замена Е Лань в отряде hutao_xingqiu_zhongli_yelan."""

from __future__ import annotations

from .._ping_variants import make_ping_variant

TEAM_NAME = 'C1R0 Ху Тао, C6R0 Син Цю, C0R0 Чжунли, C0R0 Мадам Пин'


def all_teams():
    return {TEAM_NAME: make_ping_variant('hutao_xingqiu_zhongli_yelan', 'Е Лань', TEAM_NAME)}
