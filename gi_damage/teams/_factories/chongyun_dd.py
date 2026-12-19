"""Отряды Чун Юня с пулом Пин / Цин Пин / Водяница / Чжунли / Шэнь Хэ /
Эскоффье / Николь.

Составы и сборки саппортов повторяют отряды Гань Юй. Эскоффье
разрешена только в командах, где все четыре персонажа крио/гидро.
Существующий ручной отряд Цин Пин / Мадам Пин / Водяница в семейство
не входит — его файл лежит в chongyun_ping_vodya_qingping.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Dict, Mapping, Sequence

from .family import TeamFamily

from ...core.engine import Config, Team
from ...core.entities import Build, Enemy, with_rotation
from ...core.stats import S
from ...data.artifacts import (BLIZZARD, CELESTIAL_GIFT, EMPYREAN,
                               GOLDEN_TROUPE, MILLELITH, NOBLESSE,RISING_WINDS,SCARLET_PROOF)
from ...data.artifacts_presets import (STANDART_SUBSTAT_FULL_HP_PRESET,
                                       stats_with_preset)
from ...data.characters.chongyun import (CHONGYUN_COMBO_DICT,
                                         CHONGYUN_NAME,
                                         CHONGYUN_ROTATION_TIMES)
from ...data.characters.escoffier import (ESCOFFIER_COMBO_DICT,
                                          ESCOFFIER_NAME)
from ...data.characters.nicole import NICOLE_COMBO_DICT, NICOLE_NAME
from ...data.characters.ping import PING_COMBO_DICT, PING_KIT, PING_NAME
from ...data.characters.qingping import (QING_COMBO_DICT, QING_KIT,
                                         QING_NAME)
from ...data.characters.shenhe import SHENHE_COMBO_DICT, SHENHE_NAME
from ...data.characters.vodyanitsa import VODYA_COMBO_DICT
from ...data.characters.zhongli import ZHONGLI_COMBO_DICT, ZHONGLI_NAME
from ...data.tags import (BANEWARD_OFF, CLEANSING_OFF, LAYERED_FROST,
                          NOBLE, SHENHE_Q, SHENHE_QUILL, VODYA_LEAD_ELEM)
from ...data.weapons import (CODEX_FAVONIUS, DEATHMATCH, FAV_LANCE,
                             OATHSWORN_EYE, SERPENT_SPINE, TTDS_CATALYSATOR)
from .._shared.ganyu_vodya import off_field_first, tag_first

VODYANITSA_NAME = "Водяница"

SUPPORT_ORDER = (PING_NAME, QING_NAME, VODYANITSA_NAME, ZHONGLI_NAME,
                 SHENHE_NAME, ESCOFFIER_NAME, NICOLE_NAME)
SUPPORT_SLUG = {
    PING_NAME: "ping",
    QING_NAME: "qingping",
    VODYANITSA_NAME: "vodya",
    ZHONGLI_NAME: "zhongli",
    SHENHE_NAME: "shenhe",
    ESCOFFIER_NAME: "escoffier",
    NICOLE_NAME: "nicole",
}
SUPPORT_TIME = {
    PING_NAME: 2.1,
    QING_NAME: 1.6,
    VODYANITSA_NAME: 1.5,
    ZHONGLI_NAME: 1.6,
    SHENHE_NAME: 2.8,
    ESCOFFIER_NAME: 1.2,
    NICOLE_NAME: 2.7,
}
SUPPORT_CONSTELLATION = {
    PING_NAME: 0,
    QING_NAME: 6,
    VODYANITSA_NAME: 0,
    ZHONGLI_NAME: 0,
    SHENHE_NAME: 1,
    ESCOFFIER_NAME: 0,
    NICOLE_NAME: 0,
}
SUPPORT_ACTION = {
    PING_NAME: "Мадам Пин E Q",
    QING_NAME: "Цин Пин E Q",
    VODYANITSA_NAME: "Водяница E",
    ZHONGLI_NAME: "Чжунли hE",
    SHENHE_NAME: "Шэнь Хэ hE Q",
    ESCOFFIER_NAME: "Эскоффье E",
    NICOLE_NAME: "Николь E Q",
}
SUPPORT_ELEMENT = {
    PING_NAME: "hydro",
    QING_NAME: "cryo",
    VODYANITSA_NAME: "hydro",
    ZHONGLI_NAME: "geo",
    SHENHE_NAME: "cryo",
    ESCOFFIER_NAME: "cryo",
    NICOLE_NAME: "pyro",
}
SUPPORT_MAIN_STATS = {
    PING_NAME: {S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466,
                S.CRIT_VALUE: 0.622},
    QING_NAME: {S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466,
                S.CRIT_VALUE: 0.622},
    VODYANITSA_NAME: {S.HP_PCT: 0.466 * 3},
    ZHONGLI_NAME: {S.HP_PCT: 0.466 * 3},
    SHENHE_NAME: {S.ATK_PCT: 0.466 * 3},
    ESCOFFIER_NAME: {S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466,
                     S.CRIT_VALUE: 0.622},
    NICOLE_NAME: {S.ATK_PCT: 0.466 * 3},
}

CHONGYUN_MAIN_STATS = {S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466,
                       S.CRIT_VALUE: 0.622}
CHONGYUN_TIME = CHONGYUN_ROTATION_TIMES["4nd3"]
CHONGYUN_ACTION = "Чун Юнь EQ N4d N4d N4d"

_CHONGYUN_COMBO = CHONGYUN_COMBO_DICT["4nd3"]
_CHONGYUN_SOURCE_CACHE: Dict[int, tuple] = {}
_CHONGYUN_CLEARED_CONSTELLATIONS = {
    number: replace(c, sources=(), patches={})
    for number, c in _CHONGYUN_COMBO.constellations.items()
}

#: Порядок саппортов в ротации до переноса носителя Эпоса в конец.
_BASE_ROTATION_ORDER = (ESCOFFIER_NAME, ZHONGLI_NAME, QING_NAME, PING_NAME,
                        SHENHE_NAME, VODYANITSA_NAME, NICOLE_NAME)
_SHENHE_RECIPIENTS = frozenset((PING_NAME, QING_NAME, ESCOFFIER_NAME))
_LIYUE_OTHERS = frozenset((CHONGYUN_NAME, QING_NAME, ZHONGLI_NAME,
                           SHENHE_NAME))


def _assign_gear(supports: Sequence[str]) -> Dict[str, tuple]:
    """Сеты и оружие саппортов, повторяющие сборки Гань Юй.

    Возвращает {имя: (ArtifactSet, Weapon)}. Сеты внутри команды не
    повторяются.
    """
    names = set(supports)
    has_p = PING_NAME in names
    has_q = QING_NAME in names
    has_v = VODYANITSA_NAME in names
    has_z = ZHONGLI_NAME in names
    has_s = SHENHE_NAME in names
    has_e = ESCOFFIER_NAME in names
    has_n = NICOLE_NAME in names
    gear: Dict[str, tuple] = {}

    if has_v:
        gear[VODYANITSA_NAME] = (MILLELITH, TTDS_CATALYSATOR.at(5))
    if has_e:
        gear[ESCOFFIER_NAME] = (
            GOLDEN_TROUPE if has_v else MILLELITH, FAV_LANCE.at(5))
    if has_z:
        gear[ZHONGLI_NAME] = (
            EMPYREAN if has_v else MILLELITH, FAV_LANCE.at(5))
    if has_s:
        gear[SHENHE_NAME] = (NOBLESSE, FAV_LANCE.at(5))
    if has_q:
        emp_q = has_s or (has_v and not has_z)
        gear[QING_NAME] = (
            EMPYREAN if emp_q else NOBLESSE,
            CODEX_FAVONIUS.at(5) if has_v else TTDS_CATALYSATOR.at(5),
        )
    if has_p:
        emp_taken = (
            (has_z and has_v)
            or (has_q and (has_s or (has_v and not has_z)))
        )
        gear[PING_NAME] = (
            (NOBLESSE if has_v else MILLELITH) if emp_taken else EMPYREAN,
            DEATHMATCH.at(1) if has_v else FAV_LANCE.at(5),
        )
    if has_n:
        gear[NICOLE_NAME] = (RISING_WINDS, OATHSWORN_EYE.at(5))

    if len(gear) != len(supports):
        missing = sorted(set(supports) - set(gear))
        raise ValueError(f"не собрано снаряжение: {missing}")
    set_names = [artifact.name for artifact, _ in gear.values()]
    if len(set_names) != len(set(set_names)):
        raise ValueError(f"повторяются сеты: {sorted(set_names)}")
    return gear


def _rotation_order(supports: Sequence[str]) -> tuple[str, ...]:
    """Эпос (Водяница, иначе Цин Пин) несёт предпоследний слот перед ДД."""
    present = set(supports)
    holder = VODYANITSA_NAME if VODYANITSA_NAME in present else (
        QING_NAME if QING_NAME in present else None)
    rest = [s for s in _BASE_ROTATION_ORDER if s in present and s != holder]
    return tuple(rest + ([holder] if holder is not None else []))


def _vodya_shares(supports: Sequence[str]) -> Dict[str, float]:
    """10 стаков Lead Vocal на карманных ДД: поровну между Пин/Цин/Эскоффье."""
    if VODYANITSA_NAME not in supports:
        return {}
    eligible = [s for s in (PING_NAME, QING_NAME, ESCOFFIER_NAME)
                if s in supports]
    if not eligible:
        return {}
    share = 10.0 / len(eligible)
    return {name: share for name in eligible}


def _count_hits(sources) -> float:
    return sum(o.count for s in sources for o in s.occurrences)


def _tag_shenhe_main(sources):
    sources = tag_first(sources, SHENHE_Q,
                        int(_count_hits(sources) * 10 / 12))
    return tag_first(sources, SHENHE_QUILL, 10)


def _tag_shenhe_support(sources):
    sources = tag_first(sources, SHENHE_Q,
                        int(_count_hits(sources) * 2 / 3))
    return tag_first(sources, SHENHE_QUILL, 10)


def _chongyun(vodya_present: bool, noble_present: bool,
              shenhe_present: bool, constellation: int = 6):
    if constellation not in range(7):
        raise ValueError(f"созвездие Чун Юня должно быть 0..6: {constellation}")
    sources = _CHONGYUN_SOURCE_CACHE.get(constellation)
    if sources is None:
        sources = tuple(Build(character=_CHONGYUN_COMBO,
                              constellation=constellation).all_sources())
        _CHONGYUN_SOURCE_CACHE[constellation] = sources
    if vodya_present:
        sources = tag_first(sources, VODYA_LEAD_ELEM, 25)
    if noble_present:
        sources = tag_first(sources, NOBLE, 8)
    if shenhe_present:
        sources = _tag_shenhe_main(sources)
    return replace(_CHONGYUN_COMBO,
                   sources=sources,
                   constellations=_CHONGYUN_CLEARED_CONSTELLATIONS)


def _ping_character(supports: Sequence[str], vodya_stacks: float):
    allies = sum(1 for name in _LIYUE_OTHERS if name in supports)
    # Чун Юнь сам Ли Юэ, поэтому в счёт входит и он.
    key = "eq_liyue3" if allies + 1 >= 2 else "eq"
    sources = off_field_first(PING_COMBO_DICT[key].sources, 10)
    if vodya_stacks:
        sources = tag_first(sources, VODYA_LEAD_ELEM, vodya_stacks)
    return with_rotation(PING_KIT, sources=sources)


def _qing_character(vodya_stacks: float):
    sources = off_field_first(QING_COMBO_DICT["eq"].sources, 10)
    if vodya_stacks:
        sources = tag_first(sources, VODYA_LEAD_ELEM, vodya_stacks)
    sources = tag_first(sources, CLEANSING_OFF, 6, source_tag=True)
    sources = tag_first(sources, BANEWARD_OFF, 8)
    return with_rotation(QING_KIT, sources=sources)


def _escoffier_character(vodya_stacks: float):
    combo = ESCOFFIER_COMBO_DICT["e_no_q"]
    sources = combo.sources
    if vodya_stacks:
        sources = tag_first(sources, VODYA_LEAD_ELEM, vodya_stacks)
    return with_rotation(combo, sources=sources)


def _support_character(name: str, supports: Sequence[str],
                       vodya_stacks: float):
    if name == PING_NAME:
        return _ping_character(supports, vodya_stacks)
    if name == QING_NAME:
        return _qing_character(vodya_stacks)
    if name == ESCOFFIER_NAME:
        return _escoffier_character(vodya_stacks)
    if name == VODYANITSA_NAME:
        return VODYA_COMBO_DICT["sc_off_field"]
    if name == ZHONGLI_NAME:
        return ZHONGLI_COMBO_DICT["hold_e"]
    if name == SHENHE_NAME:
        return SHENHE_COMBO_DICT["support"]
    if name == NICOLE_NAME:
        return NICOLE_COMBO_DICT["burst_support"]
    raise KeyError(name)


def _postprocess_support(character, noble_present: bool):
    sources = character.sources
    if noble_present:
        sources = tag_first(sources, NOBLE, 6)
    sources = tag_first(sources, LAYERED_FROST, 6)
    return replace(character, sources=sources)


def _team_name(order: Sequence[str]) -> str:
    parts = [f"C6R0 {CHONGYUN_NAME}"]
    parts.extend(
        f"C{SUPPORT_CONSTELLATION[name]}R0 {name}" for name in order)
    return ", ".join(parts)


def _rotation_text(order: Sequence[str]) -> str:
    return " / ".join(
        [SUPPORT_ACTION[name] for name in order] + [CHONGYUN_ACTION])


def module_for(supports: Sequence[str]) -> dict:
    supports = FAMILY.canonical_supports(supports)
    if not FAMILY.accepts(supports):
        raise ValueError(f"неподходящий набор саппортов: {supports}")
    present = set(supports)
    gear = _assign_gear(supports)
    order = _rotation_order(supports)
    shares = _vodya_shares(supports)
    noble_present = any(
        artifact is NOBLESSE for artifact, _ in gear.values())
    shenhe_present = SHENHE_NAME in present
    vodya_present = VODYANITSA_NAME in present
    elements = {SUPPORT_ELEMENT[s] for s in supports} | {"cryo"}
    base_name = _team_name(order)
    rotation_text = _rotation_text(order)

    def enemy() -> Enemy:
        return Enemy(res={element: 0.1 for element in sorted(elements)},
                     def_mult=0.4875, elevation=0.0)

    def chongyun_build(constellation: int = 6,
                       weapon=SERPENT_SPINE.at(1),
                       artifacts=(BLIZZARD,)) -> Build:
        return Build(
            character=_chongyun(vodya_present, noble_present,
                                shenhe_present, constellation),
            constellation=constellation,
            weapon=weapon,
            artifacts=tuple(artifacts),
            extra_stats=stats_with_preset(CHONGYUN_MAIN_STATS),
            time=CHONGYUN_TIME,
        )

    def make_team(name: str = "", chongyun_c: int = 6) -> Team:
        builds = [chongyun_build(chongyun_c)]
        for support in order:
            character = _support_character(
                support, supports, shares.get(support, 0.0))
            character = _postprocess_support(character, noble_present)
            if shenhe_present and support in _SHENHE_RECIPIENTS:
                character = replace(
                    character,
                    sources=_tag_shenhe_support(character.sources))
            artifact, weapon = gear[support]
            preset = (STANDART_SUBSTAT_FULL_HP_PRESET
                      if support == VODYANITSA_NAME else None)
            extra_stats = (stats_with_preset(SUPPORT_MAIN_STATS[support],
                                              preset=preset)
                           if preset is not None
                           else stats_with_preset(
                               SUPPORT_MAIN_STATS[support]))
            builds.append(Build(
                character=character,
                constellation=SUPPORT_CONSTELLATION[support],
                weapon=weapon,
                artifacts=(artifact,),
                extra_stats=extra_stats,
                time=SUPPORT_TIME[support],
            ))
        return Team(
            name=name or base_name,
            builds=builds,
            enemy=enemy(),
            rotation=rotation_text,
            config=Config(),
            dd=CHONGYUN_NAME,
        )

    def all_teams() -> Dict[str, Team]:
        return {base_name: make_team(base_name)}

    def team_name() -> str:
        return base_name

    times = {
        CHONGYUN_NAME: CHONGYUN_TIME,
        **{support: SUPPORT_TIME[support] for support in order},
    }
    return {
        "SUPPORTS": supports,
        "SLUG": "_".join(SUPPORT_SLUG[s] for s in supports),
        "TIMES": times,
        "ROTATION": rotation_text,
        "TEAM_BUFFS": (),
        "VARIANTS": ({},),
        "BASE_NAME": base_name,
        "NAME": base_name,
        "team_name": team_name,
        "make_team": make_team,
        "all_teams": all_teams,
        "enemy": enemy,
        "chongyun_build": chongyun_build,
        "CHONGYUN_TIME": CHONGYUN_TIME,
        "SUPPORT_ARTIFACTS": {
            name: artifact for name, (artifact, _) in gear.items()
        },
        "ROTATION_ORDER": order,
        "VODYA_SHARES": shares,
    }


def make_module(supports: Sequence[str]) -> dict:
    return module_for(supports)


def _family_allowed(supports: frozenset[str]) -> bool:
    # Ручной отряд из WIP уже занимает папку с другим порядком слагов.
    if supports == frozenset({PING_NAME, QING_NAME, VODYANITSA_NAME}):
        return False
    # Эскоффье — только в отрядах, где все персонажи крио/гидро.
    if ESCOFFIER_NAME in supports:
        return supports <= frozenset(
            {PING_NAME, QING_NAME, VODYANITSA_NAME, SHENHE_NAME,
             ESCOFFIER_NAME})
    return True


FAMILY = TeamFamily(
    key="chongyun_dd",
    title="Чун Юнь (ДД)",
    prefix="chongyun_",
    pool=SUPPORT_ORDER,
    support_order=SUPPORT_ORDER,
    support_slug=SUPPORT_SLUG,
    allowed=_family_allowed,
)
