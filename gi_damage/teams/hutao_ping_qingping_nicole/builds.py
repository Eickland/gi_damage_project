"""Ху Тао / Мадам Пин / Цин Пин / Николь."""

from __future__ import annotations

from .._qingping_teams import make_qingping_team, nicole, PING_TIME, QING_TIME
from ...data.characters.hutao import HUTAO_NAME
from ...data.characters.nicole import NICOLE_COMBO_DICT, NICOLE_NAME
from ...data.characters.ping import PING_NAME
from ...data.characters.qingping import QING_NAME

NAME = "C1R0 Ху Тао, C0R0 Мадам Пин, C6R0 Цин Пин, C0R0 Николь"
ROTATION = ("Мадам Пин E Q / Цин Пин E Q / Николь E Q / "
            "Ху Тао E (N1N2 CA dash)×9 N1N2N3 CA Q N1N2"
            " || вторая ротация: без Q Ху Тао")


def all_teams():
    times_a = {HUTAO_NAME: 13.1, PING_NAME: PING_TIME,
               QING_NAME: QING_TIME, NICOLE_NAME: 2.7}
    times_b = {HUTAO_NAME: 11.7, PING_NAME: PING_TIME,
               QING_NAME: QING_TIME, NICOLE_NAME: 2.7}
    return {NAME: make_qingping_team(
        NAME, nicole(), NICOLE_COMBO_DICT["burst_support"],
        NICOLE_COMBO_DICT["burst_support"], times_a, times_b, ROTATION,
        ttds_half=True)}
