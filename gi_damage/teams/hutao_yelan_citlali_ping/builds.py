"""Вариант с Мадам Пин: замена Син Цю в отряде hutao_yelan_citlali_xingqiu."""

from __future__ import annotations

from .._ping_variants import make_ping_variant

TEAM_NAME = 'C1R0 Ху Тао, C0R0 Е Лань, C0R0 Ситлали, C0R0 Мадам Пин'


def all_teams():
    return {TEAM_NAME: make_ping_variant('hutao_yelan_citlali_xingqiu', 'Син Цю', TEAM_NAME)}
