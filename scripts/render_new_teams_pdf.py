#!/usr/bin/env python3
"""PDF со всеми отрядами звёздного проводника и звёздного рассеивания
(все вариации из all_teams()).

    python -m scripts.render_new_teams_pdf                     # «звездные команды.pdf» (+ .html)
    python -m scripts.render_new_teams_pdf --out my.pdf --columns 1
    python -m scripts.render_new_teams_pdf --html-only         # только HTML
    python -m scripts.render_new_teams_pdf --one               # по одной команде из отряда (первой)
    python -m scripts.render_new_teams_pdf --pick -1           # … или любой по номеру (-1 — последняя)
    python -m scripts.render_new_teams_pdf --one --raw         # первая команда как есть, без базовой линии

С --one / --pick команды приводятся к базовой линии (gi_damage/data/baseline.py):
без сигнатурных оружий и созвездий, оружие Сандроне по составу отряда,
Анастасия с Артемизией R1 в Разочаровании, Одетта в Звёздном сете
с Серебряным светом R5. Список изменений печатается и попадает в PDF.

Структура: титульная сводка (все отряды, DPS по группам), дальше —
по разделу на каждого основного ДД, в разделе — карточки всех вариаций.

Фильтр по персонажам: включение/исключение кликом по имени; состояние
хранится в URL (`?inc=…&exc=…`).

PDF печатается через playwright (как PNG в scripts/render_cards):
    pip install playwright && playwright install chromium
Без playwright скрипт сохранит только HTML — его можно напечатать в PDF
из браузера (Ctrl+P, «Сохранить как PDF», включить фон).
"""

from __future__ import annotations

import argparse
import html
import importlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.data.baseline import baseline_team
from gi_damage.visual import IconStore
from gi_damage.visual.cards import CSS, SCROLL_JS, fmt, render_card
from gi_damage.visual.filters import FILTER_CSS, FILTER_HTML, FILTER_JS
from scripts.paths import STAR_TEAMS_DIR


class SharedIconStore(IconStore):
    """Иконки по номеру: <img data-i="N">, сами картинки — один раз в конце."""

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.uris: list[str] = []
        self.index: dict[str, int] = {}

    def img(self, kind: str, name: str, css_class: str = "") -> str:
        uri = self.data_uri(kind, name)
        if not uri:
            return super().img(kind, name, css_class)
        if uri not in self.index:
            self.index[uri] = len(self.uris)
            self.uris.append(uri)
        title = html.escape(name, quote=True)
        return (f'<img class="{css_class}" data-i="{self.index[uri]}" '
                f'alt="{title}" title="{title}">')

    def script(self) -> str:
        return ("<script>const ICONS=" + json.dumps(self.uris) + ";"
                "document.querySelectorAll('img[data-i]').forEach(e=>{e.src=ICONS[+e.dataset.i];});"
                "</script>")


#: (заголовок раздела, [папки в gi_damage/teams]).
#: «папка:функция» — взять отряды не из all_teams(), а из этой функции
#: (например, ростер замен swap_teams()).
GROUPS = (
    ("Сандроне", [
        "sandrone_odette_yae_danika",
        "sandrone_odette_alyosha_danika",
        "sandrone_odette_mitya_danika",
        "sandrone_anastasia_danika_odette",
        "sandrone_yae_danika_anastasia",
        "sandrone_anastasia_danika_mitya",
        "sandrone_anastasia_danika_alyosha",
        "sandrone_odette_yae_anastasia",
        "sandrone_odette_sucrose_alyosha",
        "sandrone_odette_mitya_alyosha",
        "sandrone_odette_qiqi_alyosha",
        "sandrone_yae_alyosha_odette",
        "sandrone_yae_mitya_odette",
        "sandrone_yae_odette_xilonen",
        "sandrone_odette_anastasia_alyosha",
        "sandrone_odette_anastasia_mitya",
        "sandrone_dd_odette_qiqi_mitya",
        "sandrone_dd_odette_qiqi_danika",
        "sandrone_dd_odette_diona_alyosha",
        "sandrone_dd_odette_diona_mitya",
        "sandrone_dd_odette_diona_danika",
        "sandrone_dd_odette_alyosha_vodya",
        "sandrone_dd_odette_mitya_vodya",
        "sandrone_dd_odette_mitya_sucrose",
        "sandrone_dd_odette_danika_vodya",
        "sandrone_dd_odette_danika_sucrose",
        "sandrone_dd_qiqi_diona_alyosha",
        "sandrone_dd_qiqi_diona_mitya",
        "sandrone_dd_qiqi_diona_danika",
        "sandrone_dd_qiqi_anastasia_alyosha",
        "sandrone_dd_qiqi_anastasia_mitya",
        "sandrone_dd_qiqi_anastasia_danika",
        "sandrone_dd_qiqi_alyosha_mitya",
        "sandrone_dd_qiqi_alyosha_danika",
        "sandrone_dd_qiqi_alyosha_vodya",
        "sandrone_dd_qiqi_alyosha_sucrose",
        "sandrone_dd_qiqi_mitya_danika",
        "sandrone_dd_qiqi_mitya_vodya",
        "sandrone_dd_qiqi_mitya_sucrose",
        "sandrone_dd_qiqi_danika_vodya",
        "sandrone_dd_qiqi_danika_sucrose",
        "sandrone_dd_diona_anastasia_alyosha",
        "sandrone_dd_diona_anastasia_mitya",
        "sandrone_dd_diona_anastasia_danika",
        "sandrone_dd_diona_alyosha_mitya",
        "sandrone_dd_diona_alyosha_danika",
        "sandrone_dd_diona_alyosha_vodya",
        "sandrone_dd_diona_alyosha_sucrose",
        "sandrone_dd_diona_mitya_danika",
        "sandrone_dd_diona_mitya_vodya",
        "sandrone_dd_diona_mitya_sucrose",
        "sandrone_dd_diona_danika_vodya",
        "sandrone_dd_diona_danika_sucrose",
        "sandrone_dd_anastasia_alyosha_mitya",
        "sandrone_dd_anastasia_alyosha_vodya",
        "sandrone_dd_anastasia_alyosha_sucrose",
        "sandrone_dd_anastasia_mitya_vodya",
        "sandrone_dd_anastasia_mitya_sucrose",
        "sandrone_dd_anastasia_danika_vodya",
        "sandrone_dd_anastasia_danika_sucrose",
        "sandrone_dd_odette_qiqi_yae",
        "sandrone_dd_odette_diona_yae",
        "sandrone_dd_odette_yae_vodya",
        "sandrone_dd_odette_yae_sucrose",
        "sandrone_dd_qiqi_diona_yae",
        "sandrone_dd_qiqi_anastasia_yae",
        "sandrone_dd_qiqi_alyosha_yae",
        "sandrone_dd_qiqi_mitya_yae",
        "sandrone_dd_qiqi_danika_yae",
        "sandrone_dd_qiqi_yae_vodya",
        "sandrone_dd_qiqi_yae_sucrose",
        "sandrone_dd_diona_anastasia_yae",
        "sandrone_dd_diona_alyosha_yae",
        "sandrone_dd_diona_mitya_yae",
        "sandrone_dd_diona_danika_yae",
        "sandrone_dd_diona_yae_vodya",
        "sandrone_dd_diona_yae_sucrose",
        "sandrone_dd_anastasia_alyosha_yae",
        "sandrone_dd_anastasia_mitya_yae",
        "sandrone_dd_anastasia_yae_vodya",
        "sandrone_dd_anastasia_yae_sucrose",
        "sandrone_custom_tidal_odette_alyosha_diona",
        "sandrone_custom_tidal_odette_alyosha_anastasia",
    ]),
    ("Даника (ДД)", [
        "danika_dd_odette_anastasia_mitya",
        "danika_dd_odette_anastasia_yae",
        "danika_dd_odette_anastasia_alyosha",
        "danika_dd_odette_anastasia_valera",
        "danika_dd_odette_qiqi_mitya",
        "danika_dd_odette_qiqi_yae",
        "danika_dd_odette_qiqi_alyosha",
        "danika_dd_odette_qiqi_valera",
        "danika_dd_odette_diona_mitya",
        "danika_dd_odette_diona_yae",
        "danika_dd_odette_diona_alyosha",
        "danika_dd_odette_diona_valera",
        "danika_dd_odette_mitya_yae",
        "danika_dd_odette_mitya_alyosha",
        "danika_dd_odette_mitya_valera",
        "danika_dd_odette_yae_alyosha",
        "danika_dd_odette_yae_valera",
        "danika_dd_odette_alyosha_valera",
        "danika_dd_anastasia_qiqi_mitya",
        "danika_dd_anastasia_qiqi_yae",
        "danika_dd_anastasia_qiqi_alyosha",
        "danika_dd_anastasia_qiqi_valera",
        "danika_dd_anastasia_diona_mitya",
        "danika_dd_anastasia_diona_yae",
        "danika_dd_anastasia_diona_alyosha",
        "danika_dd_anastasia_diona_valera",
        "danika_dd_anastasia_mitya_yae",
        "danika_dd_anastasia_mitya_alyosha",
        "danika_dd_anastasia_mitya_valera",
        "danika_dd_anastasia_yae_alyosha",
        "danika_dd_anastasia_yae_valera",
        "danika_dd_anastasia_alyosha_valera",
        "danika_dd_qiqi_diona_mitya",
        "danika_dd_qiqi_diona_yae",
        "danika_dd_qiqi_diona_alyosha",
        "danika_dd_qiqi_diona_valera",
        "danika_dd_qiqi_mitya_yae",
        "danika_dd_qiqi_mitya_alyosha",
        "danika_dd_qiqi_mitya_valera",
        "danika_dd_qiqi_yae_alyosha",
        "danika_dd_qiqi_yae_valera",
        "danika_dd_qiqi_alyosha_valera",
        "danika_dd_diona_mitya_yae",
        "danika_dd_diona_mitya_alyosha",
        "danika_dd_diona_mitya_valera",
        "danika_dd_diona_yae_alyosha",
        "danika_dd_diona_yae_valera",
        "danika_dd_diona_alyosha_valera",
        "danika_dd_mitya_yae_alyosha",
        "danika_dd_mitya_yae_valera",
        "danika_dd_mitya_alyosha_valera",
        "danika_dd_yae_alyosha_valera",
    ]),
    ("Сайно", [
        "cyno_danika_yae_odette",
        "cyno_anastasia_danika_odette",
        "cyno_yae_danika_anastasia",
        "cyno_odette_alyosha_diona",
        "cyno_odette_yae_alyosha",
        "cyno_odette_yae_diona",
        "cyno_yae_odette_valera",
        "cyno_yae_mitya_odette",
        "cyno_dd_odette_anastasia_mitya",
        "cyno_dd_odette_anastasia_yae",
        "cyno_dd_odette_anastasia_alyosha",
        "cyno_dd_odette_anastasia_valera",
        "cyno_dd_odette_qiqi_mitya",
        "cyno_dd_odette_qiqi_danika",
        "cyno_dd_odette_qiqi_yae",
        "cyno_dd_odette_qiqi_alyosha",
        "cyno_dd_odette_qiqi_valera",
        "cyno_dd_odette_diona_mitya",
        "cyno_dd_odette_diona_danika",
        "cyno_dd_odette_diona_valera",
        "cyno_dd_odette_mitya_danika",
        "cyno_dd_odette_mitya_alyosha",
        "cyno_dd_odette_mitya_valera",
        "cyno_dd_odette_danika_alyosha",
        "cyno_dd_odette_danika_valera",
        "cyno_dd_odette_alyosha_valera",
        "cyno_dd_anastasia_qiqi_mitya",
        "cyno_dd_anastasia_qiqi_danika",
        "cyno_dd_anastasia_qiqi_yae",
        "cyno_dd_anastasia_qiqi_alyosha",
        "cyno_dd_anastasia_qiqi_valera",
        "cyno_dd_anastasia_diona_mitya",
        "cyno_dd_anastasia_diona_danika",
        "cyno_dd_anastasia_diona_yae",
        "cyno_dd_anastasia_diona_alyosha",
        "cyno_dd_anastasia_diona_valera",
        "cyno_dd_anastasia_mitya_danika",
        "cyno_dd_anastasia_mitya_yae",
        "cyno_dd_anastasia_mitya_alyosha",
        "cyno_dd_anastasia_mitya_valera",
        "cyno_dd_anastasia_danika_alyosha",
        "cyno_dd_anastasia_danika_valera",
        "cyno_dd_anastasia_yae_alyosha",
        "cyno_dd_anastasia_yae_valera",
        "cyno_dd_anastasia_alyosha_valera",
        "cyno_dd_qiqi_diona_mitya",
        "cyno_dd_qiqi_diona_danika",
        "cyno_dd_qiqi_diona_yae",
        "cyno_dd_qiqi_diona_alyosha",
        "cyno_dd_qiqi_diona_valera",
        "cyno_dd_qiqi_mitya_danika",
        "cyno_dd_qiqi_mitya_yae",
        "cyno_dd_qiqi_mitya_alyosha",
        "cyno_dd_qiqi_mitya_valera",
        "cyno_dd_qiqi_danika_yae",
        "cyno_dd_qiqi_danika_alyosha",
        "cyno_dd_qiqi_danika_valera",
        "cyno_dd_qiqi_yae_alyosha",
        "cyno_dd_qiqi_yae_valera",
        "cyno_dd_qiqi_alyosha_valera",
        "cyno_dd_diona_mitya_danika",
        "cyno_dd_diona_mitya_yae",
        "cyno_dd_diona_mitya_alyosha",
        "cyno_dd_diona_mitya_valera",
        "cyno_dd_diona_danika_yae",
        "cyno_dd_diona_danika_alyosha",
        "cyno_dd_diona_danika_valera",
        "cyno_dd_diona_yae_alyosha",
        "cyno_dd_diona_yae_valera",
        "cyno_dd_diona_alyosha_valera",
    ]),
    ("Митя (ДД)", [
        "mitya_danika_yae_odette",
        "mitya_anastasia_danika_odette",
        "mitya_anastasia_yae_odette",
        "mitya_odette_sucrose_valera",
        "mitya_odette_yae_valera",
        "mitya_odette_anastasia_valera",
        "mitya_odette_danika_valera",
        "mitya_anastasia_yae_valera",
        "mitya_dd_odette_danika_sucrose",
        "mitya_dd_odette_yae_sucrose",
        "mitya_dd_anastasia_danika_yae",
        "mitya_dd_anastasia_danika_valera",
        "mitya_dd_anastasia_danika_sucrose",
        "mitya_dd_anastasia_yae_sucrose",
        "mitya_dd_anastasia_valera_sucrose",
    ]),
    ("Крио ГГ (ДД)", [
        "cryo_mc_yae_danika_odette",
        "cryo_mc_anastasia_danika_odette",
        "cryo_mc_anastasia_mitya_odette",
        "cryo_mc_anastasia_mitya_danika",
        "cryo_mc_anastasia_yae_odette",
        "cryo_mc_odette_sucrose_alyosha",
        "cryo_mc_anastasia_odette_alyosha",
        "cryo_mc_qiqi_danika_odette",
        "cryo_mc_anastasia_danika_qiqi",
        "cryo_mc_dd_odette_qiqi_mitya",
        "cryo_mc_dd_odette_qiqi_yae",
        "cryo_mc_dd_odette_qiqi_alyosha",
        "cryo_mc_dd_odette_diona_mitya",
        "cryo_mc_dd_odette_diona_danika",
        "cryo_mc_dd_odette_diona_yae",
        "cryo_mc_dd_odette_diona_alyosha",
        "cryo_mc_dd_odette_mitya_danika",
        "cryo_mc_dd_odette_mitya_yae",
        "cryo_mc_dd_odette_mitya_alyosha",
        "cryo_mc_dd_odette_mitya_vodya",
        "cryo_mc_dd_odette_mitya_sucrose",
        "cryo_mc_dd_odette_danika_alyosha",
        "cryo_mc_dd_odette_danika_vodya",
        "cryo_mc_dd_odette_danika_sucrose",
        "cryo_mc_dd_odette_yae_alyosha",
        "cryo_mc_dd_odette_yae_vodya",
        "cryo_mc_dd_odette_yae_sucrose",
        "cryo_mc_dd_odette_alyosha_vodya",
        "cryo_mc_dd_anastasia_qiqi_mitya",
        "cryo_mc_dd_anastasia_qiqi_yae",
        "cryo_mc_dd_anastasia_qiqi_alyosha",
        "cryo_mc_dd_anastasia_diona_mitya",
        "cryo_mc_dd_anastasia_diona_danika",
        "cryo_mc_dd_anastasia_diona_yae",
        "cryo_mc_dd_anastasia_diona_alyosha",
        "cryo_mc_dd_anastasia_mitya_yae",
        "cryo_mc_dd_anastasia_mitya_alyosha",
        "cryo_mc_dd_anastasia_mitya_vodya",
        "cryo_mc_dd_anastasia_mitya_sucrose",
        "cryo_mc_dd_anastasia_danika_yae",
        "cryo_mc_dd_anastasia_danika_alyosha",
        "cryo_mc_dd_anastasia_danika_vodya",
        "cryo_mc_dd_anastasia_danika_sucrose",
        "cryo_mc_dd_anastasia_yae_alyosha",
        "cryo_mc_dd_anastasia_yae_vodya",
        "cryo_mc_dd_anastasia_yae_sucrose",
        "cryo_mc_dd_anastasia_alyosha_vodya",
        "cryo_mc_dd_anastasia_alyosha_sucrose",
        "cryo_mc_dd_qiqi_diona_mitya",
        "cryo_mc_dd_qiqi_diona_yae",
        "cryo_mc_dd_qiqi_mitya_danika",
        "cryo_mc_dd_qiqi_mitya_yae",
        "cryo_mc_dd_qiqi_mitya_alyosha",
        "cryo_mc_dd_qiqi_mitya_vodya",
        "cryo_mc_dd_qiqi_mitya_sucrose",
        "cryo_mc_dd_qiqi_danika_yae",
        "cryo_mc_dd_qiqi_danika_sucrose",
        "cryo_mc_dd_qiqi_yae_alyosha",
        "cryo_mc_dd_qiqi_yae_vodya",
        "cryo_mc_dd_qiqi_yae_sucrose",
        "cryo_mc_dd_qiqi_alyosha_sucrose",
        "cryo_mc_dd_diona_mitya_danika",
        "cryo_mc_dd_diona_mitya_yae",
        "cryo_mc_dd_diona_mitya_alyosha",
        "cryo_mc_dd_diona_mitya_vodya",
        "cryo_mc_dd_diona_mitya_sucrose",
        "cryo_mc_dd_diona_danika_yae",
        "cryo_mc_dd_diona_danika_sucrose",
        "cryo_mc_dd_diona_yae_alyosha",
        "cryo_mc_dd_diona_yae_vodya",
        "cryo_mc_dd_diona_yae_sucrose",
        "cryo_mc_dd_diona_alyosha_sucrose",
        "cryo_mc_dd_mitya_danika_yae",
        "cryo_mc_dd_mitya_danika_alyosha",
        "cryo_mc_dd_mitya_danika_vodya",
        "cryo_mc_dd_mitya_yae_alyosha",
        "cryo_mc_dd_mitya_yae_vodya",
        "cryo_mc_dd_mitya_alyosha_vodya",
        "cryo_mc_dd_danika_yae_alyosha",
        "cryo_mc_dd_danika_yae_vodya",
        "cryo_mc_dd_yae_alyosha_vodya",
    ]),
    ("Анастасия (ДД)", [
        "anastasia_dd_danika_mitya_odette",
        "anastasia_dd_danika_yae_odette",
        "anastasia_dd_danika_alyosha_odette",
        "anastasia_dd_sucrose_alyosha_diona",
        "anastasia_dd_qiqi_sucrose_alyosha",
        "anastasia_dd_qiqi_odette_alyosha",
        "anastasia_dd_diona_odette_alyosha",
        "anastasia_dd_odette_qiqi_mitya",
        "anastasia_dd_odette_qiqi_danika",
        "anastasia_dd_odette_diona_mitya",
        "anastasia_dd_odette_diona_danika",
        "anastasia_dd_odette_alyosha_mitya",
        "anastasia_dd_odette_alyosha_vodya",
        "anastasia_dd_odette_mitya_vodya",
        "anastasia_dd_odette_danika_vodya",
        "anastasia_dd_qiqi_diona_alyosha",
        "anastasia_dd_qiqi_diona_mitya",
        "anastasia_dd_qiqi_diona_danika",
        "anastasia_dd_qiqi_alyosha_mitya",
        "anastasia_dd_qiqi_alyosha_danika",
        "anastasia_dd_qiqi_alyosha_vodya",
        "anastasia_dd_qiqi_mitya_danika",
        "anastasia_dd_qiqi_mitya_vodya",
        "anastasia_dd_qiqi_danika_vodya",
        "anastasia_dd_diona_alyosha_mitya",
        "anastasia_dd_diona_alyosha_danika",
        "anastasia_dd_diona_alyosha_vodya",
        "anastasia_dd_diona_mitya_danika",
        "anastasia_dd_diona_mitya_vodya",
        "anastasia_dd_diona_danika_vodya",
        "anastasia_dd_odette_sucrose_alyosha",
        "anastasia_dd_odette_sucrose_mitya",
        "anastasia_dd_odette_sucrose_danika",
        "anastasia_dd_qiqi_sucrose_mitya",
        "anastasia_dd_qiqi_sucrose_danika",
        "anastasia_dd_diona_sucrose_mitya",
        "anastasia_dd_diona_sucrose_danika",
        "anastasia_dd_odette_qiqi_yae",
        "anastasia_dd_odette_diona_yae",
        "anastasia_dd_odette_alyosha_yae",
        "anastasia_dd_odette_sucrose_yae",
        "anastasia_dd_odette_yae_vodya",
        "anastasia_dd_qiqi_diona_yae",
        "anastasia_dd_qiqi_alyosha_yae",
        "anastasia_dd_qiqi_mitya_yae",
        "anastasia_dd_qiqi_danika_yae",
        "anastasia_dd_qiqi_sucrose_yae",
        "anastasia_dd_qiqi_yae_vodya",
        "anastasia_dd_diona_alyosha_yae",
        "anastasia_dd_diona_mitya_yae",
        "anastasia_dd_diona_danika_yae",
        "anastasia_dd_diona_sucrose_yae",
        "anastasia_dd_diona_yae_vodya",
    ]),
    ("Ризли", [
        "wriothesley_anastasia_danika_odette",
        "wriothesley_yae_danika_odette",
        "wriothesley_anastasia_odette_mitya",
        "wriothesley_odette_mitya_nicole",
        "wriothesley_odette_yae_nicole",
        "wriothesley_dd_odette_anastasia_yae",
        "wriothesley_dd_odette_mitya_danika",
        "wriothesley_dd_odette_mitya_sucrose",
        "wriothesley_dd_odette_mitya_yae",
        "wriothesley_dd_odette_danika_sucrose",
        "wriothesley_dd_odette_yae_sucrose",
        "wriothesley_dd_anastasia_mitya_danika",
        "wriothesley_dd_anastasia_mitya_sucrose",
        "wriothesley_dd_anastasia_mitya_yae",
        "wriothesley_dd_anastasia_danika_sucrose",
        "wriothesley_dd_anastasia_danika_yae",
        "wriothesley_dd_anastasia_yae_sucrose",
    ]),
    ("Весна", [
        "vesna_anastasia_vodya_odette",
        "vesna_anastasia_odette_faruzan",
        "vesna_anastasia_cmc_vodya",
        "vesna_faruzan_diona_cmc",
        "vesna_faruzan_odette_cmc",
        "vesna_faruzan_odette_vodya",
        "vesna_vodya_odette_cmc",
    ]),
    ("Мидзуки", [
        "mizuki_anastasia_vodya_odette",
        "mizuki_anastasia_vodya_cmc",
        "mizuki_anastasia_odette_faruzan_sacfrag",
        "mizuki_diona_cmc_faruzan",
        "mizuki_faruzan_cmc_odette",
        "mizuki_faruzan_cmc_odette_sacfrag",
        "mizuki_faruzan_diona_odette",
        "mizuki_faruzan_diona_odette_sacfrag",
        "mizuki_faruzan_qiqi_odette",
        "mizuki_qiqi_cmc_faruzan",
        "mizuki_sucrose_cmc_odette",
        "mizuki_vodya_odette_cmc",
    ]),
)

#: ширина страницы PDF (px). На ней помещаются 2 карточки в ряд.
PAGE_WIDTH = 1700
PAGE_HEIGHT = 1150

PRINT_CSS = """
@page{size:{W}px {H}px;margin:0}
html,body{-webkit-print-color-adjust:exact;print-color-adjust:exact}
.card{break-inside:avoid;page-break-inside:avoid}
/* раскладка карточки «в одну строку» — только для PDF и широких экранов;
   на телефоне она обрезала таблицу урона на уровне DPS */
@media print,(min-width:901px){
  .body{flex-wrap:nowrap}
  .mid{flex:1 1 250px;min-width:250px}
  .mid th,.mid td{padding:4px 5px;white-space:nowrap;font-size:12.5px}
  .info{flex:0 0 180px;min-width:180px}
}
@media(max-width:600px){
  .group h1{margin:14px 12px 0;font-size:19px}
  .group .sub{margin:4px 12px 0}
  .summary{margin:0 8px 20px;width:calc(100% - 16px)}
  .summary td.bar{width:22%}
}
.group{break-before:page;page-break-before:always}
.group h1{margin:18px 20px 0;font-size:22px}
.group .sub{margin:4px 20px 0;color:var(--mute);font-size:12px}
.cover h1{font-size:26px}
.cover .meta{margin:6px 20px 14px;color:var(--mute)}
.summary{margin:0 20px 24px;border-collapse:collapse;width:calc(100% - 40px)}
.summary th{text-align:left;padding:5px 8px}
.summary td{padding:4px 8px;border-bottom:1px solid #2a2b33;font-size:13px}
.summary td.g{color:var(--line);font-weight:700;padding-top:10px;border-bottom:1px solid #4a4b55}
.summary td.dps{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;width:110px}
.summary td.bar{width:34%}
.summary td.bar i{display:block;height:8px;background:var(--bar);border-radius:2px}
.summary td.t{color:var(--mute);text-align:right;width:70px}
.summary-box{margin:0 20px 24px}
.summary-box>summary{cursor:pointer;color:var(--line);font-weight:700;padding:6px 0;list-style-position:inside}
.summary-box .summary{margin:8px 0 0;width:100%}
"""


def pick_teams(teams: dict, pick: int | None = None) -> dict:
    """Отобрать команды отряда.

    pick=None — все вариации (как раньше);
    pick=0    — только первая; pick=-1 — только последняя; любой другой
                номер — по порядку в all_teams() (как в Python-списке).
    Номер за пределами списка берётся по краю (первая / последняя команда).
    """
    if pick is None or not teams:
        return teams
    items = list(teams.items())
    i = max(-len(items), min(pick, len(items) - 1))
    name, team = items[i]
    return {name: team}


def collect(pick: int | None = None, baseline: bool = False):
    """([(группа, [(папка, [TeamResult...]), ...]), ...], {имя команды: [изменения]})

    pick — см. pick_teams(): None = все вариации, 0 = по одной (первой).
    Отбор идёт до расчёта, так что с pick скрипт работает быстрее.
    baseline — привести каждую команду к базовой линии (baseline_team()).
    """
    out, changes = [], {}
    for title, folders in GROUPS:
        items = []
        for entry in folders:
            folder, _, func = entry.partition(":")
            try:
                module = importlib.import_module(f"gi_damage.teams.{folder}.builds")
                teams = pick_teams(getattr(module, func or "all_teams")(), pick)
                results = []
                for team in teams.values():
                    if baseline:
                        team, ch = baseline_team(team)
                        changes[team.display_name] = ch
                    results.append(team.compute())
            except Exception as exc:  # отряд не собирается — пропускаем, остальные считаем
                print(f"  {entry}: ПРОПУЩЕН — {type(exc).__name__}: {exc}")
                continue
            items.append((entry, results))
            print(f"  {entry}: {len(results)} вар.")
            if baseline:
                for r in results:
                    for c in changes[r.team_name]:
                        print(f"      - {c}")
        if items:
            out.append((title, items))
    return out, changes


def render(groups, columns: int, title: str, changes: dict | None = None,
           note: str = "") -> str:
    store = SharedIconStore()
    best = max(r.dps for _, items in groups for _, rs in items for r in rs) or 1.0
    total = sum(len(rs) for _, items in groups for _, rs in items)

    rows = []
    for gtitle, items in groups:
        rows.append(f"<tr><td class='g' colspan='4'>{html.escape(gtitle)}</td></tr>")
        results = sorted((r for _, rs in items for r in rs), key=lambda r: -r.dps)
        for r in results:
            rows.append(
                f"<tr><td>{html.escape(r.team_name)}</td>"
                f"<td class='bar'><i style='width:{r.dps / best * 100:.1f}%'></i></td>"
                f"<td class='dps'>{fmt(r.dps)}</td>"
                f"<td class='t'>{r.rotation_time:g} с</td></tr>")
    note_html = f"<p class='meta'>{html.escape(note)}</p>" if note else ""
    cover = (f"<div class='cover'><h1>{html.escape(title)}</h1>"
             f"<p class='meta'>{total} вариаций в {sum(len(i) for _, i in groups)} отрядах. "
             f"Внутри разделов — по убыванию DPS.</p>{note_html}"
             f"<details class='summary-box'><summary>Таблица DPS — {total} вариаций</summary>"
             f"<table class='summary'><thead><tr><th>Отряд</th><th></th>"
             f"<th style='text-align:right'>DPS</th><th style='text-align:right'>Ротация</th>"
             f"</tr></thead><tbody>{''.join(rows)}</tbody></table>"
             "</details></div>")

    sections = []
    index = 0
    for gtitle, items in groups:
        cards = []
        for folder, results in items:
            for r in results:
                cards.append(render_card(r, store, index))
                index += 1
        n = sum(len(rs) for _, rs in items)
        sections.append(
            f"<div class='group'><h1>{html.escape(gtitle)}</h1>"
            f"<p class='sub'>{n} вариаций</p>"
            f"<div class='grid' style='--cols:{max(1, columns)}'>{''.join(cards)}</div></div>")

    css = (FILTER_CSS + CSS
           + PRINT_CSS.replace("{W}", str(PAGE_WIDTH)).replace("{H}", str(PAGE_HEIGHT)))
    return (f"<!doctype html><html lang='ru'><head><meta charset='utf-8'>"
            f"<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{html.escape(title)}</title><style>{css}</style></head><body>"
            f"{FILTER_HTML}{cover}{''.join(sections)}"
            f"{store.script()}{FILTER_JS}{SCROLL_JS}</body></html>")


def render_changes(groups, changes: dict | None) -> str:
    """Таблица «что изменено ради базовой линии» (пусто без baseline)."""
    if not changes:
        return ""
    rows = []
    for gtitle, items in groups:
        for _, rs in items:
            for r in rs:
                ch = changes.get(r.team_name) or ["без изменений"]
                rows.append(f"<tr><td>{html.escape(r.team_name)}</td>"
                            f"<td>{'<br>'.join(html.escape(c) for c in ch)}</td></tr>")
    return ("<h1 style='font-size:20px'>Приведение к базовой линии</h1>"
            "<p class='meta'>Без сигн и созвездий (кроме C6 Алеша, C6 Валера, C1 Яэ, C1 Ризли, "
            "C1 Сайно, C2 Мидзуки, C6 Фарузан, C6 Диона, C6 Сахароза; Крио ГГ — C6R5). Сандроне: Клинок искупления при 2+ электро, иначе Тень волны "
            "при хиле (Ци Ци / Алеша / Диона), иначе Магический супермеч. Анастасия с Артемизией — "
            "R1 и Разочарование; Одетта — Разочарование (проводник) или 2+2 на АТК (рассеивание) и Серебряный свет R5.</p>"
            "<table class='summary'><thead><tr><th>Отряд</th><th>Изменения</th></tr></thead>"
            f"<tbody>{''.join(rows)}</tbody></table>")


def to_pdf(html_path: Path, pdf_path: Path) -> Path:
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError as exc:
        raise RuntimeError("Для PDF нужен playwright: "
                           "pip install playwright && playwright install chromium") from exc
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception as exc:  # браузер не скачан
            raise RuntimeError("playwright не нашёл Chromium: "
                               "python -m playwright install chromium") from exc
        page = browser.new_page(viewport={"width": PAGE_WIDTH, "height": PAGE_HEIGHT})
        page.goto(html_path.resolve().as_uri())
        # Иконки теперь общие и подставляются скриптом из ICONS; перед печатью
        # дожидаемся, пока все <img data-i> реально загрузятся.
        page.wait_for_function(
            "() => [...document.querySelectorAll('img[data-i]')]"
            ".every(i => i.complete && i.naturalWidth > 0)",
            timeout=15000,
        )
        page.pdf(path=str(pdf_path), width=f"{PAGE_WIDTH}px", height=f"{PAGE_HEIGHT}px",
                 print_background=True, prefer_css_page_size=True)
        browser.close()
    return pdf_path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=STAR_TEAMS_DIR / "звездные команды.pdf")
    ap.add_argument("--columns", type=int, default=2)
    ap.add_argument("--title", default=None)
    ap.add_argument("--raw", action="store_true",
                    help="с --one/--pick: брать команду как есть, без базовой линии")
    ap.add_argument("--html-only", action="store_true", help="не печатать PDF")
    sel = ap.add_mutually_exclusive_group()
    sel.add_argument("--one", action="store_const", const=0, dest="pick",
                     help="из каждого отряда только одна команда — первая")
    sel.add_argument("--pick", type=int, default=None, metavar="N",
                     help="из каждого отряда только команда номер N "
                          "(0 — первая, -1 — последняя)")
    args = ap.parse_args()

    print("Считаю отряды:")
    baseline = args.pick is not None and not args.raw
    title = args.title or ("Отряды на базовой линии" if baseline
                           else "Звёздные команды")
    groups, changes = collect(args.pick, baseline)
    pdf_path = Path(args.out)
    html_path = pdf_path.with_suffix(".html")
    html_path.parent.mkdir(parents=True, exist_ok=True)
    html_path.write_text(render(groups, args.columns, title, changes), encoding="utf-8")
    print(f"HTML: {html_path.resolve()}")
    if args.html_only:
        return 0
    try:
        print(f"PDF:  {to_pdf(html_path, pdf_path).resolve()}")
    except RuntimeError as exc:
        print(f"PDF не создан: {exc}")
        print("HTML можно напечатать в PDF из браузера (Ctrl+P, включить фон).")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
