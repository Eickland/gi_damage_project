"""Вариант с Мадам Пин: замена Син Цю в отряде hutao_yelan_xilonen_xingqiu."""

from __future__ import annotations

from ..._shared.ping_variants import make_ping_variant
from ..._shared.builders.hutao_yelan_xilonen_xingqiu import make_team as make_base
from ....data.artifacts import NOBLESSE
from ....data.characters.hutao import HUTAO_TEAM_ROTATIONS

TEAM_NAME = 'C1R0 Ху Тао, C0R0 Е Лань, C0R0 Шилонен, C0R0 Мадам Пин'
TEAM_KEY = "yelan_xilonen_xingqiu_less_vape"


def all_teams(rotation: str | None = None):
    selected = rotation or HUTAO_TEAM_ROTATIONS[TEAM_KEY]
    return {TEAM_NAME: make_ping_variant(
        make_base("base", rotation=selected,
                  yelan_artifacts=(NOBLESSE,)), 'Син Цю', TEAM_NAME)}
