"""Описание семейства отрядов, из которого растут фабричные отряды.

Каталог ``gi_damage.teams.catalog`` — единственный источник того, какие
отряды существуют. Фабрика описывает, какие составы она умеет собирать и
по какому правилу из них получается slug папки. Генератор обёрток берёт
конкретные составы только из каталога.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Callable, Iterable, Mapping, Optional, Sequence


@dataclass(frozen=True)
class TeamFamily:
    """Метаданные одного семейства фабричных отрядов."""

    key: str
    title: str
    prefix: str
    pool: tuple[str, ...]
    support_order: tuple[str, ...]
    support_slug: Mapping[str, str]
    #: Допустим ли набор саппортов; проверяется без учёта существующих папок.
    allowed: Callable[[frozenset[str]], bool]
    #: Порядок саппортов в supports/slug; по умолчанию — порядок пула.
    canonical: Optional[Callable[[Sequence[str]], tuple[str, ...]]] = None

    def __post_init__(self) -> None:
        if len(self.pool) != len(set(self.pool)):
            raise ValueError(f"{self.key}: в пуле есть повторы")
        missing_order = [s for s in self.pool if s not in self.support_order]
        if missing_order:
            raise ValueError(
                f"{self.key}: нет в support_order: {missing_order}")
        missing_slug = [s for s in self.pool if s not in self.support_slug]
        if missing_slug:
            raise ValueError(
                f"{self.key}: нет в support_slug: {missing_slug}")

    def canonical_supports(self, supports: Iterable[str]) -> tuple[str, ...]:
        items = tuple(supports)
        if self.canonical is not None:
            return self.canonical(items)
        selected = set(items)
        return tuple(s for s in self.pool if s in selected)

    def accepts(self, supports: Iterable[str]) -> bool:
        items = tuple(supports)
        return (
            len(items) == 3
            and len(set(items)) == 3
            and all(s in self.pool for s in items)
            and bool(self.allowed(frozenset(items)))
        )

    def variants(self) -> tuple[tuple[str, ...], ...]:
        """Все допустимые составы семейства (без учёта каталога)."""
        result = {
            self.canonical_supports(combo)
            for combo in combinations(self.pool, 3)
            if self.accepts(combo)
        }
        order = {name: i for i, name in enumerate(self.support_order)}
        return tuple(sorted(result, key=lambda s: tuple(order[x] for x in s)))

    def slug(self, supports: Iterable[str]) -> str:
        return self.prefix + "_".join(
            self.support_slug[s] for s in supports)
