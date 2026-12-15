"""Ху Тао / Мадам Пин / Цин Пин / Е Лань."""

from __future__ import annotations

from ..._shared.qingping import make_qingping_team, yelan
from ....data.characters.hutao import HUTAO_TEAM_ROTATIONS
from ....data.characters.yelan import YELAN_COMBO_DICT

NAME = "C1R0 Ху Тао, C0R0 Мадам Пин, C6R0 Цин Пин, C0R0 Е Лань"
TEAM_KEY = "pingmo_qing_n2w_n2c"


def all_teams(rotation: str | None = None):
    selected = rotation or HUTAO_TEAM_ROTATIONS[TEAM_KEY]
    return {NAME: make_qingping_team(
        NAME, yelan(), YELAN_COMBO_DICT["noble_burst"],
        YELAN_COMBO_DICT["noble_burst"], selected,
        hydro_resonance=True, qing_millelith=True)}
