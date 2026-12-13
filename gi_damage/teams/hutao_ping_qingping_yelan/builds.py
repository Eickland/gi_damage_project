"""Ху Тао / Мадам Пин / Цин Пин / Е Лань."""

from __future__ import annotations

from .._qingping_teams import make_qingping_team, yelan, PING_TIME, QING_TIME
from ...data.characters.yelan import YELAN_COMBO_DICT, YELAN_NAME
from ...data.characters.hutao import HUTAO_NAME
from ...data.characters.ping import PING_NAME
from ...data.characters.qingping import QING_NAME

NAME = "C1R0 Ху Тао, C0R0 Мадам Пин, C6R0 Цин Пин, C0R0 Е Лань"
ROTATION = ("Мадам Пин E Q / Е Лань E Q / Цин Пин E Q / "
            "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2")
ROTATION_B = ("Мадам Пин E Q / Е Лань E Q / Цин Пин E Q / "
              "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2")


def all_teams():
    times_a = {HUTAO_NAME: 13.1, PING_NAME: PING_TIME,
               QING_NAME: QING_TIME, YELAN_NAME: 3.6}
    times_b = {HUTAO_NAME: 11.7, PING_NAME: PING_TIME,
               QING_NAME: QING_TIME, YELAN_NAME: 3.6}
    return {NAME: make_qingping_team(
        NAME, yelan(), YELAN_COMBO_DICT["noble_burst"],
        YELAN_COMBO_DICT["noble_burst"], times_a, times_b,
        ROTATION, ROTATION_B,
        hydro_resonance=True, qing_millelith=True,ttds_half= True,)}
