"""
Фракции персонажей и их резонансы.

Фракция — необязательная метка персонажа. Она задаётся прямо в файле
персонажа и может отсутствовать:

    from ..factions import NODKRAI

    CHARACTER = Character(
        name="...",
        faction=NODKRAI,       # или не указывать faction вовсе
        ...
    )

Зачем это нужно
---------------
Число персонажей одной фракции в отряде включает «резонанс»: набор
дополнительных тегов состояния. Теги видны всем баффам, поэтому от них
могут зависеть таланты персонажа, оружие, артефакты и отрядные эффекты:

    Buff(..., requires=(MOON_OMEN,))       # только в «Лунном знамении»

Резонанс задаётся порогом (`min_members`): при достижении порога его теги
добавляются в состояние КАЖДОГО персонажа отряда. Например, у Нодкрая:

    1 персонаж  → MOONSIGN      («Зарождающееся сияние»)
    2 персонажа → MOON_OMEN     («Лунное знамение» / «Высшее сияние»)

Набор тегов накопительный: при двух персонажах Нодкрая в состоянии есть
и MOONSIGN, и MOON_OMEN. Если нужно отличить конкретного члена фракции от
остальных, используйте `Faction.member_tag` (он добавляется только самому
персонажу этой фракции).

Фракция и просветление (`Character.enlightened`) — разные признаки. Резонанс
может считать не членов фракции, а просветлённых персонажей
(`FactionResonance.counts_enlightened`). Так устроен резонанс Ли Юэ: Син Цю
и Ци Ци из Ли Юэ, но не просветлены и в резонанс не входят. Тег состояния
`ENLIGHTENED` при этом получает только просветлённый персонаж.

Фракция без записи в `FACTIONS` допустима: персонажи в ней считаются, но
никаких резонансных тегов не получают. Это удобно для заготовок.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, Mapping, Tuple

from .tags import (ENLIGHTENED, ENLIGHTENED_RESONANCE, FACTION_LIYUE,
                   FACTION_NATLAN, FACTION_NODKRAI, FACTION_WITCHCRAFT,
                   MOONSIGN, MOON_OMEN, WITCHCRAFT_COVEN)

# --------------------------------------------------------------------------- #
#  Имена фракций                                                               #
# --------------------------------------------------------------------------- #
#: Значения для `Character.faction`. Пишутся в файлах персонажей.
NODKRAI = "Нодкрай"
WITCHCRAFT = "Ведьмовство"
LIYUE = "Ли Юэ"
NATLAN = "Натлан"


# --------------------------------------------------------------------------- #
#  Описание резонанса                                                          #
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class FactionResonance:
    """Резонанс фракции, включающийся при `min_members` персонажах."""

    title: str
    min_members: int
    #: Теги, которые добавляются в состояние всех персонажей отряда.
    tags: Tuple[str, ...] = ()
    description: str = ""
    #: Считать порог по числу просветлённых персонажей (Character.enlightened),
    #: а не по числу членов фракции. Так работает резонанс Ли Юэ.
    counts_enlightened: bool = False

    def __post_init__(self) -> None:
        if self.min_members < 1:
            raise ValueError("min_members должен быть >= 1")
        if isinstance(self.tags, str):
            object.__setattr__(self, "tags", (self.tags,))
        else:
            object.__setattr__(self, "tags", tuple(self.tags))

    def active_at(self, count: int) -> bool:
        return count >= self.min_members


@dataclass(frozen=True)
class Faction:
    """Фракция: отображаемое имя, метка члена и список резонансов."""

    name: str
    #: Тег, который получает ТОЛЬКО персонаж этой фракции (не весь отряд).
    member_tag: str = ""
    #: Пороги перечисляются в любом порядке; при подсчёте берутся все
    #: резонансы, чей порог достигнут.
    resonances: Tuple[FactionResonance, ...] = ()
    note: str = ""

    def __post_init__(self) -> None:
        object.__setattr__(self, "resonances", tuple(self.resonances))

    def active_resonances(self, count: int,
                          enlightened_count: int = 0) -> Tuple[FactionResonance, ...]:
        """Активные резонансы: обычные — по `count`, просветлённые — по
        `enlightened_count`."""
        out = []
        for resonance in self.resonances:
            n = enlightened_count if resonance.counts_enlightened else count
            if resonance.active_at(n):
                out.append(resonance)
        return tuple(out)

    def tags_at(self, count: int, enlightened_count: int = 0) -> FrozenSet[str]:
        tags = set()
        for resonance in self.active_resonances(count, enlightened_count):
            tags.update(resonance.tags)
        return frozenset(tags)


# --------------------------------------------------------------------------- #
#  Реестр фракций                                                              #
# --------------------------------------------------------------------------- #
#: Нодкрай. 1 персонаж — «Зарождающееся сияние», 2+ — «Лунное знамение».
#: В «Лунном знамении» работают Moonsign-пассивки, 4 части «Серенады» и
#: «Ночи открытия неба», а также лунный резонанс от персонажей не из Нодкрая.
NODKRAI_FACTION = Faction(
    name=NODKRAI,
    member_tag=FACTION_NODKRAI,
    resonances=(
        FactionResonance(
            title="Зарождающееся сияние",
            min_members=1,
            tags=(MOONSIGN,),
            description="1 персонаж Нодкрая: доступны эффекты, которым нужен "
                        "хотя бы один Moonsign-персонаж; «Высшее сияние» "
                        "ещё не активно.",
        ),
        FactionResonance(
            title="Лунное знамение",
            min_members=2,
            tags=(MOON_OMEN,),
            description="2+ персонажа Нодкрая: работают Moonsign-пассивки, "
                        "4 части «Серенады» и «Ночи открытия неба», лунный "
                        "резонанс от персонажей не из Нодкрая.",
        ),
    ),
    note="Колумбина, Иллуги, Линея, Нефер, Лаума, Цзы Бай.",
)

#: Ведьмовство. Резонансные теги есть, но особых сетов/эффектов пока нет.
WITCHCRAFT_FACTION = Faction(
    name=WITCHCRAFT,
    member_tag=FACTION_WITCHCRAFT,
    resonances=(
        FactionResonance(
            title="Шабаш",
            min_members=2,
            tags=(WITCHCRAFT_COVEN,),
            description="2+ персонажа Ведьмовства. Эффекты фракции пока "
                        "не добавлены — тег служит заготовкой.",
        ),
    ),
    note="Сахароза, Николь. Особые сеты и эффекты пока не добавлены.",
)

#: Ли Юэ. Резонанс «Просветление» считается не по числу членов фракции,
#: а по числу просветлённых персонажей (Character.enlightened): Син Цю и
#: Ци Ци тоже из Ли Юэ, но не просветлены и в резонанс не входят.
LIYUE_FACTION = Faction(
    name=LIYUE,
    member_tag=FACTION_LIYUE,
    resonances=(
        FactionResonance(
            title="Просветление",
            min_members=2,
            tags=(ENLIGHTENED_RESONANCE,),
            description="2+ просветлённых персонажа: работает резонанс Ли Юэ.",
            counts_enlightened=True,
        ),
    ),
    note="Ху Тао, Гань Юй, Е Лань, Чжунли, Шэнь Хэ, Сянь Юнь, Мадам Пин, "
         "Цин Пин (просветлены), Син Цю и Ци Ци (не просветлены).",
)

#: Натлан. Пока только метка члена фракции; резонансов нет.
NATLAN_FACTION = Faction(
    name=NATLAN,
    member_tag=FACTION_NATLAN,
    resonances=(),
    note="Шилонен. Особые резонансы/сеты фракции пока не добавлены.",
)

#: Реестр: имя фракции -> описание. Ключи — те же строки, что в
#: `Character.faction` (см. NODKRAI / WITCHCRAFT / LIYUE / NATLAN).
FACTIONS: Dict[str, Faction] = {
    NODKRAI: NODKRAI_FACTION,
    WITCHCRAFT: WITCHCRAFT_FACTION,
    LIYUE: LIYUE_FACTION,
    NATLAN: NATLAN_FACTION,
}


# --------------------------------------------------------------------------- #
#  Состояние фракций отряда                                                    #
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class ActiveResonance:
    """Активный резонанс конкретной фракции в отряде."""

    faction: Faction
    resonance: FactionResonance
    count: int

    @property
    def title(self) -> str:
        return self.resonance.title

    @property
    def label(self) -> str:
        """«Нодкрай — Лунное знамение (2)»."""
        return f"{self.faction.name} — {self.resonance.title} ({self.count})"


@dataclass(frozen=True)
class FactionState:
    """Результат подсчёта фракций отряда."""

    #: имя фракции -> сколько персонажей этой фракции в отряде
    counts: Mapping[str, int] = field(default_factory=dict)
    #: теги, действующие на ВЕСЬ отряд
    team_tags: FrozenSet[str] = frozenset()
    #: имя персонажа -> теги, действующие только на него
    member_tags: Mapping[str, FrozenSet[str]] = field(default_factory=dict)
    #: активные резонансы (для отчётов и карточек)
    active: Tuple[ActiveResonance, ...] = ()

    @property
    def member_tag_values(self) -> FrozenSet[str]:
        out = set()
        for tags in self.member_tags.values():
            out.update(tags)
        return frozenset(out)

    def top_resonances(self) -> Tuple[ActiveResonance, ...]:
        """По одному (самому высокому) активному резонансу на фракцию.

        Теги при этом накопительные: при 2+ персонажах Нодкрая в состоянии
        есть и MOONSIGN, и MOON_OMEN, но в отчёте показывается только
        «Лунное знамение» — фактическое состояние отряда.
        """
        best: Dict[str, ActiveResonance] = {}
        for resonance in self.active:
            name = resonance.faction.name
            current = best.get(name)
            if (current is None
                    or resonance.resonance.min_members > current.resonance.min_members):
                best[name] = resonance
        return tuple(best[name] for name in sorted(best))

    def labels(self) -> Tuple[str, ...]:
        return tuple(resonance.label for resonance in self.top_resonances())


def resolve_factions(members: Mapping[str, str],
                     enlightened: Mapping[str, bool] | None = None) -> FactionState:
    """Посчитать фракции отряда.

    `members` — отображение «имя персонажа в отряде -> фракция» (пустая
    строка, если фракции нет). `enlightened` — «имя -> просветлён ли»;
    без него никто не считается просветлённым. Возвращает теги для движка
    и активные резонансы для отчётов.
    """
    enlightened = enlightened or {}
    counts: Dict[str, int] = {}
    for faction in members.values():
        if faction:
            counts[faction] = counts.get(faction, 0) + 1
    enlightened_count = sum(
        1 for name in members if enlightened.get(name, False))

    team_tags = set()
    member_tags: Dict[str, FrozenSet[str]] = {}
    active = []

    # Метки фракций и просветления — каждому персонажу отдельно.
    for name, faction_name in members.items():
        tags = set()
        faction = FACTIONS.get(faction_name) if faction_name else None
        if faction is not None and faction.member_tag:
            tags.add(faction.member_tag)
        if enlightened.get(name, False):
            tags.add(ENLIGHTENED)
        if tags:
            member_tags[name] = frozenset(tags)

    # Резонансы — по одной записи на фракцию (а не на каждого её члена).
    for faction_name, count in counts.items():
        faction = FACTIONS.get(faction_name)
        if faction is None:
            continue
        for resonance in faction.resonances:
            effective = (enlightened_count if resonance.counts_enlightened
                         else count)
            if resonance.active_at(effective):
                team_tags.update(resonance.tags)
                active.append(ActiveResonance(faction, resonance, effective))

    # Порядок резонансов — по имени фракции и порогу, чтобы отчёты были
    # стабильными.
    active.sort(key=lambda r: (r.faction.name, r.resonance.min_members,
                               r.resonance.title))
    return FactionState(
        counts=counts,
        team_tags=frozenset(team_tags),
        member_tags=member_tags,
        active=tuple(active),
    )


def faction_counts(members: Mapping[str, str]) -> Dict[str, int]:
    """Только счётчики фракций (без резонансов)."""
    counts: Dict[str, int] = {}
    for faction in members.values():
        if faction:
            counts[faction] = counts.get(faction, 0) + 1
    return counts


__all__ = [
    "NODKRAI", "WITCHCRAFT", "LIYUE", "NATLAN",
    "NODKRAI_FACTION", "WITCHCRAFT_FACTION", "LIYUE_FACTION",
    "NATLAN_FACTION",
    "Faction", "FactionResonance", "FactionState", "ActiveResonance",
    "FACTIONS", "resolve_factions", "faction_counts",
]
