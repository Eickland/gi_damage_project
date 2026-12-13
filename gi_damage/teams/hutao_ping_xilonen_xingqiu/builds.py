"""Вариант с Мадам Пин: замена Е Лань в отряде hutao_yelan_xilonen_xingqiu."""

from __future__ import annotations

from .._ping_variants import make_ping_variant

TEAM_NAME = 'C1R0 Ху Тао, C0R0 Мадам Пин, C0R0 Шилонен, C6R0 Син Цю'


def all_teams():
    return {TEAM_NAME: make_ping_variant('hutao_yelan_xilonen_xingqiu', 'Е Лань', TEAM_NAME)}
