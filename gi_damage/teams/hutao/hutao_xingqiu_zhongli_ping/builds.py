"""Вариант с Мадам Пин: замена Е Лань в отряде hutao_xingqiu_zhongli_yelan."""

from __future__ import annotations

from ..._shared.ping_variants import make_ping_variant
from ..._shared.builders.hutao_xingqiu_zhongli_yelan import make_team as make_base
from ....data.artifacts import NOBLESSE
from ....data.characters.hutao import HUTAO_TEAM_ROTATIONS

TEAM_NAME = 'C1R0 Ху Тао, C6R0 Син Цю, C0R0 Чжунли, C0R0 Мадам Пин'
TEAM_KEY = "xingqiu_zhongli_yelan_less_vape"


def all_teams(rotation: str | None = None):
    selected = rotation or HUTAO_TEAM_ROTATIONS[TEAM_KEY]
    return {TEAM_NAME: make_ping_variant(
        make_base("base", rotation=selected,
                  xingqiu_artifacts=(NOBLESSE,)), 'Е Лань', TEAM_NAME)}
