"""
Реакции: наносящие урон сами по себе и усиливающие (Amplifying).

Для урон-реакций (звёздное рассеивание, лунные) модель общая:
реакция = базовый урон × базовый множитель × множители получателя,
посчитанные ДЛЯ КАЖДОГО персонажа отряда, а затем распределённые по долям.

Распределение (из официальной таблицы):
    Итоговый урон = 3/5 · «главный» + 3/10 · второй + 1/20 · третий + 1/20 · четвёртый

    * для анемо-рассеивания «главный» — персонаж, вызвавший реакцию (анемо);
    * для детонации вихря «главный» — сильнейший из крио-персонажей;
    * остальные сортируются по убыванию их собственного урона реакции.

Усиливающие реакции (Melt / Vaporize) отдельного урона не наносят: их
множитель приписывается к конкретному удару (`DamageSource.amplifying`
или `Occurrence.amplifying`) и умножает его урон. Формула — в
`formulas.amplifying_multiplier`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence, Tuple, Mapping

from .buffs import State, state
from .formulas import (SSW_ANEMO_MULTIPLIER, SSW_VORTEX_MULTIPLIER,
                       STELLAR_SWIRL_BASE_DMG, LUNAR_REACTION_MULTIPLIER)

#: Доли распределения урона реакции по персонажам отряда
DEFAULT_WEIGHTS: Tuple[float, ...] = (3 / 5, 3 / 10, 1 / 20, 1 / 20)

#: Модели реакций
REACTION_SSW = "stellar_swirl"
REACTION_LUNAR_CRYSTALLIZE = "lunar_crystallize"
REACTION_LUNAR_CHARGED = "lunar_charged"

# --------------------------------------------------------------------------- #
#  Усиливающие реакции (Amplifying: Melt / Vaporize)                           #
# --------------------------------------------------------------------------- #
#: Melt: пиро по крио (×2) или крио по пиро (×1.5).
REACTION_MELT = "melt"
#: Vaporize: гидро по пиро (×2) или пиро по гидро (×1.5).
REACTION_VAPORIZE = "vaporize"
#: Общий тег усиливающих реакций — для ключей вида "reaction_bonus.amplifying".
AMPLIFYING = "amplifying"
AMPLIFYING_REACTIONS = (REACTION_MELT, REACTION_VAPORIZE)

#: Базовый множитель по (реакция, стихия удара-триггера).
AMPLIFYING_BASE_MULTIPLIER = {
    (REACTION_MELT, "pyro"): 2.0,       # пиро по крио
    (REACTION_MELT, "cryo"): 1.5,       # крио по пиро (обратный Melt)
    (REACTION_VAPORIZE, "hydro"): 2.0,  # гидро по пиро
    (REACTION_VAPORIZE, "pyro"): 1.5,   # пиро по гидро (обратный Vaporize)
}

#: Какая стихия уже должна быть на цели для данного направления.
AMPLIFYING_AURA = {
    (REACTION_MELT, "pyro"): "cryo",
    (REACTION_MELT, "cryo"): "pyro",
    (REACTION_VAPORIZE, "hydro"): "pyro",
    (REACTION_VAPORIZE, "pyro"): "hydro",
}

_ELEMENT_RU = {
    "pyro": "пиро", "cryo": "крио", "hydro": "гидро",
}
_REACTION_RU = {
    REACTION_MELT: "Melt",
    REACTION_VAPORIZE: "Vaporize",
}


@dataclass(frozen=True)
class AmplifyingReaction:
    """Усиливающая реакция, «приписанная» к конкретному удару.

    Такая реакция не наносит отдельного урона: она умножает урон удара,
    который её вызвал (см. formulas.amplifying_multiplier):

        ReactionMultiplier × (1 + 2.78·МС/(1400+МС) + ReactionBonus%)

    multiplier — 2.0 для прямого направления (пиро по крио, гидро по пиро)
    и 1.5 для обратного. reaction/trigger/aura нужны для отчёта и для
    тегов "reaction_bonus.melt" / "reaction_bonus.vaporize".
    """

    reaction: str
    multiplier: float
    aura: str = ""
    trigger: str = ""

    def __post_init__(self) -> None:
        if self.reaction not in AMPLIFYING_REACTIONS:
            raise ValueError(
                f"Неизвестная усиливающая реакция: {self.reaction!r}; "
                f"ожидается одна из {AMPLIFYING_REACTIONS}")
        if self.multiplier <= 0:
            raise ValueError("Множитель усиливающей реакции должен быть > 0")

    @property
    def tags(self) -> Tuple[str, ...]:
        """Теги для reaction_bonus: вид реакции и общий «amplifying»."""
        return (self.reaction, AMPLIFYING)

    @property
    def label(self) -> str:
        """Человекочитаемое направление: «Melt ×2 (пиро по крио)»."""
        name = _REACTION_RU[self.reaction]
        prefix = "Обратный " if self.multiplier < 2.0 else ""
        if self.trigger and self.aura:
            direction = (f" ({_ELEMENT_RU.get(self.trigger, self.trigger)} "
                         f"по {_ELEMENT_RU.get(self.aura, self.aura)})")
        else:
            direction = ""
        return f"{prefix}{name} ×{self.multiplier:g}{direction}"


def amplifying(reaction: str, trigger: str,
               multiplier: Optional[float] = None) -> AmplifyingReaction:
    """Создать усиливающую реакцию для удара стихией `trigger`.

    Базовый множитель берётся из направления реакции; `multiplier` можно
    задать вручную, если нужен нестандартный коэффициент.
    """
    key = (reaction, trigger)
    if key not in AMPLIFYING_BASE_MULTIPLIER:
        raise ValueError(
            f"Для {reaction!r} нет направления с триггером {trigger!r}; "
            f"допустимые: {sorted(AMPLIFYING_BASE_MULTIPLIER)}")
    base = (AMPLIFYING_BASE_MULTIPLIER[key] if multiplier is None
            else float(multiplier))
    return AmplifyingReaction(
        reaction=reaction,
        multiplier=base,
        aura=AMPLIFYING_AURA[key],
        trigger=trigger,
    )


def melt(trigger: str = "pyro",
         multiplier: Optional[float] = None) -> AmplifyingReaction:
    """Melt от удара `trigger` (по умолчанию пиро по крио — ×2)."""
    return amplifying(REACTION_MELT, trigger, multiplier)


def vaporize(trigger: str = "pyro",
             multiplier: Optional[float] = None) -> AmplifyingReaction:
    """Vaporize от удара `trigger` (по умолчанию пиро по гидро — ×1.5)."""
    return amplifying(REACTION_VAPORIZE, trigger, multiplier)


#: Готовые направления — удобно приписывать к ударам в комбо персонажа.
MELT_PYRO = melt("pyro")                    # ×2
MELT_CRYO = melt("cryo")                    # ×1.5
VAPORIZE_HYDRO = vaporize("hydro")          # ×2
VAPORIZE_PYRO = vaporize("pyro")            # ×1.5


@dataclass
class ReactionEvent:
    """Одно «срабатывание» реакции (или пачка одинаковых срабатываний).

    name        — название для отчёта
    element     — стихия урона реакции ("anemo" / "cryo"): влияет на сопротивление
    multiplier  — базовый множитель реакции (0.75 для анемо-SSW, 2 или 3 для вихря)
    trigger     — имя персонажа, вызвавшего реакцию (получает долю 3/5)
    primary_from— если trigger не задан: выбрать «главного» как сильнейшего
                  из перечисленных персонажей (или из всех персонажей стихии,
                  если передать строку-стихию, например "cryo")
    tags        — дополнительные теги состояния (например "instructor"),
                  которые добавляются к «полевому» состоянию каждого персонажа
    count       — сколько раз это происходит за ротацию
    base_dmg    — базовый урон реакции (по умолчанию 1446.85 для 90 ур.)
    res_override— заменить множитель сопротивления цели (например при C2 Мидзуки)
    weights     — доли распределения
    """

    name: str
    element: str
    multiplier: float
    trigger: Optional[str] = None
    primary_from: Optional[object] = None       # Sequence[str] | str (стихия)
    tags: Tuple[str, ...] = ()
    trigger_tags: Tuple[str, ...] = ()
    char_tags: Mapping[str, Tuple[str, ...]] = field(default_factory=dict)
    count: float = 1.0
    base_dmg: float = STELLAR_SWIRL_BASE_DMG
    res_override: Optional[float] = None
    weights: Tuple[float, ...] = DEFAULT_WEIGHTS
    #: формула: "stellar_swirl" (по умолчанию) или "lunar_crystallize"
    model: str = REACTION_SSW
    #: на поле/вне поля для отдельных персонажей в момент реакции:
    #: {"Цзы Бай": "off_field"} — реакция происходит, пока она вне поля
    field_override: Mapping[str, str] = field(default_factory=dict)
    note: str = ""


# --------------------------------------------------------------------------- #
#  Удобные конструкторы для звёздного рассеивания                              #
# --------------------------------------------------------------------------- #
def ssw_anemo(trigger: str, count: float, *tags: str, **kwargs) -> ReactionEvent:
    """Анемо-рассеивание: срабатывает при каждом триггере реакции."""
    return ReactionEvent(
        name=kwargs.pop("name", f"SSW анемо ({trigger})"),
        element="anemo",
        multiplier=SSW_ANEMO_MULTIPLIER,
        trigger=trigger,
        tags=tuple(tags),
        count=count,
        **kwargs,
    )


def ssw_vortex(stacks: int, count: float, *tags: str,
               primary_from: object = "cryo", **kwargs) -> ReactionEvent:
    """Детонация вихря (крио).

    Базовый множитель: 2 при 1–2 стаках, 3 при 3–6 стаках.
    """
    return ReactionEvent(
        name=kwargs.pop("name", f"SSW вихрь ×{stacks} стаков"),
        element="cryo",
        multiplier=SSW_VORTEX_MULTIPLIER[stacks],
        primary_from=primary_from,
        tags=tuple(tags),
        count=count,
        **kwargs,
    )


# --------------------------------------------------------------------------- #
#  Лунная кристаллизация                                                       #
# --------------------------------------------------------------------------- #
def lunar_crystallize_reaction(count: float, *tags: str, **kwargs) -> ReactionEvent:
    """Урон реакции лунной кристаллизации (Moondrift Harmony — удары Лунных клеток).

    Каждая реакция создаёт 3 клетки; за каждые 3 реакции каждая из 3 клеток
    бьёт один раз — то есть ударов клеток столько же, сколько реакций.
    count — число ударов клеток за ротацию.

    Урон считается для каждого персонажа и распределяется 60/30/5/5 по
    убыванию (главный — сильнейший, а не триггер).
    """
    return ReactionEvent(
        name=kwargs.pop("name", "Лунная кристаллизация (клетки)"),
        element=kwargs.pop("element", "geo"),
        multiplier=LUNAR_REACTION_MULTIPLIER["lunar_crystallize"],
        tags=tuple(tags),
        count=count,
        weights=kwargs.pop("weights", (0.60, 0.30, 0.05, 0.05)),
        model=REACTION_LUNAR_CRYSTALLIZE,
        **kwargs,
    )


# --------------------------------------------------------------------------- #
#  Лунный заряд                                                                #
# --------------------------------------------------------------------------- #
def lunar_charged_reaction(count: float, *tags: str, **kwargs) -> ReactionEvent:
    """Урон реакции лунного заряда (удары молний Thundercloud), электро.

        Урон = 3 × 1446.85 × (1 + Base Increase) × (1 + 6·МС/(МС+2000) + бонус)
               × Сопр. × Крит × Возвышение

    Считается для каждого персонажа и распределяется 60/30/5/5 по убыванию.
    count — число ударов за ротацию.
    """
    return ReactionEvent(
        name=kwargs.pop("name", "Лунный заряд"),
        element=kwargs.pop("element", "electro"),
        multiplier=LUNAR_REACTION_MULTIPLIER["lunar_charged"],
        tags=tuple(tags),
        count=count,
        weights=kwargs.pop("weights", (0.60, 0.30, 0.05, 0.05)),
        model=REACTION_LUNAR_CHARGED,
        **kwargs,
    )


# --------------------------------------------------------------------------- #
def distribute(per_character: Dict[str, float], primary: str,
               weights: Sequence[float] = DEFAULT_WEIGHTS) -> Dict[str, float]:
    """Распределить урон реакции по долям.

    primary получает weights[0], остальные — по убыванию их значения.
    """
    others = sorted(((v, k) for k, v in per_character.items() if k != primary),
                    key=lambda t: (-t[0], t[1]))
    result = {primary: per_character.get(primary, 0.0) * weights[0]}
    for i, (value, name) in enumerate(others, start=1):
        w = weights[i] if i < len(weights) else 0.0
        result[name] = value * w
    return result


def pick_primary(per_character: Dict[str, float], event: ReactionEvent,
                 elements: Dict[str, str]) -> str:
    """Кто получает долю 3/5."""
    if event.trigger:
        return event.trigger
    candidates: List[str]
    pf = event.primary_from
    if pf is None:
        candidates = list(per_character)
    elif isinstance(pf, str):
        candidates = [n for n, el in elements.items() if el == pf] or list(per_character)
    else:
        candidates = [n for n in pf if n in per_character] or list(per_character) # type: ignore
    return max(candidates, key=lambda n: (per_character.get(n, 0.0), n))
