"""Ху Тао / Мадам Пин / Цин Пин / Син Цю."""

from __future__ import annotations

from ..._shared.qingping import make_qingping_team, xingqiu, PING_TIME, QING_TIME
from ....data.characters.hutao import HUTAO_NAME
from ....data.characters.ping import PING_NAME
from ....data.characters.qingping import QING_NAME
from ....data.characters.xingqiu import XINGQIU_COMBO_DICT, XINGQIU_NAME

NAME = "C1R0 Ху Тао, C0R0 Мадам Пин, C6R0 Цин Пин, C6R0 Син Цю"
ROTATION = ("Мадам Пин E Q / Син Цю E Q / Цин Пин E Q / "
            "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA (Q) N1N2")
ROTATION_B = ("Мадам Пин E Q / Син Цю E Q / Цин Пин E Q / "
              "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA N1N2")


def all_teams():
    times_a = {HUTAO_NAME: 13.1, PING_NAME: PING_TIME,
               QING_NAME: QING_TIME, XINGQIU_NAME: 4.0}
    times_b = {HUTAO_NAME: 11.7, PING_NAME: PING_TIME,
               QING_NAME: QING_TIME, XINGQIU_NAME: 4.0}
    return {NAME: make_qingping_team(
        NAME, xingqiu(), XINGQIU_COMBO_DICT["burst_combo"],
        XINGQIU_COMBO_DICT["burst_combo"], times_a, times_b,
        ROTATION, ROTATION_B, hydro_resonance=True)}
