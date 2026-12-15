"""Ху Тао / Мадам Пин / Цин Пин / Син Цю."""

from __future__ import annotations

from ..._shared.qingping import make_qingping_team, xingqiu
from ....data.characters.hutao import HUTAO_TEAM_ROTATIONS
from ....data.characters.xingqiu import XINGQIU_COMBO_DICT

NAME = "C1R0 Ху Тао, C0R0 Мадам Пин, C6R0 Цин Пин, C6R0 Син Цю"
TEAM_KEY = "qingping_xingqiu"


def all_teams(rotation: str | None = None):
    selected = rotation or HUTAO_TEAM_ROTATIONS[TEAM_KEY]
    return {NAME: make_qingping_team(
        NAME, xingqiu(), XINGQIU_COMBO_DICT["burst_combo"],
        XINGQIU_COMBO_DICT["burst_combo"], selected,
        hydro_resonance=True,qing_millelith=True)}
