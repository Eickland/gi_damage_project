"""Общие правила выбора носителя «Сердца горна»."""

from __future__ import annotations

from typing import Iterable

#: Элементы персонажей, которые встречаются в фабриках отрядов.
ELEMENT_BY_NAME = {
    "Анастасия": "cryo",
    "Одетта": "cryo",
    "Ци Ци": "cryo",
    "Диона": "cryo",
    "Ризли": "cryo",
    "Крио ГГ": "cryo",
    "Сандроне": "cryo",
    "Сайно": "electro",
    "Даника": "electro",
    "Митя": "electro",
    "Яэ Мико": "electro",
    "Алеша": "electro",
    "Валера": "electro",
    "Сахароза": "anemo",
    "Фарузан": "anemo",
    "Водяница": "hydro",
    "Николь": "pyro",
}


def unique_element_score(name: str, team_names: Iterable[str]) -> int:
    """1, если `name` — единственный персонаж своего элемента в отряде.

    Используется как дополнительный tie-break при выборе носителя Сердца
    среди персонажей без высокого приоритета на сет.
    """
    element = ELEMENT_BY_NAME.get(name)
    if element is None:
        return 0
    names = tuple(team_names)
    return int(sum(1 for x in names if ELEMENT_BY_NAME.get(x) == element) == 1)
