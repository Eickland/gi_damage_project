"""Боевая карточка отряда: статы в окне максимума баффов и сабстаты.

Модуль читает готовые :class:`~gi_damage.core.engine.TeamResult` и
:class:`~gi_damage.core.engine.StatResolver`, поэтому ничего не пересчитывает
заново. На выходе — компактный JSON для сервера ``gi_web``: один отряд,
четыре персонажа, статы «в бою» и полезные сабстаты артефактов.

Ключевое решение: для каждого персонажа берётся состояние (набор тегов
окна), в котором на него действует БОЛЬШЕ ВСЕГО баффов из его ротации.
Это компромисс: показывать статы в каждом окне — огромная таблица, а
показывать «голую» базу — неинтересно. Если у всех персонажей окно
совпало, оно выводится одно на отряд.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Iterable, List, Mapping, Sequence, Tuple

from ..core.engine import StatResolver, Team, TeamResult
from ..core.sources import (LUNAR_MODELS, STELLAR_CONDUCT, STELLAR_SWIRL,
                            DamageSource)
from ..core.stats import S, Stats
from ..data import artifacts_presets as _preset_data
from .icons import IconStore

# --------------------------------------------------------------------------- #
#  Подписи                                                                     #
# --------------------------------------------------------------------------- #
ELEMENT_RU: Dict[str, str] = {
    "anemo": "Анемо",
    "geo": "Гео",
    "electro": "Электро",
    "dendro": "Дендро",
    "hydro": "Гидро",
    "pyro": "Пиро",
    "cryo": "Крио",
    "physical": "Физический",
}

TAG_RU: Dict[str, str] = {
    "on_field": "на поле",
    "off_field": "вне поля",
    "instructor": "Инструктор",
    "cats_tail": "C6 Дионы",
    "seven_sacred": "C6 Ци Ци",
    "sucrose_passive": "пассивка Сахарозы",
    "vv_cryo": "Изумрудная тень (крио)",
    "vv_pyro": "Изумрудная тень (пиро)",
    "vv_hydro": "Изумрудная тень (гидро)",
    "vv_electro": "Изумрудная тень (электро)",
    "offensive_directive": "Offensive Directive",
    "noble": "Знать 4ч",
    "elegy": "Элегия",
    "ttds_half": "Эпос (половина)",
    "ttds_full": "Эпос",
    "dreamdrifter": "Дрейф грёз",
    "frostglow": "Морозное сияние",
    "armed_for_action": "Armed for Action",
    "pactsworn_pathclearer": "Pactsworn Pathclearer",
    "vodya_lead": "Lead Vocal",
    "vodya_chorus": "Chorus",
    "aubade_special": "Рассветная песнь",
    "nightingale_song": "Nightingale's Song",
    "pale_hymn": "Pale Hymn",
    "field_catalog": "Field Catalog",
    "guidance_of_theosis": "Guidance of Theosis",
    "wriothesley_c1": "C1 Ризли",
    "danika_c2": "C2 Даники",
    "valera_c6": "C6 Валеры",
    "moonsign": "Зарождающееся сияние",
    "moon_omen": "Лунное знамение",
    "witchcraft_coven": "Шабаш",
    "paramita_papilio": "Путеводитель по загробной жизни",
    "faction_nodkrai": "Нодкрай",
    "faction_witchcraft": "Ведьмовство",
    "faction_liyue": "Ли Юэ",
    "faction_natlan": "Натлан",
    "stellar_conduct": "звёздный проводник",
    "stellar_swirl": "звёздное рассеивание",
    "elemental": "обычный",
}

#: Порядок тегов в подписи окна: сначала «где», потом баффы.
TAG_ORDER = (
    "on_field", "off_field", "instructor", "noble", "elegy",
    "ttds_full", "ttds_half",
    "vv_cryo", "vv_pyro", "vv_hydro", "vv_electro",
    "sucrose_passive", "cats_tail", "seven_sacred",
    "offensive_directive", "dreamdrifter", "frostglow",
    "armed_for_action", "pactsworn_pathclearer", "vodya_lead",
    "vodya_chorus", "aubade_special",
    "paramita_papilio",
    "moonsign", "moon_omen", "witchcraft_coven",
)

SUBSTAT_LABELS: Dict[str, str] = {
    S.ATK_PCT: "АТК%",
    S.HP_PCT: "НР%",
    S.DEF_PCT: "ЗЩ%",
    S.FLAT_ATK: "АТК",
    S.FLAT_HP: "НР",
    S.FLAT_DEF: "ЗЩ",
    S.BASE_EM: "МС",
    S.CRIT_VALUE: "крит",
}

#: Порядок показа сабстатов в карточке.
SUBSTAT_ORDER = (
    S.ATK_PCT, S.FLAT_ATK,
    S.HP_PCT, S.FLAT_HP,
    S.DEF_PCT, S.FLAT_DEF,
    S.BASE_EM,
    S.CRIT_VALUE,
)

#: Сколько «роллов» в одном значении стата.
ROLL_UNIT: Dict[str, float] = {
    S.ATK_PCT: 0.049,
    S.HP_PCT: 0.049,
    S.DEF_PCT: 0.062,
    S.FLAT_ATK: 16.5,
    S.FLAT_HP: 250.0,
    S.FLAT_DEF: 19.6,
    S.BASE_EM: 20.0,
    S.CRIT_VALUE: 0.066,
}

#: Главные статы: (значение одного стата, максимум штук).
MAIN_STAT: Dict[str, Tuple[float, int]] = {
    S.ATK_PCT: (0.466, 3),
    S.HP_PCT: (0.466, 3),
    S.DEF_PCT: (0.583, 3),
    S.BASE_EM: (187.0, 3),
    S.CRIT_VALUE: (0.622, 1),
}

#: Фиксированные главные статы цветка/пера, которые всегда есть в пресете.
FIXED_MAIN: Dict[str, float] = {
    S.FLAT_ATK: 311.0,
    S.FLAT_HP: 4780.0,
    S.FLAT_DEF: 0.0,
}

PCT_KEYS = {
    S.ATK_PCT, S.HP_PCT, S.DEF_PCT, S.EM_PCT,
    S.CRIT_RATE, S.CRIT_DMG, S.CRIT_VALUE,
    S.DMG_BONUS, S.SSW_BONUS, S.SSW_BASE_INC,
    S.SC_BONUS, S.SC_BASE_INC,
    S.LUNAR_BONUS, S.LUNAR_BASE_INC,
    S.REACTION_BONUS,
    S.ELEVATION, S.RES_REDUCTION, S.DEF_IGNORE,
}

PCT_PREFIXES = (
    S.DMG_BONUS, S.SSW_BONUS, S.SSW_BASE_INC,
    S.SC_BONUS, S.SC_BASE_INC,
    S.LUNAR_BONUS, S.LUNAR_BASE_INC,
    S.REACTION_BONUS,
    S.ELEVATION, S.RES_REDUCTION, S.DEF_IGNORE,
    S.CRIT_RATE, S.CRIT_DMG, S.CRIT_VALUE,
)

BASE_LABELS: Dict[str, str] = {
    S.BASE_ATK: "Базовая АТК",
    S.ATK_PCT: "АТК%",
    S.FLAT_ATK: "Плоская АТК",
    S.BASE_HP: "Базовое НР",
    S.HP_PCT: "НР%",
    S.FLAT_HP: "Плоское НР",
    S.BASE_DEF: "Базовая ЗЩ",
    S.DEF_PCT: "ЗЩ%",
    S.FLAT_DEF: "Плоская ЗЩ",
    S.BASE_EM: "МС",
    S.EM_PCT: "МС%",
    S.FLAT_EM: "Плоское МС",
    S.CRIT_RATE: "Шанс крита",
    S.CRIT_DMG: "Крит. урон",
    S.CRIT_VALUE: "Крит-вэлью",
    S.DMG_BONUS: "Бонус урона",
    S.SSW_BONUS: "Бонус звёздного рассеивания",
    S.SSW_BASE_INC: "Базовый урон реакции (SSW)",
    S.SC_BONUS: "Бонус звёздного проводника",
    S.SC_BASE_INC: "Базовый урон реакции (SC)",
    S.LUNAR_BONUS: "Бонус лунных реакций",
    S.LUNAR_BASE_INC: "Базовый урон реакции (Lunar)",
    S.REACTION_BONUS: "Бонус усиливающих реакций",
    S.ELEVATION: "Возвышение",
    S.FLAT_BASE_DMG: "Доп. базовый урон",
    S.FLAT_DMG: "Плоский бонус урона",
    S.RES_REDUCTION: "Снижение сопр.",
    S.DEF_IGNORE: "Игнор защиты",
}

CORE_ORDER = (
    S.BASE_HP, S.HP_PCT, S.FLAT_HP,
    S.BASE_ATK, S.ATK_PCT, S.FLAT_ATK,
    S.BASE_DEF, S.DEF_PCT, S.FLAT_DEF,
    S.BASE_EM, S.EM_PCT, S.FLAT_EM,
    S.CRIT_RATE, S.CRIT_DMG, S.CRIT_VALUE,
)
BONUS_ORDER = (
    S.DMG_BONUS, S.SSW_BONUS, S.SSW_BASE_INC,
    S.SC_BONUS, S.SC_BASE_INC,
    S.LUNAR_BONUS, S.LUNAR_BASE_INC,
    S.REACTION_BONUS,
    S.ELEVATION, S.FLAT_BASE_DMG, S.FLAT_DMG,
)
SUPPORT_ORDER = (S.RES_REDUCTION, S.DEF_IGNORE)


# --------------------------------------------------------------------------- #
#  Форматирование                                                              #
# --------------------------------------------------------------------------- #
def fmt_num(x: float) -> str:
    """Целое с неразрывными пробелами: 249 743."""
    return f"{x:,.0f}".replace(",", "\u00a0")


def fmt_pct(x: float, digits: int = 1) -> str:
    """Доля -> проценты с запятой: 0.466 -> «46,6%»."""
    text = f"{x * 100:.{digits}f}%"
    return text.replace(".", ",")


def _signed(text: str) -> str:
    return text if text.startswith("-") else "+" + text


def _row(label: str, value: float, base: float, kind: str,
         hint: str = "") -> dict:
    if kind == "pct":
        shown, base_shown = fmt_pct(value), fmt_pct(base)
        delta = _signed(fmt_pct(value - base)) if abs(value - base) >= 0.0005 else ""
    else:
        shown, base_shown = fmt_num(value), fmt_num(base)
        delta = _signed(fmt_num(value - base)) if abs(value - base) >= 0.5 else ""
    return {"label": label, "value": shown, "base": base_shown,
            "delta": delta, "hint": hint}


def _stat_value_text(key: str, value: float) -> str:
    if key in PCT_KEYS or key.startswith(PCT_PREFIXES):
        return fmt_pct(value)
    return fmt_num(value)


def _stat_label(key: str) -> str:
    head, _, tail = key.partition(".")
    label = BASE_LABELS.get(head, head)
    if tail:
        tags = " · ".join(TAG_RU.get(t, ELEMENT_RU.get(t, t))
                          for t in tail.split("."))
        return f"{label} ({tags})"
    return label


def _stat_order(key: str) -> Tuple[int, str, str]:
    head = key.split(".", 1)[0]
    for group, order in ((0, CORE_ORDER), (1, BONUS_ORDER), (2, SUPPORT_ORDER)):
        if head in order:
            return (group, f"{order.index(head):02d}", key)
    return (3, "99", key)


# --------------------------------------------------------------------------- #
#  Сабстаты                                                                    #
# --------------------------------------------------------------------------- #
#: Все известные пресеты сабстатов из data/artifacts_presets.py.
SUBSTAT_PRESETS: Dict[str, Mapping[str, float]] = {
    name: value for name, value in vars(_preset_data).items()
    if "SUBSTAT_PRESET" in name and isinstance(value, dict)
}


def _main_slots(residual: Mapping[str, float]) -> float | None:
    """Сколько главных статов в остатке и насколько они «типичные».

    Возвращает штраф за нестандартные значения (чем меньше, тем лучше)
    либо None, если остаток не похож на главные статы.
    """
    slots = 0
    penalty = 0.0
    for key, value in residual.items():
        if abs(value) < 1e-6:
            continue
        if key in (S.ATK_PCT, S.HP_PCT):
            n = int(round(value / 0.466))
            if not 1 <= n <= 3:
                return None
            slots += n
            penalty += abs(value - n * 0.466)
        elif key == S.DEF_PCT:
            n = int(round(value / 0.583))
            if not 1 <= n <= 3:
                return None
            slots += n
            penalty += abs(value - n * 0.583)
        elif key == S.BASE_EM:
            n = int(round(value / 187.0))
            if not 1 <= n <= 3:
                return None
            slots += n
            penalty += abs(value - n * 187.0)
        elif key == S.CRIT_VALUE:
            if value > 0.7:
                return None
            slots += 1
            penalty += min(abs(value - 0.622), abs(value - 0.311))
        elif key.startswith(S.DMG_BONUS + "."):
            if value > 0.55:
                return None
            slots += 1
            penalty += abs(value - 0.466)
        else:
            # Плоские статы цветка/пера уже входят в пресет; лишние —
            # значит, это не стандартный пресет.
            return None
    if slots > 3:
        return None
    return penalty


def detect_substat_preset(extra_stats: Mapping[str, float]) -> Tuple[str, Mapping[str, float]] | None:
    """Найти пресет, из которого собраны ``extra_stats``.

    В ``extra_stats`` лежат пресет + главные статы. Перебираем известные
    пресеты и смотрим, похож ли остаток на 1–3 главных стата. Это точнее,
    чем делить каждый ключ по отдельности: главные статы бывают
    нестандартными (например, АТК% 44.6% у Фарузан).
    """
    best: Tuple[Tuple[float, float, int, str], str, Mapping[str, float]] | None = None
    for name, preset in SUBSTAT_PRESETS.items():
        residual: Dict[str, float] = {}
        fits = True
        for key in set(extra_stats) | set(preset):
            rest = extra_stats.get(key, 0.0) - preset.get(key, 0.0)
            if rest < -1e-6:
                fits = False
                break
            if abs(rest) > 1e-6:
                residual[key] = rest
        if not fits:
            continue
        penalty = _main_slots(residual)
        if penalty is None or penalty > 0.75:
            continue
        score = (round(penalty, 3), len(residual), -sum(preset.values()), name)
        if best is None or score < best[0]:
            best = (score, name, preset)
    if best is None:
        return None
    return best[1], best[2]


def _counts_from_preset(extra_stats: Mapping[str, float]) -> Dict[str, int] | None:
    """Количество роллов по найденному пресету."""
    found = detect_substat_preset(extra_stats)
    if found is None:
        return None
    _, preset = found
    counts: Dict[str, int] = {}
    for key, value in preset.items():
        if key in ROLL_UNIT and value:
            value = value - FIXED_MAIN.get(key, 0.0)
            counts[key] = max(0, int(round(value / ROLL_UNIT[key])))
    return counts


def _decompose_counts(extra_stats: Mapping[str, float]) -> Dict[str, int]:
    """Запасной путь: разложить каждый ключ отдельно по числу главных статов."""
    out: Dict[str, int] = {}
    for key, unit in ROLL_UNIT.items():
        total = extra_stats.get(key, 0.0) - FIXED_MAIN.get(key, 0.0)
        if total <= 0:
            continue
        best: Tuple[float, int, float] | None = None
        if key in MAIN_STAT:
            main_unit, max_count = MAIN_STAT[key]
            for n in range(max_count + 1):
                rolls = (total - n * main_unit) / unit
                if rolls < -0.05 or rolls > 36.5:
                    continue
                error = abs(rolls - round(rolls))
                candidate = (error, -n, rolls)
                if best is None or candidate < best:
                    best = candidate
        else:
            best = (0.0, 0, total / unit)
        if best is not None and best[0] <= 0.2:
            out[key] = max(0, int(round(best[2])))
    return out


def substat_counts(extra_stats: Mapping[str, float]) -> Dict[str, int]:
    """Количество роллов сабстатов в сборке.

    Сначала пробуем опознать стандартный пресет (их всего несколько),
    иначе раскладываем ключи по отдельности.
    """
    preset_counts = _counts_from_preset(extra_stats)
    if preset_counts is not None:
        return preset_counts
    return _decompose_counts(extra_stats)


def _useful_substat_keys(build, team: Team) -> set:
    keys = {S.CRIT_VALUE}
    scalings = set()
    models = set()
    for source in build.all_sources():
        scalings.add(source.scaling)
        for stat, _ in source.extra_scaling:
            scalings.add(stat)
        models.add(source.model)
    if team.reactions or any(m in (STELLAR_SWIRL, STELLAR_CONDUCT) or m in LUNAR_MODELS
                             for m in models):
        keys.update({S.BASE_EM, S.FLAT_EM})
    if "atk" in scalings:
        keys.update({S.ATK_PCT, S.FLAT_ATK})
    if "hp" in scalings:
        keys.update({S.HP_PCT, S.FLAT_HP})
    if "def" in scalings:
        keys.update({S.DEF_PCT, S.FLAT_DEF})
    if "em" in scalings:
        keys.update({S.BASE_EM, S.FLAT_EM})
    keys.update(build.character.support_stats)
    return keys


def substats_for(build, team: Team) -> dict:
    counts = substat_counts(build.extra_stats)
    useful_keys = _useful_substat_keys(build, team)
    items = [
        {"key": key, "label": SUBSTAT_LABELS[key], "count": counts[key],
         "useful": key in useful_keys}
        for key in SUBSTAT_ORDER if counts.get(key)
    ]
    total = sum(counts.values())
    useful = sum(count for key, count in counts.items() if key in useful_keys)
    return {
        "useful": useful,
        "total": total,
        "dead": max(0, total - useful),
        "items": items,
    }


# --------------------------------------------------------------------------- #
#  Состояния и статы                                                           #
# --------------------------------------------------------------------------- #
def team_states(team: Team) -> List:
    """Все состояния, встречающиеся в ротации отряда."""
    states = set()
    for build in team.builds:
        for source in build.all_sources():
            for occurrence in source.occurrences:
                if occurrence.count:
                    states.add(occurrence.state)
        states.add(frozenset({build.effective_field()}))
    for event in team.reactions:
        for build in team.builds:
            st = frozenset(
                {event.field_override.get(build.name, build.effective_field())}
                | set(event.tags)
                | (set(event.trigger_tags) if build.name == event.trigger else set())
                | set(event.char_tags.get(build.name, ()))
            )
            states.add(st)
    return sorted(states, key=lambda st: (len(st), tuple(sorted(st))))


def max_buff_state(team: Team, resolver: StatResolver, character: str,
                   states: Iterable) -> Tuple:
    """Состояние с максимумом действующих на персонажа баффов."""
    best = None
    for st in states:
        active = resolver.active_buffs(character, st)
        key = (len(active), len(st), tuple(sorted(st)))
        if best is None or key > best[0]:
            best = (key, st, active)
    assert best is not None
    return best[1], best[2]


def _tag_label(tag: str) -> str:
    return TAG_RU.get(tag, tag.replace("_", " "))


#: Теги, которые имеют смысл только при конкретном персонаже в отряде.
TAG_OWNERS: Dict[str, set] = {
    "seven_sacred": {"Ци Ци"},
    "sucrose_passive": {"Сахароза"},
    "cats_tail": {"Диона", "Ци Ци"},
    "dreamdrifter": {"Мидзуки"},
    "frostglow": {"Крио ГГ"},
    "armed_for_action": {"Весна"},
    "pactsworn_pathclearer": {"Сайно"},
    "vodya_lead": {"Водяница"},
    "vodya_chorus": {"Водяница"},
    "vodya_lead_elem": {"Водяница"},
    "nightingale_song": {"Иллуги"},
    "pale_hymn": {"Лаума"},
    "field_catalog": {"Линея"},
    "guidance_of_theosis": {"Николь"},
    "wriothesley_c1": {"Ризли"},
    "danika_c2": {"Даника"},
}


def _tag_visible(tag: str, team: Team) -> bool:
    # Метка фракции — свойство персонажа, а не окно ротации: в подписи окна
    # она только дублирует карточку персонажа.
    if tag.startswith("faction_"):
        return False
    owners = TAG_OWNERS.get(tag)
    if not owners:
        return True
    names = {build.name for build in team.builds}
    return bool(owners & names)


def _tag_label_for_team(tag: str, team: Team) -> str:
    if tag == "cats_tail":
        names = {build.name for build in team.builds}
        if "Диона" in names:
            return "C6 Дионы"
        if "Ци Ци" in names:
            return "C6 Ци Ци"
    return _tag_label(tag)


def window_label(st, team: Team | None = None) -> str:
    if not st:
        return "—"
    tags = sorted(st, key=lambda tag: (TAG_ORDER.index(tag) if tag in TAG_ORDER else 999, tag))
    # В «Лунном знамении» тег «Зарождающегося сияния» уже не показываем:
    # он остаётся в состоянии только для накопительных requires.
    if "moon_omen" in tags:
        tags = [tag for tag in tags if tag != "moonsign"]
    if team is not None:
        tags = [tag for tag in tags if _tag_visible(tag, team)]
    return " · ".join(_tag_label_for_team(tag, team) if team is not None
                      else _tag_label(tag) for tag in tags)


def _primary_source(build, result: TeamResult) -> DamageSource | None:
    char_result = result.characters.get(build.name)
    if char_result is None or not char_result.hits:
        return None
    by_source = char_result.by_source()
    if not by_source:
        return None
    name = max(by_source.items(), key=lambda kv: kv[1])[0]
    for source in build.all_sources():
        if source.name == name:
            return source
    return None


def _crit_pair(stats: Stats, tags: Sequence[str],
               mode: str = "balance") -> Tuple[float, float, bool]:
    """КШ/КУ. В режиме balance крит задан крит-вэлью.

    Базовое распределение — 5% КШ и 50% КУ; остаток крит-вэлью делится 1:2
    (1 пункт КШ стоит 2 пункта CV). Если расчётный КШ упирается в 100%,
    избыток не выбрасывается: он переводится в КУ так, чтобы крит-вэлью
    сохранился (КУ = CV − 2 × КШ).
    """
    cv = stats.crit_value(*tags)
    crit_rate = stats.crit_rate(*tags)
    crit_dmg = stats.crit_dmg(*tags)
    balance = mode in ("balance", "cv_sq_8", "cv_minus_1")
    if (balance or (crit_rate <= 1e-12 and crit_dmg <= 1e-12)) and cv > 0:
        extra = max(0.0, cv - 0.6)
        crit_rate = 0.05 + extra / 4.0
        crit_dmg = 0.50 + extra / 2.0
        if crit_rate > 1.0:
            crit_rate = 1.0
            crit_dmg = max(0.0, cv - 2.0 * crit_rate)
        return crit_rate, crit_dmg, True
    return min(1.0, crit_rate + 0.05), crit_dmg + 0.50, False


def _stat_rows(base: Stats, combat: Stats, tags: Sequence[str],
               crit_mode: str = "balance") -> List[dict]:
    rows = [
        _row("НР", combat.hp, base.hp, "num", "Здоровье: база × (1 + НР%) + плоское"),
        _row("АТК", combat.atk, base.atk, "num", "Атака: база × (1 + АТК%) + плоская"),
        _row("ЗЩ", combat.defense, base.defense, "num", "Защита: база × (1 + ЗЩ%) + плоская"),
        _row("МС", combat.em, base.em, "num", "Мастерство стихий"),
    ]

    cv, base_cv = combat.crit_value(*tags), base.crit_value(*tags)
    rows.append(_row("Крит-вэлью", cv, base_cv, "pct", "2 × шанс крита + крит. урон"))
    crit_rate, crit_dmg, derived = _crit_pair(combat, tags, crit_mode)
    base_crit_rate, base_crit_dmg, _ = _crit_pair(base, tags, crit_mode)
    rows.append(_row("≈ Шанс крита" if derived else "Шанс крита",
                     crit_rate, base_crit_rate, "pct",
                     "Оценка из крит-вэлью: КШ до 100%, остаток в КУ" if derived
                     else "С учётом базовых 5%"))
    rows.append(_row("≈ Крит. урон" if derived else "Крит. урон",
                     crit_dmg, base_crit_dmg, "pct",
                     "Оценка из крит-вэлью: КШ до 100%, остаток в КУ" if derived
                     else "С учётом базовых 50%"))

    element_label = ELEMENT_RU.get(tags[0], tags[0]) if tags else "—"
    model = tags[2] if len(tags) > 2 else "elemental"

    # В основной таблице — только те бонусы, которые реально входят в
    # формулу главного удара. Остальные остаются в «Все статы».
    if model == STELLAR_CONDUCT:
        bonus_rows = (("Бонус звёздного проводника", S.SC_BONUS),
                      ("Базовый урон реакции (SC)", S.SC_BASE_INC))
    elif model == STELLAR_SWIRL:
        bonus_rows = (("Бонус звёздного рассеивания", S.SSW_BONUS),
                      ("Базовый урон реакции (SSW)", S.SSW_BASE_INC))
    elif model in LUNAR_MODELS:
        bonus_rows = (("Бонус лунных реакций", S.LUNAR_BONUS),
                      ("Базовый урон реакции (Lunar)", S.LUNAR_BASE_INC))
    else:
        bonus_rows = (("Бонус урона", S.DMG_BONUS),)

    for label, key in bonus_rows:
        value = combat._tagged_sum(key, tags)
        base_value = base._tagged_sum(key, tags)
        if abs(value) > 1e-9 or abs(base_value) > 1e-9:
            shown_label = (f"{label} ({element_label})"
                           if key == S.DMG_BONUS else label)
            rows.append(_row(shown_label, value, base_value, "pct"))

    for element in sorted({tags[0]} if tags else set()):
        value = combat.res_reduction(element)
        base_value = base.res_reduction(element)
        if abs(value) > 1e-9 or abs(base_value) > 1e-9:
            rows.append(_row(f"Снижение сопр. ({ELEMENT_RU.get(element, element)})",
                             value, base_value, "pct"))

    for label, getter in (
        ("Игнор защиты", "def_ignore"),
        ("Возвышение", "elevation"),
    ):
        value = getattr(combat, getter)(*tags)
        base_value = getattr(base, getter)(*tags)
        if abs(value) > 1e-9 or abs(base_value) > 1e-9:
            rows.append(_row(label, value, base_value, "pct"))

    flat_base = combat.flat_base_dmg(*tags)
    base_flat_base = base.flat_base_dmg(*tags)
    if abs(flat_base) > 1e-9 or abs(base_flat_base) > 1e-9:
        rows.append(_row("Доп. базовый урон", flat_base, base_flat_base, "num",
                         "Плоская добавка к базе удара"))

    return rows


def _all_stats(base: Stats, combat: Stats) -> List[dict]:
    rows = []
    for key, value in combat.data.items():
        if not value:
            continue
        base_value = base.get(key)
        value_text = _stat_value_text(key, value)
        base_text = _stat_value_text(key, base_value) if base_value else ""
        if base_text == value_text:
            base_text = ""
        rows.append({
            "key": key,
            "label": _stat_label(key),
            "value": value_text,
            "base": base_text,
        })
    rows.sort(key=lambda row: _stat_order(row["key"]))
    return rows


# --------------------------------------------------------------------------- #
#  Сборка карточки                                                             #
# --------------------------------------------------------------------------- #
def _buff_labels(active: Sequence[Tuple[str, object]], limit: int = 8) -> Tuple[List[str], int]:
    labels: List[str] = []
    seen = set()
    for owner, buff in active:
        label = getattr(buff, "source", "") or f"{_stat_label(buff.stat)} ({owner})"
        if label in seen:
            continue
        seen.add(label)
        labels.append(label)
    return labels[:limit], max(0, len(labels) - limit)


def build_character(team: Team, build, result: TeamResult,
                    resolver: StatResolver, states, store: IconStore) -> dict:
    state, active = max_buff_state(team, resolver, build.name, states)
    base = build.base_stats()
    combat = resolver.stats(build.name, state)
    source = _primary_source(build, result)
    tags = source.tags() if source is not None else (build.element,)

    char_result = result.characters[build.name]
    damage = char_result.total
    share = damage / result.dpr if result.dpr else 0.0
    buff_labels, buff_more = _buff_labels(active)
    shown_state = resolver.effective_state(build.name, state)

    portrait = store.data_uri("characters", build.character.name) or ""
    weapon = build.weapon.name if build.weapon is not None else ""
    refinement = build.weapon.refinement if build.weapon is not None else 0

    return {
        "name": build.name,
        "element": build.element,
        "element_label": ELEMENT_RU.get(build.element, build.element),
        "faction": build.character.faction,
        "role": "ДД" if build.name == team.dd_name() else "саппорт",
        "level": build.character.level,
        "constellation": build.constellation,
        "weapon": weapon,
        "refinement": refinement,
        "artifacts": [artifact.name for artifact in build.artifacts],
        "portrait": portrait,
        "initials": build.name[:2],
        "damage": damage,
        "share": share,
        "buffs": len(active),
        "buff_list": buff_labels,
        "buff_more": buff_more,
        "window": window_label(shown_state, team),
        "window_tags": sorted(shown_state),
        "stats": _stat_rows(base, combat, tags, build.effective_crit_mode()),
        "all_stats": _all_stats(base, combat),
        "substats": substats_for(build, team),
    }


def build_team_card(team_id: str, team: Team,
                    store: IconStore | None = None,
                    result: TeamResult | None = None) -> dict:
    store = store or IconStore()
    result = result or team.compute()
    resolver = team.stat_resolver()
    states = team_states(team)
    factions = team.faction_state()

    characters = [build_character(team, build, result, resolver, states, store)
                  for build in team.builds]
    windows = {character["window"] for character in characters}
    common = len(windows) == 1
    rotation = result.rotation or ""
    if "не знаю" in rotation.lower():
        rotation = ""

    return {
        "id": team_id,
        "name": result.team_name,
        "short_name": " · ".join(character["name"] for character in characters),
        "dps": result.dps,
        "dpr": result.dpr,
        "rotation_time": result.rotation_time,
        "rotation": rotation,
        "dd": team.dd_name(),
        "window": characters[0]["window"] if common else "",
        "window_common": common,
        "factions": dict(factions.counts),
        "resonances": list(factions.labels()),
        "characters": characters,
    }


def build_cards(items: Sequence[Tuple[str, Team]], title: str = "Боевые карточки отрядов",
                store: IconStore | None = None,
                results: Mapping[str, TeamResult] | None = None) -> dict:
    store = store or IconStore()
    results = results or {}
    return {
        "title": title,
        "generated": datetime.now().astimezone().isoformat(timespec="seconds"),
        "teams": [build_team_card(team_id, team, store, results.get(team_id))
                  for team_id, team in items],
    }


def save_cards(cards: Mapping, path: str | Path) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(cards, ensure_ascii=False, separators=(",", ":")),
                    encoding="utf-8")
    return path
