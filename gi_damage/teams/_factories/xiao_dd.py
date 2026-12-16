"""Отряды Сяо с пулом саппортов Пин / Цин Пин / Фарузан / Сянь Юнь / Чжунли.

В команде три саппорта; каждому выдаётся один из трёх 4ч-сетов:
Эмпирейское бытие, Милеллит, Знать. Сеты раздаются в этом порядке:
каждый получает первого ещё свободного персонажа из своего списка
приоритетов.
"""

from __future__ import annotations

from typing import Dict, Mapping, Sequence

from .family import TeamFamily

from ...core.engine import Config, Team
from ...core.entities import Build, Enemy, add_state_tags
from ...core.stats import S
from ...data.artifacts import EMPYREAN, LONG_NIGHT_OATH, MILLELITH, NOBLESSE
from ...data.artifacts_presets import stats_with_preset
from ...data.characters.faruzan import FARUZAN_COMBO_DICT
from ...data.characters.ping import PING_COMBO_DICT, PING_NAME
from ...data.characters.qingping import QING_COMBO_DICT, QING_NAME
from ...data.characters.xianyun import XIANYUN_COMBO_DICT, XIANYUN_NAME
from ...data.characters.xiao import (XIAO_COMBO_DICT, XIAO_NAME,
                                     XIAO_ROTATION_TIMES)
from ...data.characters.zhongli import ZHONGLI_COMBO_DICT, ZHONGLI_NAME
from ...data.tags import NOBLE
from ...data.weapons import (CODEX_FAVONIUS, DEATHMATCH, FAV_BOW, FAV_LANCE,
                             TTDS_CATALYSATOR)

FARUZAN_NAME = "Фарузан"

SUPPORT_ORDER = (PING_NAME, QING_NAME, FARUZAN_NAME, XIANYUN_NAME, ZHONGLI_NAME)
SUPPORT_SLUG = {
    PING_NAME: "ping",
    QING_NAME: "qingping",
    FARUZAN_NAME: "faruzan",
    XIANYUN_NAME: "xianyun",
    ZHONGLI_NAME: "zhongli",
}
SUPPORT_TIME = {
    PING_NAME: 2.1,
    QING_NAME: 1.6,
    FARUZAN_NAME: 2.7,
    XIANYUN_NAME: 3.0,
    ZHONGLI_NAME: 1.6,
}
SUPPORT_CONSTELLATION = {
    PING_NAME: 0,
    QING_NAME: 6,
    FARUZAN_NAME: 6,
    XIANYUN_NAME: 1,
    ZHONGLI_NAME: 0,
}
SUPPORT_ACTION = {
    PING_NAME: "Мадам Пин E Q",
    QING_NAME: "Цин Пин E Q",
    FARUZAN_NAME: "Фарузан E Q",
    XIANYUN_NAME: "Сянь Юнь E Q",
    ZHONGLI_NAME: "Чжунли hE",
}
SUPPORT_WEAPON = {
    PING_NAME: FAV_LANCE.at(5),
    QING_NAME: CODEX_FAVONIUS.at(5),
    FARUZAN_NAME: FAV_BOW.at(5),
    XIANYUN_NAME: TTDS_CATALYSATOR.at(5),
    ZHONGLI_NAME: FAV_LANCE.at(5),
}
SUPPORT_COMBO = {
    PING_NAME: PING_COMBO_DICT["eq_liyue2"],
    QING_NAME: QING_COMBO_DICT["eq"],
    FARUZAN_NAME: FARUZAN_COMBO_DICT["ssw_combo"],
    XIANYUN_NAME: XIANYUN_COMBO_DICT["support"],
    ZHONGLI_NAME: ZHONGLI_COMBO_DICT["hold_e"],
}
SUPPORT_MAIN_STATS = {
    PING_NAME: {S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466,
                S.CRIT_VALUE: 0.622},
    QING_NAME: {S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466,
                S.CRIT_VALUE: 0.622},
    FARUZAN_NAME: {S.ATK_PCT: 0.446, S.CRIT_VALUE: 0.311,
                   "dmg_bonus.anemo": 0.466},
    XIANYUN_NAME: {S.ATK_PCT: 0.466 * 3},
    ZHONGLI_NAME: {S.HP_PCT: 0.466 * 3},
}

#: Приоритеты сменных наборов. Один и тот же персонаж не может надеть два
#: набора, поэтому выбор идёт по порядку: Бытие → Милеллит → Знать.
ARTIFACT_PRIORITY = (
    (EMPYREAN, (PING_NAME, QING_NAME, ZHONGLI_NAME)),
    (MILLELITH, (ZHONGLI_NAME, FARUZAN_NAME, QING_NAME, PING_NAME)),
    (NOBLESSE, (XIANYUN_NAME, FARUZAN_NAME, PING_NAME, QING_NAME)),
)

XIAO_MAIN_STATS = {S.ATK_PCT: 0.466, "dmg_bonus.anemo": 0.466,
                   S.CRIT_VALUE: 0.622}
XIAO_TIME = XIAO_ROTATION_TIMES["2e_10p_accord"]


def _assign_artifacts(supports: Sequence[str]) -> Dict[str, object]:
    remaining = set(supports)
    assigned: Dict[str, object] = {}
    for artifact, priority in ARTIFACT_PRIORITY:
        chosen = next((name for name in priority if name in remaining), None)
        if chosen is None:
            raise ValueError(
                f"некому надеть {artifact.name}: остались {sorted(remaining)}")
        assigned[chosen] = artifact
        remaining.remove(chosen)
    if remaining:
        raise ValueError(f"лишние саппорты без сета: {sorted(remaining)}")
    return assigned


def _rotation_order(supports: Sequence[str],
                    assigned: Mapping[str, object]) -> tuple[str, ...]:
    """Порядок выхода: персонаж с Эпосом (иначе со Знатью) — перед Сяо."""
    if XIANYUN_NAME in supports:
        last = XIANYUN_NAME
    else:
        last = next(
            name for name, artifact in assigned.items()
            if artifact is NOBLESSE
        )
    return tuple(
        [s for s in SUPPORT_ORDER if s in supports and s != last] + [last]
    )


def _support_build(name: str, artifact) -> Build:
    return Build(
        character=SUPPORT_COMBO[name],
        constellation=SUPPORT_CONSTELLATION[name],
        weapon=SUPPORT_WEAPON[name],
        artifacts=(artifact,),
        extra_stats=stats_with_preset(SUPPORT_MAIN_STATS[name]),
        time=SUPPORT_TIME[name],
    )


def _xiao_build() -> Build:
    return add_state_tags(Build(
        character=XIAO_COMBO_DICT["2e_10p_accord"],
        constellation=1,
        weapon=DEATHMATCH.at(1),
        artifacts=(LONG_NIGHT_OATH,),
        extra_stats=stats_with_preset(XIAO_MAIN_STATS),
        time=XIAO_TIME,
    ), NOBLE)


def _team_name(order: Sequence[str]) -> str:
    parts = [f"C1R0 {XIAO_NAME}"]
    parts.extend(
        f"C{SUPPORT_CONSTELLATION[name]}R0 {name}" for name in order
    )
    return ", ".join(parts)


def _rotation_text(order: Sequence[str]) -> str:
    return " / ".join(
        [SUPPORT_ACTION[name] for name in order] + ["Сяо E Q E 10P"]
    )


def enemy() -> Enemy:
    return Enemy(res={"anemo": 0.1}, def_mult=0.4875, elevation=0.0)


def module_for(supports: Sequence[str]) -> dict:
    supports = FAMILY.canonical_supports(supports)
    if not FAMILY.accepts(supports):
        raise ValueError(f"неподходящий набор саппортов: {supports}")
    assigned = _assign_artifacts(supports)
    order = _rotation_order(supports, assigned)
    base_name = _team_name(order)
    rotation_text = _rotation_text(order)

    def make_team(name: str = "") -> Team:
        team_label = name or base_name
        builds = [_support_build(s, assigned[s]) for s in order]
        builds.append(_xiao_build())
        return Team(
            name=team_label,
            builds=builds,
            enemy=enemy(),
            rotation=rotation_text,
            config=Config(),
            dd=XIAO_NAME,
        )

    def all_teams() -> Dict[str, Team]:
        return {base_name: make_team(base_name)}

    def team_name() -> str:
        return base_name

    times = {
        XIAO_NAME: XIAO_TIME,
        **{s: SUPPORT_TIME[s] for s in order},
    }
    return {
        "SUPPORTS": supports,
        "SLUG": "_".join(SUPPORT_SLUG[s] for s in supports),
        "TIMES": times,
        "ROTATION": rotation_text,
        "TEAM_BUFFS": (),
        "VARIANTS": ({},),
        "BASE_NAME": base_name,
        "team_name": team_name,
        "make_team": make_team,
        "all_teams": all_teams,
        "enemy": enemy,
        "XIAO_TIME": XIAO_TIME,
        "SUPPORT_ARTIFACTS": assigned,
        "ROTATION_ORDER": order,
    }


def make_module(supports: Sequence[str]) -> dict:
    return module_for(supports)


def _family_allowed(supports: frozenset[str]) -> bool:
    # Отряд Мадам Пин / Фарузан / Сянь Юнь уже существует отдельным
    # ручным модулем; семейство добавляет остальные сочетания.
    return supports != frozenset({PING_NAME, FARUZAN_NAME, XIANYUN_NAME})


FAMILY = TeamFamily(
    key="xiao_dd",
    title="Сяо (ДД)",
    prefix="xiao_",
    pool=SUPPORT_ORDER,
    support_order=SUPPORT_ORDER,
    support_slug=SUPPORT_SLUG,
    allowed=_family_allowed,
)
