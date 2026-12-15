"""Единый каталог отрядов.

Здесь описаны группы, порядок показа и флаги участия в отчётах и боевых
карточках. Скрипты рендера не хранят собственных списков отрядов.

    reports — отчёты «звёздных» отрядов: базовая линия, ростеры, инвестиции;
    cards   — боевые карточки для gi_web;
    family  — полноценная фабрика, если отряд сгенерирован ею;
    supports — состав саппортов для фабричных отрядов;
    generated — обёртку папки создаёт scripts.generate_teams (а не автор).

Ли Юэ рендерится отдельными страницами и использует ``liyue_slugs()``.
Черновики в каталоге тоже перечислены явно, но не попадают в рендер.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterator, Optional, Sequence

STELLAR = "stellar"
LIYUE = "liyue"
DRAFT = "draft"


@dataclass(frozen=True)
class TeamEntry:
    """Один отряд: слаг папки в ``gi_damage/teams`` и его метаданные."""

    slug: str
    family: Optional[str] = None
    supports: Sequence[str] = ()
    function: str = "all_teams"
    generated: bool = False
    reports: bool = False
    cards: bool = False


@dataclass(frozen=True)
class TeamGroup:
    title: str
    kind: str
    entries: Sequence[TeamEntry]


CATALOG: tuple[TeamGroup, ...] = (
    TeamGroup('Сандроне', STELLAR, (
        TeamEntry('sandrone_odette_yae_danika', reports=True, cards=True),
        TeamEntry('sandrone_odette_alyosha_danika', reports=True, cards=True),
        TeamEntry('sandrone_odette_mitya_danika', reports=True, cards=True),
        TeamEntry('sandrone_anastasia_danika_odette', reports=True, cards=True),
        TeamEntry('sandrone_yae_danika_anastasia', reports=True, cards=True),
        TeamEntry('sandrone_anastasia_danika_mitya', reports=True, cards=True),
        TeamEntry('sandrone_anastasia_danika_alyosha', reports=True, cards=True),
        TeamEntry('sandrone_odette_yae_anastasia', reports=True, cards=True),
        TeamEntry('sandrone_odette_sucrose_alyosha', reports=True, cards=True),
        TeamEntry('sandrone_odette_mitya_alyosha', reports=True, cards=True),
        TeamEntry('sandrone_odette_qiqi_alyosha', reports=True, cards=True),
        TeamEntry('sandrone_yae_alyosha_odette', reports=True, cards=True),
        TeamEntry('sandrone_yae_mitya_odette', reports=True, cards=True),
        TeamEntry('sandrone_yae_odette_xilonen', reports=True, cards=True),
        TeamEntry('sandrone_odette_anastasia_alyosha', reports=True, cards=True),
        TeamEntry('sandrone_odette_anastasia_mitya', reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_qiqi_mitya', family='sandrone_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_qiqi_danika', family='sandrone_dd_sc', supports=('Одетта', 'Ци Ци', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_diona_alyosha', family='sandrone_dd_sc', supports=('Одетта', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_diona_mitya', family='sandrone_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_diona_danika', family='sandrone_dd_sc', supports=('Одетта', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_alyosha_vodya', family='sandrone_dd_sc', supports=('Одетта', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_mitya_vodya', family='sandrone_dd_sc', supports=('Одетта', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_mitya_sucrose', family='sandrone_dd_sc', supports=('Одетта', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_danika_vodya', family='sandrone_dd_sc', supports=('Одетта', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_danika_sucrose', family='sandrone_dd_sc', supports=('Одетта', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_diona_alyosha', family='sandrone_dd_sc', supports=('Ци Ци', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_diona_mitya', family='sandrone_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_diona_danika', family='sandrone_dd_sc', supports=('Ци Ци', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_anastasia_alyosha', family='sandrone_dd_sc', supports=('Ци Ци', 'Анастасия', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_anastasia_mitya', family='sandrone_dd_sc', supports=('Ци Ци', 'Анастасия', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_anastasia_danika', family='sandrone_dd_sc', supports=('Ци Ци', 'Анастасия', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_mitya', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_danika', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_vodya', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_sucrose', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_mitya_danika', family='sandrone_dd_sc', supports=('Ци Ци', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_mitya_vodya', family='sandrone_dd_sc', supports=('Ци Ци', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_mitya_sucrose', family='sandrone_dd_sc', supports=('Ци Ци', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_danika_vodya', family='sandrone_dd_sc', supports=('Ци Ци', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_danika_sucrose', family='sandrone_dd_sc', supports=('Ци Ци', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_anastasia_alyosha', family='sandrone_dd_sc', supports=('Диона', 'Анастасия', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_anastasia_mitya', family='sandrone_dd_sc', supports=('Диона', 'Анастасия', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_anastasia_danika', family='sandrone_dd_sc', supports=('Диона', 'Анастасия', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_mitya', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_danika', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_vodya', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_sucrose', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_mitya_danika', family='sandrone_dd_sc', supports=('Диона', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_mitya_vodya', family='sandrone_dd_sc', supports=('Диона', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_mitya_sucrose', family='sandrone_dd_sc', supports=('Диона', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_danika_vodya', family='sandrone_dd_sc', supports=('Диона', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_danika_sucrose', family='sandrone_dd_sc', supports=('Диона', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_alyosha_mitya', family='sandrone_dd_sc', supports=('Анастасия', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_alyosha_vodya', family='sandrone_dd_sc', supports=('Анастасия', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_alyosha_sucrose', family='sandrone_dd_sc', supports=('Анастасия', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_mitya_vodya', family='sandrone_dd_sc', supports=('Анастасия', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_mitya_sucrose', family='sandrone_dd_sc', supports=('Анастасия', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_danika_vodya', family='sandrone_dd_sc', supports=('Анастасия', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_danika_sucrose', family='sandrone_dd_sc', supports=('Анастасия', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_qiqi_yae', family='sandrone_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_diona_yae', family='sandrone_dd_sc', supports=('Одетта', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_yae_vodya', family='sandrone_dd_sc', supports=('Одетта', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_yae_sucrose', family='sandrone_dd_sc', supports=('Одетта', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_diona_yae', family='sandrone_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_anastasia_yae', family='sandrone_dd_sc', supports=('Ци Ци', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_yae', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_mitya_yae', family='sandrone_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_danika_yae', family='sandrone_dd_sc', supports=('Ци Ци', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_yae_vodya', family='sandrone_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_yae_sucrose', family='sandrone_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_anastasia_yae', family='sandrone_dd_sc', supports=('Диона', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_yae', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_mitya_yae', family='sandrone_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_danika_yae', family='sandrone_dd_sc', supports=('Диона', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_yae_vodya', family='sandrone_dd_sc', supports=('Диона', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_yae_sucrose', family='sandrone_dd_sc', supports=('Диона', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_alyosha_yae', family='sandrone_dd_sc', supports=('Анастасия', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_mitya_yae', family='sandrone_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_yae_vodya', family='sandrone_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_yae_sucrose', family='sandrone_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_custom_tidal_odette_alyosha_diona', family='sandrone_dd_sc', supports=('Одетта', 'Алеша', 'Диона'), reports=True, cards=True),
        TeamEntry('sandrone_custom_tidal_odette_alyosha_anastasia', family='sandrone_dd_sc', supports=('Одетта', 'Алеша', 'Анастасия'), reports=True, cards=True),
    )),
    TeamGroup('Даника (ДД)', STELLAR, (
        TeamEntry('danika_dd_odette_anastasia_mitya', family='danika_dd_sc', supports=('Одетта', 'Анастасия', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_anastasia_yae', family='danika_dd_sc', supports=('Одетта', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_anastasia_alyosha', family='danika_dd_sc', supports=('Одетта', 'Анастасия', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_anastasia_valera', family='danika_dd_sc', supports=('Одетта', 'Анастасия', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_qiqi_mitya', family='danika_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_qiqi_yae', family='danika_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_qiqi_alyosha', family='danika_dd_sc', supports=('Одетта', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_qiqi_valera', family='danika_dd_sc', supports=('Одетта', 'Ци Ци', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_diona_mitya', family='danika_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_diona_yae', family='danika_dd_sc', supports=('Одетта', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_diona_alyosha', family='danika_dd_sc', supports=('Одетта', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_diona_valera', family='danika_dd_sc', supports=('Одетта', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_mitya_yae', family='danika_dd_sc', supports=('Одетта', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_mitya_alyosha', family='danika_dd_sc', supports=('Одетта', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_mitya_valera', family='danika_dd_sc', supports=('Одетта', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_yae_alyosha', family='danika_dd_sc', supports=('Одетта', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_yae_valera', family='danika_dd_sc', supports=('Одетта', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_alyosha_valera', family='danika_dd_sc', supports=('Одетта', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_qiqi_mitya', family='danika_dd_sc', supports=('Анастасия', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_qiqi_yae', family='danika_dd_sc', supports=('Анастасия', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_qiqi_alyosha', family='danika_dd_sc', supports=('Анастасия', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_qiqi_valera', family='danika_dd_sc', supports=('Анастасия', 'Ци Ци', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_diona_mitya', family='danika_dd_sc', supports=('Анастасия', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_diona_yae', family='danika_dd_sc', supports=('Анастасия', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_diona_alyosha', family='danika_dd_sc', supports=('Анастасия', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_diona_valera', family='danika_dd_sc', supports=('Анастасия', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_mitya_yae', family='danika_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_mitya_alyosha', family='danika_dd_sc', supports=('Анастасия', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_mitya_valera', family='danika_dd_sc', supports=('Анастасия', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_yae_alyosha', family='danika_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_yae_valera', family='danika_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_alyosha_valera', family='danika_dd_sc', supports=('Анастасия', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_diona_mitya', family='danika_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_diona_yae', family='danika_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_diona_alyosha', family='danika_dd_sc', supports=('Ци Ци', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_diona_valera', family='danika_dd_sc', supports=('Ци Ци', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_mitya_yae', family='danika_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_mitya_alyosha', family='danika_dd_sc', supports=('Ци Ци', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_mitya_valera', family='danika_dd_sc', supports=('Ци Ци', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_yae_alyosha', family='danika_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_yae_valera', family='danika_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_alyosha_valera', family='danika_dd_sc', supports=('Ци Ци', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_mitya_yae', family='danika_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_mitya_alyosha', family='danika_dd_sc', supports=('Диона', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_mitya_valera', family='danika_dd_sc', supports=('Диона', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_yae_alyosha', family='danika_dd_sc', supports=('Диона', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_yae_valera', family='danika_dd_sc', supports=('Диона', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_alyosha_valera', family='danika_dd_sc', supports=('Диона', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_mitya_yae_alyosha', family='danika_dd_sc', supports=('Митя', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_mitya_yae_valera', family='danika_dd_sc', supports=('Митя', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_mitya_alyosha_valera', family='danika_dd_sc', supports=('Митя', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_yae_alyosha_valera', family='danika_dd_sc', supports=('Яэ Мико', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Сайно', STELLAR, (
        TeamEntry('cyno_danika_yae_odette', reports=True, cards=True),
        TeamEntry('cyno_anastasia_danika_odette', reports=True, cards=True),
        TeamEntry('cyno_yae_danika_anastasia', reports=True, cards=True),
        TeamEntry('cyno_odette_alyosha_diona', reports=True, cards=True),
        TeamEntry('cyno_odette_yae_alyosha', reports=True, cards=True),
        TeamEntry('cyno_odette_yae_diona', reports=True, cards=True),
        TeamEntry('cyno_yae_odette_valera', reports=True, cards=True),
        TeamEntry('cyno_yae_mitya_odette', reports=True, cards=True),
        TeamEntry('cyno_dd_odette_anastasia_mitya', family='cyno_dd_sc', supports=('Одетта', 'Анастасия', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_anastasia_yae', family='cyno_dd_sc', supports=('Одетта', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_anastasia_alyosha', family='cyno_dd_sc', supports=('Одетта', 'Анастасия', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_anastasia_valera', family='cyno_dd_sc', supports=('Одетта', 'Анастасия', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_mitya', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_danika', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_yae', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_alyosha', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_valera', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_diona_mitya', family='cyno_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_diona_danika', family='cyno_dd_sc', supports=('Одетта', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_diona_valera', family='cyno_dd_sc', supports=('Одетта', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_mitya_danika', family='cyno_dd_sc', supports=('Одетта', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_mitya_alyosha', family='cyno_dd_sc', supports=('Одетта', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_mitya_valera', family='cyno_dd_sc', supports=('Одетта', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_danika_alyosha', family='cyno_dd_sc', supports=('Одетта', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_danika_valera', family='cyno_dd_sc', supports=('Одетта', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_alyosha_valera', family='cyno_dd_sc', supports=('Одетта', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_mitya', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_danika', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_yae', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_alyosha', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_valera', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_mitya', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_danika', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_yae', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_alyosha', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_valera', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_mitya_danika', family='cyno_dd_sc', supports=('Анастасия', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_mitya_yae', family='cyno_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_mitya_alyosha', family='cyno_dd_sc', supports=('Анастасия', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_mitya_valera', family='cyno_dd_sc', supports=('Анастасия', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_danika_alyosha', family='cyno_dd_sc', supports=('Анастасия', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_danika_valera', family='cyno_dd_sc', supports=('Анастасия', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_yae_alyosha', family='cyno_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_yae_valera', family='cyno_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_alyosha_valera', family='cyno_dd_sc', supports=('Анастасия', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_mitya', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_danika', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_yae', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_alyosha', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_valera', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_mitya_danika', family='cyno_dd_sc', supports=('Ци Ци', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_mitya_yae', family='cyno_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_mitya_alyosha', family='cyno_dd_sc', supports=('Ци Ци', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_mitya_valera', family='cyno_dd_sc', supports=('Ци Ци', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_danika_yae', family='cyno_dd_sc', supports=('Ци Ци', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_danika_alyosha', family='cyno_dd_sc', supports=('Ци Ци', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_danika_valera', family='cyno_dd_sc', supports=('Ци Ци', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_yae_alyosha', family='cyno_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_yae_valera', family='cyno_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_alyosha_valera', family='cyno_dd_sc', supports=('Ци Ци', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_mitya_danika', family='cyno_dd_sc', supports=('Диона', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_mitya_yae', family='cyno_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_mitya_alyosha', family='cyno_dd_sc', supports=('Диона', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_mitya_valera', family='cyno_dd_sc', supports=('Диона', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_danika_yae', family='cyno_dd_sc', supports=('Диона', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_danika_alyosha', family='cyno_dd_sc', supports=('Диона', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_danika_valera', family='cyno_dd_sc', supports=('Диона', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_yae_alyosha', family='cyno_dd_sc', supports=('Диона', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_yae_valera', family='cyno_dd_sc', supports=('Диона', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_alyosha_valera', family='cyno_dd_sc', supports=('Диона', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Митя (ДД)', STELLAR, (
        TeamEntry('mitya_danika_yae_odette', reports=True, cards=True),
        TeamEntry('mitya_anastasia_danika_odette', reports=True, cards=True),
        TeamEntry('mitya_anastasia_yae_odette', reports=True, cards=True),
        TeamEntry('mitya_odette_sucrose_valera', reports=True, cards=True),
        TeamEntry('mitya_diona_sucrose_valera', cards=True),
        TeamEntry('mitya_odette_yae_valera', reports=True, cards=True),
        TeamEntry('mitya_odette_anastasia_valera', reports=True, cards=True),
        TeamEntry('mitya_odette_danika_valera', reports=True, cards=True),
        TeamEntry('mitya_anastasia_yae_valera', reports=True, cards=True),
        TeamEntry('mitya_dd_odette_danika_sucrose', family='mitya_dd_sc', supports=('Одетта', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_odette_yae_sucrose', family='mitya_dd_sc', supports=('Одетта', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_danika_yae', family='mitya_dd_sc', supports=('Анастасия', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_danika_valera', family='mitya_dd_sc', supports=('Анастасия', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_danika_sucrose', family='mitya_dd_sc', supports=('Анастасия', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_yae_sucrose', family='mitya_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_valera_sucrose', family='mitya_dd_sc', supports=('Анастасия', 'Валера', 'Сахароза'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Крио ГГ (ДД)', STELLAR, (
        TeamEntry('cryo_mc_yae_danika_odette', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_danika_odette', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_mitya_odette', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_mitya_danika', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_yae_odette', reports=True, cards=True),
        TeamEntry('cryo_mc_odette_sucrose_alyosha', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_odette_alyosha', reports=True, cards=True),
        TeamEntry('cryo_mc_qiqi_danika_odette', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_danika_qiqi', reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_qiqi_mitya', family='cryo_mc_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_qiqi_yae', family='cryo_mc_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_qiqi_alyosha', family='cryo_mc_dd_sc', supports=('Одетта', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_diona_mitya', family='cryo_mc_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_diona_danika', family='cryo_mc_dd_sc', supports=('Одетта', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_diona_yae', family='cryo_mc_dd_sc', supports=('Одетта', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_diona_alyosha', family='cryo_mc_dd_sc', supports=('Одетта', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_danika', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_yae', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_alyosha', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_vodya', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_sucrose', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_danika_alyosha', family='cryo_mc_dd_sc', supports=('Одетта', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_danika_vodya', family='cryo_mc_dd_sc', supports=('Одетта', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_danika_sucrose', family='cryo_mc_dd_sc', supports=('Одетта', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_yae_alyosha', family='cryo_mc_dd_sc', supports=('Одетта', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_yae_vodya', family='cryo_mc_dd_sc', supports=('Одетта', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_yae_sucrose', family='cryo_mc_dd_sc', supports=('Одетта', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_alyosha_vodya', family='cryo_mc_dd_sc', supports=('Одетта', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_qiqi_mitya', family='cryo_mc_dd_sc', supports=('Анастасия', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_qiqi_yae', family='cryo_mc_dd_sc', supports=('Анастасия', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_qiqi_alyosha', family='cryo_mc_dd_sc', supports=('Анастасия', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_diona_mitya', family='cryo_mc_dd_sc', supports=('Анастасия', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_diona_danika', family='cryo_mc_dd_sc', supports=('Анастасия', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_diona_yae', family='cryo_mc_dd_sc', supports=('Анастасия', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_diona_alyosha', family='cryo_mc_dd_sc', supports=('Анастасия', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_mitya_yae', family='cryo_mc_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_mitya_alyosha', family='cryo_mc_dd_sc', supports=('Анастасия', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_mitya_vodya', family='cryo_mc_dd_sc', supports=('Анастасия', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_mitya_sucrose', family='cryo_mc_dd_sc', supports=('Анастасия', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_danika_yae', family='cryo_mc_dd_sc', supports=('Анастасия', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_danika_alyosha', family='cryo_mc_dd_sc', supports=('Анастасия', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_danika_vodya', family='cryo_mc_dd_sc', supports=('Анастасия', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_danika_sucrose', family='cryo_mc_dd_sc', supports=('Анастасия', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_yae_alyosha', family='cryo_mc_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_yae_vodya', family='cryo_mc_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_yae_sucrose', family='cryo_mc_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_alyosha_vodya', family='cryo_mc_dd_sc', supports=('Анастасия', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_alyosha_sucrose', family='cryo_mc_dd_sc', supports=('Анастасия', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_diona_mitya', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_diona_yae', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_danika', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_yae', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_alyosha', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_vodya', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_sucrose', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_danika_yae', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_danika_sucrose', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_yae_alyosha', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_yae_vodya', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_yae_sucrose', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_alyosha_sucrose', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_danika', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_yae', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_alyosha', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_vodya', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_sucrose', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_danika_yae', family='cryo_mc_dd_sc', supports=('Диона', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_danika_sucrose', family='cryo_mc_dd_sc', supports=('Диона', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_yae_alyosha', family='cryo_mc_dd_sc', supports=('Диона', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_yae_vodya', family='cryo_mc_dd_sc', supports=('Диона', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_yae_sucrose', family='cryo_mc_dd_sc', supports=('Диона', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_alyosha_sucrose', family='cryo_mc_dd_sc', supports=('Диона', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_danika_yae', family='cryo_mc_dd_sc', supports=('Митя', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_danika_alyosha', family='cryo_mc_dd_sc', supports=('Митя', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_danika_vodya', family='cryo_mc_dd_sc', supports=('Митя', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_yae_alyosha', family='cryo_mc_dd_sc', supports=('Митя', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_yae_vodya', family='cryo_mc_dd_sc', supports=('Митя', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_alyosha_vodya', family='cryo_mc_dd_sc', supports=('Митя', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_danika_yae_alyosha', family='cryo_mc_dd_sc', supports=('Даника', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_danika_yae_vodya', family='cryo_mc_dd_sc', supports=('Даника', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_yae_alyosha_vodya', family='cryo_mc_dd_sc', supports=('Яэ Мико', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Анастасия (ДД)', STELLAR, (
        TeamEntry('anastasia_dd_danika_mitya_odette', reports=True, cards=True),
        TeamEntry('anastasia_dd_danika_yae_odette', reports=True, cards=True),
        TeamEntry('anastasia_dd_danika_alyosha_odette', reports=True, cards=True),
        TeamEntry('anastasia_dd_sucrose_alyosha_diona', reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_sucrose_alyosha', reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_odette_alyosha', reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_odette_alyosha', reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_qiqi_mitya', family='anastasia_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_qiqi_danika', family='anastasia_dd_sc', supports=('Одетта', 'Ци Ци', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_diona_mitya', family='anastasia_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_diona_danika', family='anastasia_dd_sc', supports=('Одетта', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_alyosha_mitya', family='anastasia_dd_sc', supports=('Одетта', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_alyosha_vodya', family='anastasia_dd_sc', supports=('Одетта', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_mitya_vodya', family='anastasia_dd_sc', supports=('Одетта', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_danika_vodya', family='anastasia_dd_sc', supports=('Одетта', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_diona_alyosha', family='anastasia_dd_sc', supports=('Ци Ци', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_diona_mitya', family='anastasia_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_diona_danika', family='anastasia_dd_sc', supports=('Ци Ци', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_alyosha_mitya', family='anastasia_dd_sc', supports=('Ци Ци', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_alyosha_danika', family='anastasia_dd_sc', supports=('Ци Ци', 'Алеша', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_alyosha_vodya', family='anastasia_dd_sc', supports=('Ци Ци', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_mitya_danika', family='anastasia_dd_sc', supports=('Ци Ци', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_mitya_vodya', family='anastasia_dd_sc', supports=('Ци Ци', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_danika_vodya', family='anastasia_dd_sc', supports=('Ци Ци', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_alyosha_mitya', family='anastasia_dd_sc', supports=('Диона', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_alyosha_danika', family='anastasia_dd_sc', supports=('Диона', 'Алеша', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_alyosha_vodya', family='anastasia_dd_sc', supports=('Диона', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_mitya_danika', family='anastasia_dd_sc', supports=('Диона', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_mitya_vodya', family='anastasia_dd_sc', supports=('Диона', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_danika_vodya', family='anastasia_dd_sc', supports=('Диона', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_sucrose_alyosha', family='anastasia_dd_sc', supports=('Одетта', 'Сахароза', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_sucrose_mitya', family='anastasia_dd_sc', supports=('Одетта', 'Сахароза', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_sucrose_danika', family='anastasia_dd_sc', supports=('Одетта', 'Сахароза', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_sucrose_mitya', family='anastasia_dd_sc', supports=('Ци Ци', 'Сахароза', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_sucrose_danika', family='anastasia_dd_sc', supports=('Ци Ци', 'Сахароза', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_sucrose_mitya', family='anastasia_dd_sc', supports=('Диона', 'Сахароза', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_sucrose_danika', family='anastasia_dd_sc', supports=('Диона', 'Сахароза', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_qiqi_yae', family='anastasia_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_diona_yae', family='anastasia_dd_sc', supports=('Одетта', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_alyosha_yae', family='anastasia_dd_sc', supports=('Одетта', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_sucrose_yae', family='anastasia_dd_sc', supports=('Одетта', 'Сахароза', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_yae_vodya', family='anastasia_dd_sc', supports=('Одетта', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_diona_yae', family='anastasia_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_alyosha_yae', family='anastasia_dd_sc', supports=('Ци Ци', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_mitya_yae', family='anastasia_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_danika_yae', family='anastasia_dd_sc', supports=('Ци Ци', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_sucrose_yae', family='anastasia_dd_sc', supports=('Ци Ци', 'Сахароза', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_yae_vodya', family='anastasia_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_alyosha_yae', family='anastasia_dd_sc', supports=('Диона', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_mitya_yae', family='anastasia_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_danika_yae', family='anastasia_dd_sc', supports=('Диона', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_sucrose_yae', family='anastasia_dd_sc', supports=('Диона', 'Сахароза', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_yae_vodya', family='anastasia_dd_sc', supports=('Диона', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Ризли', STELLAR, (
        TeamEntry('wriothesley_anastasia_danika_odette', reports=True, cards=True),
        TeamEntry('wriothesley_yae_danika_odette', reports=True, cards=True),
        TeamEntry('wriothesley_anastasia_odette_mitya', reports=True, cards=True),
        TeamEntry('wriothesley_odette_mitya_nicole', reports=True, cards=True),
        TeamEntry('wriothesley_odette_yae_nicole', reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_anastasia_yae', family='wriothesley_dd_sc', supports=('Одетта', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_mitya_danika', family='wriothesley_dd_sc', supports=('Одетта', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_mitya_sucrose', family='wriothesley_dd_sc', supports=('Одетта', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_mitya_yae', family='wriothesley_dd_sc', supports=('Одетта', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_danika_sucrose', family='wriothesley_dd_sc', supports=('Одетта', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_yae_sucrose', family='wriothesley_dd_sc', supports=('Одетта', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_mitya_danika', family='wriothesley_dd_sc', supports=('Анастасия', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_mitya_sucrose', family='wriothesley_dd_sc', supports=('Анастасия', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_mitya_yae', family='wriothesley_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_danika_sucrose', family='wriothesley_dd_sc', supports=('Анастасия', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_danika_yae', family='wriothesley_dd_sc', supports=('Анастасия', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_yae_sucrose', family='wriothesley_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Весна', STELLAR, (
        TeamEntry('vesna_anastasia_vodya_odette', reports=True, cards=True),
        TeamEntry('vesna_anastasia_odette_faruzan', reports=True, cards=True),
        TeamEntry('vesna_anastasia_cmc_vodya', reports=True, cards=True),
        TeamEntry('vesna_faruzan_diona_cmc', reports=True, cards=True),
        TeamEntry('vesna_faruzan_odette_cmc', reports=True, cards=True),
        TeamEntry('vesna_faruzan_odette_vodya', reports=True, cards=True),
        TeamEntry('vesna_vodya_odette_cmc', reports=True, cards=True),
    )),
    TeamGroup('Мидзуки', STELLAR, (
        TeamEntry('mizuki_anastasia_vodya_odette', reports=True, cards=True),
        TeamEntry('mizuki_anastasia_vodya_cmc', reports=True, cards=True),
        TeamEntry('mizuki_anastasia_odette_faruzan_sacfrag', reports=True, cards=True),
        TeamEntry('mizuki_diona_cmc_faruzan', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_cmc_odette', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_cmc_odette_sacfrag', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_diona_odette', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_diona_odette_sacfrag', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_qiqi_odette', reports=True, cards=True),
        TeamEntry('mizuki_qiqi_cmc_faruzan', reports=True, cards=True),
        TeamEntry('mizuki_sucrose_cmc_odette', reports=True, cards=True),
        TeamEntry('mizuki_vodya_odette_cmc', reports=True, cards=True),
    )),
    TeamGroup('Ли Юэ', LIYUE, (
        TeamEntry('ganyu_escoffier_ping_qingping'),
        TeamEntry('ganyu_escoffier_ping_vodya'),
        TeamEntry('ganyu_qingping_ping_vodya'),
        TeamEntry('ganyu_shenhe_ping_vodya'),
        TeamEntry('ganyu_zhongli_ping_qingping'),
        TeamEntry('ganyu_zhongli_ping_vodya'),
        TeamEntry('hutao_nicole_sucrose_xingqiu'),
        TeamEntry('hutao_ping_citlali_xingqiu'),
        TeamEntry('hutao_ping_qingping_xingqiu'),
        TeamEntry('hutao_ping_qingping_yelan'),
        TeamEntry('hutao_ping_xilonen_xingqiu'),
        TeamEntry('hutao_ping_zhongli_yelan'),
        TeamEntry('hutao_xianyun_yelan_ping'),
        TeamEntry('hutao_xingqiu_zhongli_nicole'),
        TeamEntry('hutao_xingqiu_zhongli_ping'),
        TeamEntry('hutao_xingqiu_zhongli_yelan'),
        TeamEntry('hutao_yelan_citlali_ping'),
        TeamEntry('hutao_yelan_citlali_xingqiu'),
        TeamEntry('hutao_yelan_mona_fischl'),
        TeamEntry('hutao_yelan_xilonen_ping'),
        TeamEntry('hutao_yelan_xilonen_xingqiu'),
    )),
    TeamGroup('Черновики', DRAFT, (
        TeamEntry('nefer_columbina_lauma_nilou'),
        TeamEntry('nefer_lauma_columbina_sucrose'),
        TeamEntry('zibai_linnea_columbina_illuga'),
    )),
)


def _iter_entries(kind: Optional[str] = None) -> Iterator[TeamEntry]:
    for group in CATALOG:
        if kind is None or group.kind == kind:
            yield from group.entries


def report_groups() -> tuple[tuple[str, tuple[TeamEntry, ...]], ...]:
    """Группы и отряды для отчётов «звёздных» команд."""
    groups = (
        (group.title, tuple(e for e in group.entries if e.reports))
        for group in CATALOG
        if group.kind == STELLAR
    )
    return tuple((title, entries) for title, entries in groups if entries)


def card_groups() -> tuple[tuple[str, tuple[TeamEntry, ...]], ...]:
    """Группы и отряды для боевых карточек gi_web."""
    groups = (
        (group.title, tuple(e for e in group.entries if e.cards))
        for group in CATALOG
        if group.kind == STELLAR
    )
    return tuple((title, entries) for title, entries in groups if entries)


def liyue_slugs() -> tuple[str, ...]:
    """Отряды для страниц Ли Юэ."""
    return tuple(e.slug for e in _iter_entries(LIYUE))


def report_slugs() -> tuple[str, ...]:
    return tuple(e.slug for _, entries in report_groups() for e in entries)


def card_slugs() -> tuple[str, ...]:
    return tuple(e.slug for _, entries in card_groups() for e in entries)


def all_slugs() -> frozenset[str]:
    return frozenset(e.slug for e in _iter_entries())


def all_entries() -> tuple[TeamEntry, ...]:
    return tuple(_iter_entries())


def generated_entries() -> tuple[TeamEntry, ...]:
    return tuple(e for e in _iter_entries() if e.generated)


_BY_SLUG = {e.slug: e for e in _iter_entries()}


def team_entry(slug: str) -> TeamEntry:
    return _BY_SLUG[slug]
