"""Единый каталог отрядов.

Здесь описаны группы, порядок показа и флаги участия в отчётах и боевых
карточках. Скрипты рендера не хранят собственных списков отрядов.
Каждый отряд лежит в папке ``gi_damage/teams/<dd>/<slug>/``: поле ``dd``
задаёт основного ДД, а ``DD_FOLDERS`` — имя его папки.

    reports — отчёты «звёздных» отрядов: базовая линия, ростеры, инвестиции;
    cards   — боевые карточки для gi_web;
    dd      — основной ДД отряда (человекочитаемое имя);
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

DD_FOLDERS: dict[str, str] = {
    "Анастасия": "anastasia",
    "Весна": "vesna",
    "Гань Юй": "ganyu",
    "Даника": "danika",
    "Крио ГГ": "cryo_mc",
    "Мидзуки": "mizuki",
    "Митя": "mitya",
    "Нефер": "nefer",
    "Ризли": "wriothesley",
    "Сайно": "cyno",
    "Сандроне": "sandrone",
    "Сяо": "xiao",
    "Ху Тао": "hutao",
    "Цзы Бай": "zibai",
    "Янь Фэй": "yanfei",
    "Чун Юнь": "chongyun",
}


@dataclass(frozen=True)
class TeamEntry:
    """Один отряд: слаг папки в ``gi_damage/teams/<dd>`` и его метаданные."""

    slug: str
    dd: str
    family: Optional[str] = None
    supports: Sequence[str] = ()
    function: str = "all_teams"
    generated: bool = False
    reports: bool = False
    cards: bool = False

    def __post_init__(self) -> None:
        if self.dd not in DD_FOLDERS:
            raise ValueError(f"{self.slug}: неизвестный ДД {self.dd!r}")

    @property
    def dd_folder(self) -> str:
        return DD_FOLDERS[self.dd]

    @property
    def package(self) -> str:
        return f"gi_damage.teams.{self.dd_folder}.{self.slug}"

    @property
    def builds_module(self) -> str:
        return f"{self.package}.builds"

    @property
    def rosters_module(self) -> str:
        return f"{self.package}.rosters"


@dataclass(frozen=True)
class TeamGroup:
    title: str
    kind: str
    entries: Sequence[TeamEntry]


CATALOG: tuple[TeamGroup, ...] = (
    TeamGroup('Сандроне', STELLAR, (
        TeamEntry('sandrone_odette_yae_danika', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_odette_alyosha_danika', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_odette_mitya_danika', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_anastasia_danika_odette', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_yae_danika_anastasia', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_anastasia_danika_mitya', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_anastasia_danika_alyosha', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_odette_yae_anastasia', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_odette_sucrose_alyosha', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_odette_mitya_alyosha', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_odette_qiqi_alyosha', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_yae_alyosha_odette', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_yae_mitya_odette', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_yae_odette_xilonen', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_odette_anastasia_alyosha', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_odette_anastasia_mitya', dd='Сандроне', reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_qiqi_mitya', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_qiqi_danika', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Ци Ци', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_diona_alyosha', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_diona_mitya', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_diona_danika', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_alyosha_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_mitya_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_mitya_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_danika_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_danika_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_diona_alyosha', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_diona_mitya', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_diona_danika', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_anastasia_alyosha', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Анастасия', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_anastasia_mitya', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Анастасия', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_anastasia_danika', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Анастасия', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_mitya', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_danika', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_mitya_danika', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_mitya_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_mitya_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_danika_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_danika_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_anastasia_alyosha', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Анастасия', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_anastasia_mitya', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Анастасия', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_anastasia_danika', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Анастасия', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_mitya', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_danika', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_mitya_danika', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_mitya_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_mitya_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_danika_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_danika_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_alyosha_mitya', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_alyosha_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_alyosha_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_mitya_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_mitya_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_danika_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_danika_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_qiqi_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_diona_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_yae_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_odette_yae_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_diona_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_anastasia_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_alyosha_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_mitya_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_danika_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_yae_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_qiqi_yae_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_anastasia_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_alyosha_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_mitya_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_danika_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_yae_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_diona_yae_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Диона', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_alyosha_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_mitya_yae', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_yae_vodya', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_dd_anastasia_yae_sucrose', dd='Сандроне', family='sandrone_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('sandrone_custom_tidal_odette_alyosha_diona', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Алеша', 'Диона'), reports=True, cards=True),
        TeamEntry('sandrone_custom_tidal_odette_alyosha_anastasia', dd='Сандроне', family='sandrone_dd_sc', supports=('Одетта', 'Алеша', 'Анастасия'), reports=True, cards=True),
    )),
    TeamGroup('Даника (ДД)', STELLAR, (
        TeamEntry('danika_dd_odette_anastasia_mitya', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Анастасия', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_anastasia_yae', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_anastasia_alyosha', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Анастасия', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_anastasia_valera', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Анастасия', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_qiqi_mitya', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_qiqi_yae', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_qiqi_alyosha', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_qiqi_valera', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Ци Ци', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_diona_mitya', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_diona_yae', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_diona_alyosha', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_diona_valera', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_mitya_yae', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_mitya_alyosha', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_mitya_valera', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_yae_alyosha', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_yae_valera', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_odette_alyosha_valera', dd='Даника', family='danika_dd_sc', supports=('Одетта', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_qiqi_mitya', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_qiqi_yae', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_qiqi_alyosha', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_qiqi_valera', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Ци Ци', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_diona_mitya', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_diona_yae', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_diona_alyosha', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_diona_valera', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_mitya_yae', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_mitya_alyosha', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_mitya_valera', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_yae_alyosha', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_yae_valera', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_anastasia_alyosha_valera', dd='Даника', family='danika_dd_sc', supports=('Анастасия', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_diona_mitya', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_diona_yae', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_diona_alyosha', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_diona_valera', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_mitya_yae', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_mitya_alyosha', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_mitya_valera', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_yae_alyosha', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_yae_valera', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_qiqi_alyosha_valera', dd='Даника', family='danika_dd_sc', supports=('Ци Ци', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_mitya_yae', dd='Даника', family='danika_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_mitya_alyosha', dd='Даника', family='danika_dd_sc', supports=('Диона', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_mitya_valera', dd='Даника', family='danika_dd_sc', supports=('Диона', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_yae_alyosha', dd='Даника', family='danika_dd_sc', supports=('Диона', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_yae_valera', dd='Даника', family='danika_dd_sc', supports=('Диона', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_diona_alyosha_valera', dd='Даника', family='danika_dd_sc', supports=('Диона', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_mitya_yae_alyosha', dd='Даника', family='danika_dd_sc', supports=('Митя', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_mitya_yae_valera', dd='Даника', family='danika_dd_sc', supports=('Митя', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_mitya_alyosha_valera', dd='Даника', family='danika_dd_sc', supports=('Митя', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('danika_dd_yae_alyosha_valera', dd='Даника', family='danika_dd_sc', supports=('Яэ Мико', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Сайно', STELLAR, (
        TeamEntry('cyno_danika_yae_odette', dd='Сайно', reports=True, cards=True),
        TeamEntry('cyno_anastasia_danika_odette', dd='Сайно', reports=True, cards=True),
        TeamEntry('cyno_yae_danika_anastasia', dd='Сайно', reports=True, cards=True),
        TeamEntry('cyno_odette_alyosha_diona', dd='Сайно', reports=True, cards=True),
        TeamEntry('cyno_odette_yae_alyosha', dd='Сайно', reports=True, cards=True),
        TeamEntry('cyno_odette_yae_diona', dd='Сайно', reports=True, cards=True),
        TeamEntry('cyno_yae_odette_valera', dd='Сайно', reports=True, cards=True),
        TeamEntry('cyno_yae_mitya_odette', dd='Сайно', reports=True, cards=True),
        TeamEntry('cyno_dd_odette_anastasia_mitya', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Анастасия', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_anastasia_yae', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_anastasia_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Анастасия', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_anastasia_valera', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Анастасия', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_mitya', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_danika', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_yae', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_qiqi_valera', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Ци Ци', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_diona_mitya', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_diona_danika', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_diona_valera', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_mitya_danika', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_mitya_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_mitya_valera', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_danika_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_danika_valera', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_odette_alyosha_valera', dd='Сайно', family='cyno_dd_sc', supports=('Одетта', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_mitya', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_danika', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_yae', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_qiqi_valera', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Ци Ци', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_mitya', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_danika', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_yae', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_diona_valera', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_mitya_danika', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_mitya_yae', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_mitya_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_mitya_valera', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_danika_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_danika_valera', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_yae_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_yae_valera', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_anastasia_alyosha_valera', dd='Сайно', family='cyno_dd_sc', supports=('Анастасия', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_mitya', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_danika', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_yae', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_diona_valera', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Диона', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_mitya_danika', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_mitya_yae', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_mitya_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_mitya_valera', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_danika_yae', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_danika_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_danika_valera', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_yae_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_yae_valera', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_qiqi_alyosha_valera', dd='Сайно', family='cyno_dd_sc', supports=('Ци Ци', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_mitya_danika', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_mitya_yae', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_mitya_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_mitya_valera', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Митя', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_danika_yae', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_danika_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_danika_valera', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_yae_alyosha', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_yae_valera', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Яэ Мико', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('cyno_dd_diona_alyosha_valera', dd='Сайно', family='cyno_dd_sc', supports=('Диона', 'Алеша', 'Валера'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Митя (ДД)', STELLAR, (
        TeamEntry('mitya_danika_yae_odette', dd='Митя', reports=True, cards=True),
        TeamEntry('mitya_anastasia_danika_odette', dd='Митя', reports=True, cards=True),
        TeamEntry('mitya_anastasia_yae_odette', dd='Митя', reports=True, cards=True),
        TeamEntry('mitya_odette_sucrose_valera', dd='Митя', reports=True, cards=True),
        TeamEntry('mitya_diona_sucrose_valera', dd='Митя', cards=True),
        TeamEntry('mitya_odette_yae_valera', dd='Митя', reports=True, cards=True),
        TeamEntry('mitya_odette_anastasia_valera', dd='Митя', reports=True, cards=True),
        TeamEntry('mitya_odette_danika_valera', dd='Митя', reports=True, cards=True),
        TeamEntry('mitya_anastasia_yae_valera', dd='Митя', reports=True, cards=True),
        TeamEntry('mitya_dd_odette_danika_sucrose', dd='Митя', family='mitya_dd_sc', supports=('Одетта', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_odette_yae_sucrose', dd='Митя', family='mitya_dd_sc', supports=('Одетта', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_danika_yae', dd='Митя', family='mitya_dd_sc', supports=('Анастасия', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_danika_valera', dd='Митя', family='mitya_dd_sc', supports=('Анастасия', 'Даника', 'Валера'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_danika_sucrose', dd='Митя', family='mitya_dd_sc', supports=('Анастасия', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_yae_sucrose', dd='Митя', family='mitya_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('mitya_dd_anastasia_valera_sucrose', dd='Митя', family='mitya_dd_sc', supports=('Анастасия', 'Валера', 'Сахароза'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Крио ГГ (ДД)', STELLAR, (
        TeamEntry('cryo_mc_yae_danika_odette', dd='Крио ГГ', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_danika_odette', dd='Крио ГГ', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_mitya_odette', dd='Крио ГГ', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_mitya_danika', dd='Крио ГГ', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_yae_odette', dd='Крио ГГ', reports=True, cards=True),
        TeamEntry('cryo_mc_odette_sucrose_alyosha', dd='Крио ГГ', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_odette_alyosha', dd='Крио ГГ', reports=True, cards=True),
        TeamEntry('cryo_mc_qiqi_danika_odette', dd='Крио ГГ', reports=True, cards=True),
        TeamEntry('cryo_mc_anastasia_danika_qiqi', dd='Крио ГГ', reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_qiqi_mitya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_qiqi_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_qiqi_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_diona_mitya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_diona_danika', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_diona_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_diona_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_danika', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_mitya_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_danika_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_danika_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_danika_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_yae_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_yae_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_yae_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_odette_alyosha_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Одетта', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_qiqi_mitya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_qiqi_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_qiqi_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Ци Ци', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_diona_mitya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_diona_danika', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_diona_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_diona_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_mitya_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_mitya_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_mitya_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_mitya_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_danika_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_danika_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_danika_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_danika_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_yae_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_yae_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_yae_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_alyosha_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_anastasia_alyosha_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Анастасия', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_diona_mitya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_diona_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_danika', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_mitya_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_danika_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_danika_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_yae_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_yae_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_yae_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_qiqi_alyosha_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Ци Ци', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_danika', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_mitya_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_danika_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_danika_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_yae_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_yae_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_yae_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_diona_alyosha_sucrose', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Диона', 'Алеша', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_danika_yae', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Митя', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_danika_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Митя', 'Даника', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_danika_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Митя', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_yae_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Митя', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_yae_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Митя', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_mitya_alyosha_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Митя', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_danika_yae_alyosha', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Даника', 'Яэ Мико', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_danika_yae_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Даника', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('cryo_mc_dd_yae_alyosha_vodya', dd='Крио ГГ', family='cryo_mc_dd_sc', supports=('Яэ Мико', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Анастасия (ДД)', STELLAR, (
        TeamEntry('anastasia_dd_danika_mitya_odette', dd='Анастасия', reports=True, cards=True),
        TeamEntry('anastasia_dd_danika_yae_odette', dd='Анастасия', reports=True, cards=True),
        TeamEntry('anastasia_dd_danika_alyosha_odette', dd='Анастасия', reports=True, cards=True),
        TeamEntry('anastasia_dd_sucrose_alyosha_diona', dd='Анастасия', reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_sucrose_alyosha', dd='Анастасия', reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_odette_alyosha', dd='Анастасия', reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_odette_alyosha', dd='Анастасия', reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_qiqi_mitya', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Ци Ци', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_qiqi_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Ци Ци', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_diona_mitya', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_diona_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_alyosha_mitya', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_alyosha_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_mitya_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_danika_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_diona_alyosha', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Диона', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_diona_mitya', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Диона', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_diona_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Диона', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_alyosha_mitya', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_alyosha_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Алеша', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_alyosha_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_mitya_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_mitya_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_danika_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_alyosha_mitya', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Алеша', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_alyosha_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Алеша', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_alyosha_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Алеша', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_mitya_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_mitya_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Митя', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_danika_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Даника', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_sucrose_alyosha', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Сахароза', 'Алеша'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_sucrose_mitya', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Сахароза', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_sucrose_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Сахароза', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_sucrose_mitya', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Сахароза', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_sucrose_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Сахароза', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_sucrose_mitya', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Сахароза', 'Митя'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_sucrose_danika', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Сахароза', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_qiqi_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Ци Ци', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_diona_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_alyosha_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_sucrose_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Сахароза', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_odette_yae_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Одетта', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_diona_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Диона', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_alyosha_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_mitya_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_danika_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_sucrose_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Сахароза', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_qiqi_yae_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Ци Ци', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_alyosha_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Алеша', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_mitya_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_danika_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_sucrose_yae', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Сахароза', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('anastasia_dd_diona_yae_vodya', dd='Анастасия', family='anastasia_dd_sc', supports=('Диона', 'Яэ Мико', 'Водяница'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Ризли', STELLAR, (
        TeamEntry('wriothesley_anastasia_danika_odette', dd='Ризли', reports=True, cards=True),
        TeamEntry('wriothesley_yae_danika_odette', dd='Ризли', reports=True, cards=True),
        TeamEntry('wriothesley_anastasia_odette_mitya', dd='Ризли', reports=True, cards=True),
        TeamEntry('wriothesley_odette_mitya_nicole', dd='Ризли', reports=True, cards=True),
        TeamEntry('wriothesley_odette_yae_nicole', dd='Ризли', reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_anastasia_yae', dd='Ризли', family='wriothesley_dd_sc', supports=('Одетта', 'Анастасия', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_mitya_danika', dd='Ризли', family='wriothesley_dd_sc', supports=('Одетта', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_mitya_sucrose', dd='Ризли', family='wriothesley_dd_sc', supports=('Одетта', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_mitya_yae', dd='Ризли', family='wriothesley_dd_sc', supports=('Одетта', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_danika_sucrose', dd='Ризли', family='wriothesley_dd_sc', supports=('Одетта', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_odette_yae_sucrose', dd='Ризли', family='wriothesley_dd_sc', supports=('Одетта', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_mitya_danika', dd='Ризли', family='wriothesley_dd_sc', supports=('Анастасия', 'Митя', 'Даника'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_mitya_sucrose', dd='Ризли', family='wriothesley_dd_sc', supports=('Анастасия', 'Митя', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_mitya_yae', dd='Ризли', family='wriothesley_dd_sc', supports=('Анастасия', 'Митя', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_danika_sucrose', dd='Ризли', family='wriothesley_dd_sc', supports=('Анастасия', 'Даника', 'Сахароза'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_danika_yae', dd='Ризли', family='wriothesley_dd_sc', supports=('Анастасия', 'Даника', 'Яэ Мико'), generated=True, reports=True, cards=True),
        TeamEntry('wriothesley_dd_anastasia_yae_sucrose', dd='Ризли', family='wriothesley_dd_sc', supports=('Анастасия', 'Яэ Мико', 'Сахароза'), generated=True, reports=True, cards=True),
    )),
    TeamGroup('Весна', STELLAR, (
        TeamEntry('vesna_anastasia_vodya_odette', dd='Весна', reports=True, cards=True),
        TeamEntry('vesna_anastasia_odette_faruzan', dd='Весна', reports=True, cards=True),
        TeamEntry('vesna_anastasia_cmc_vodya', dd='Весна', reports=True, cards=True),
        TeamEntry('vesna_faruzan_diona_cmc', dd='Весна', reports=True, cards=True),
        TeamEntry('vesna_faruzan_odette_cmc', dd='Весна', reports=True, cards=True),
        TeamEntry('vesna_faruzan_odette_vodya', dd='Весна', reports=True, cards=True),
        TeamEntry('vesna_vodya_odette_cmc', dd='Весна', reports=True, cards=True),
    )),
    TeamGroup('Мидзуки', STELLAR, (
        TeamEntry('mizuki_anastasia_vodya_odette', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_anastasia_vodya_cmc', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_anastasia_odette_faruzan_sacfrag', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_diona_cmc_faruzan', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_cmc_odette', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_cmc_odette_sacfrag', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_diona_odette', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_diona_odette_sacfrag', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_faruzan_qiqi_odette', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_qiqi_cmc_faruzan', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_sucrose_cmc_odette', dd='Мидзуки', reports=True, cards=True),
        TeamEntry('mizuki_vodya_odette_cmc', dd='Мидзуки', reports=True, cards=True),
    )),
    TeamGroup('Ли Юэ', LIYUE, (
        TeamEntry('chongyun_ping_vodya_qingping', dd='Чун Юнь'),
        TeamEntry('chongyun_ping_qingping_zhongli', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Цин Пин', 'Чжунли'),
                  generated=True),
        TeamEntry('chongyun_ping_qingping_shenhe', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Цин Пин', 'Шэнь Хэ'),
                  generated=True),
        TeamEntry('chongyun_ping_qingping_escoffier', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Цин Пин', 'Эскоффье'),
                  generated=True),
        TeamEntry('chongyun_ping_qingping_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Цин Пин', 'Николь'),
                  generated=True),
        TeamEntry('chongyun_ping_vodya_zhongli', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Водяница', 'Чжунли'),
                  generated=True),
        TeamEntry('chongyun_ping_vodya_shenhe', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Водяница', 'Шэнь Хэ'),
                  generated=True),
        TeamEntry('chongyun_ping_vodya_escoffier', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Водяница', 'Эскоффье'),
                  generated=True),
        TeamEntry('chongyun_ping_vodya_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Водяница', 'Николь'),
                  generated=True),
        TeamEntry('chongyun_ping_zhongli_shenhe', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Чжунли', 'Шэнь Хэ'),
                  generated=True),
        TeamEntry('chongyun_ping_zhongli_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Чжунли', 'Николь'),
                  generated=True),
        TeamEntry('chongyun_ping_shenhe_escoffier', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Шэнь Хэ', 'Эскоффье'),
                  generated=True),
        TeamEntry('chongyun_ping_shenhe_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Мадам Пин', 'Шэнь Хэ', 'Николь'),
                  generated=True),
        TeamEntry('chongyun_qingping_vodya_zhongli', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Цин Пин', 'Водяница', 'Чжунли'),
                  generated=True),
        TeamEntry('chongyun_qingping_vodya_shenhe', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Цин Пин', 'Водяница', 'Шэнь Хэ'),
                  generated=True),
        TeamEntry('chongyun_qingping_vodya_escoffier', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Цин Пин', 'Водяница', 'Эскоффье'),
                  generated=True),
        TeamEntry('chongyun_qingping_vodya_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Цин Пин', 'Водяница', 'Николь'),
                  generated=True),
        TeamEntry('chongyun_qingping_zhongli_shenhe', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Цин Пин', 'Чжунли', 'Шэнь Хэ'),
                  generated=True),
        TeamEntry('chongyun_qingping_zhongli_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Цин Пин', 'Чжунли', 'Николь'),
                  generated=True),
        TeamEntry('chongyun_qingping_shenhe_escoffier', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Цин Пин', 'Шэнь Хэ', 'Эскоффье'),
                  generated=True),
        TeamEntry('chongyun_qingping_shenhe_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Цин Пин', 'Шэнь Хэ', 'Николь'),
                  generated=True),
        TeamEntry('chongyun_vodya_zhongli_shenhe', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Водяница', 'Чжунли', 'Шэнь Хэ'),
                  generated=True),
        TeamEntry('chongyun_vodya_zhongli_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Водяница', 'Чжунли', 'Николь'),
                  generated=True),
        TeamEntry('chongyun_vodya_shenhe_escoffier', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Водяница', 'Шэнь Хэ', 'Эскоффье'),
                  generated=True),
        TeamEntry('chongyun_vodya_shenhe_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Водяница', 'Шэнь Хэ', 'Николь'),
                  generated=True),
        TeamEntry('chongyun_zhongli_shenhe_nicole', dd='Чун Юнь', family='chongyun_dd',
                  supports=('Чжунли', 'Шэнь Хэ', 'Николь'),
                  generated=True),
        TeamEntry('yanfei_yelan_mona_fischl', dd='Янь Фэй'),
        TeamEntry('yanfei_ping_mona_fischl', dd='Янь Фэй'),
        TeamEntry('yanfei_yelan_ping_zhongli', dd='Янь Фэй'),
        TeamEntry('yanfei_yelan_ping_qingping', dd='Янь Фэй'),
        TeamEntry('ganyu_escoffier_ping_qingping', dd='Гань Юй'),
        TeamEntry('ganyu_escoffier_ping_vodya', dd='Гань Юй'),
        TeamEntry('ganyu_qingping_ping_vodya', dd='Гань Юй'),
        TeamEntry('ganyu_shenhe_ping_vodya', dd='Гань Юй'),
        TeamEntry('ganyu_zhongli_ping_qingping', dd='Гань Юй'),
        TeamEntry('ganyu_zhongli_ping_vodya', dd='Гань Юй'),
        TeamEntry('hutao_nicole_sucrose_xingqiu', dd='Ху Тао'),
        TeamEntry('hutao_ping_citlali_xingqiu', dd='Ху Тао'),
        TeamEntry('hutao_ping_qingping_xingqiu', dd='Ху Тао'),
        TeamEntry('hutao_ping_qingping_yelan', dd='Ху Тао'),
        TeamEntry('hutao_ping_xilonen_xingqiu', dd='Ху Тао'),
        TeamEntry('hutao_ping_zhongli_yelan', dd='Ху Тао'),
        TeamEntry('hutao_xianyun_yelan_ping', dd='Ху Тао'),
        TeamEntry('hutao_xingqiu_zhongli_nicole', dd='Ху Тао'),
        TeamEntry('hutao_xingqiu_zhongli_ping', dd='Ху Тао'),
        TeamEntry('hutao_xingqiu_zhongli_yelan', dd='Ху Тао'),
        TeamEntry('hutao_yelan_citlali_ping', dd='Ху Тао'),
        TeamEntry('hutao_yelan_citlali_xingqiu', dd='Ху Тао'),
        TeamEntry('hutao_yelan_mona_fischl', dd='Ху Тао'),
        TeamEntry('hutao_ping_mona_fischl', dd='Ху Тао'),
        TeamEntry('hutao_yelan_xilonen_ping', dd='Ху Тао'),
        TeamEntry('hutao_yelan_xilonen_xingqiu', dd='Ху Тао'),
        TeamEntry('xiao_ping_qingping_faruzan', dd='Сяо', family='xiao_dd',
                  supports=('Мадам Пин', 'Цин Пин', 'Фарузан'),
                  generated=True),
        TeamEntry('xiao_ping_qingping_xianyun', dd='Сяо', family='xiao_dd',
                  supports=('Мадам Пин', 'Цин Пин', 'Сянь Юнь'),
                  generated=True),
        TeamEntry('xiao_ping_qingping_zhongli', dd='Сяо', family='xiao_dd',
                  supports=('Мадам Пин', 'Цин Пин', 'Чжунли'),
                  generated=True),
        TeamEntry('xiao_ping_faruzan_xianyun', dd='Сяо'),
        TeamEntry('xiao_ping_faruzan_zhongli', dd='Сяо', family='xiao_dd',
                  supports=('Мадам Пин', 'Фарузан', 'Чжунли'),
                  generated=True),
        TeamEntry('xiao_ping_xianyun_zhongli', dd='Сяо', family='xiao_dd',
                  supports=('Мадам Пин', 'Сянь Юнь', 'Чжунли'),
                  generated=True),
        TeamEntry('xiao_qingping_faruzan_xianyun', dd='Сяо', family='xiao_dd',
                  supports=('Цин Пин', 'Фарузан', 'Сянь Юнь'),
                  generated=True),
        TeamEntry('xiao_qingping_faruzan_zhongli', dd='Сяо', family='xiao_dd',
                  supports=('Цин Пин', 'Фарузан', 'Чжунли'),
                  generated=True),
        TeamEntry('xiao_qingping_xianyun_zhongli', dd='Сяо', family='xiao_dd',
                  supports=('Цин Пин', 'Сянь Юнь', 'Чжунли'),
                  generated=True),
        TeamEntry('xiao_faruzan_xianyun_zhongli', dd='Сяо', family='xiao_dd',
                  supports=('Фарузан', 'Сянь Юнь', 'Чжунли'),
                  generated=True),
    )),
    TeamGroup('Черновики', DRAFT, (
        TeamEntry('nefer_columbina_lauma_nilou', dd='Нефер'),
        TeamEntry('nefer_lauma_columbina_sucrose', dd='Нефер'),
        TeamEntry('zibai_linnea_columbina_illuga', dd='Цзы Бай'),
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


def builds_module(slug: str) -> str:
    return _BY_SLUG[slug].builds_module


def rosters_module(slug: str) -> str:
    return _BY_SLUG[slug].rosters_module
