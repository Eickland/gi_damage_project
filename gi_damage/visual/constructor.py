"""Сборка боевой карточки по выбору пользователя (конструктор).

Модуль используется HTTP-микросервисом ``scripts.constructor_server``:
* ``catalog()`` — список уже посчитанных отрядов;
* ``catalog_team(team_id)`` — доступные оружия/сеты/созвездия/пресеты;
* ``build_card(team_id, selection)`` — собрать и посчитать выбранный вариант;
  возвращает HTML/CSS обычной карточки (``summary_html``/``summary_css``,
  через ``cards.render_card``), подробную боевую (``card``) и
  предупреждения (``warnings``).

Композиция отряда фиксирована: меняются только созвездия, оружие, наборы
артефактов и пресеты сабстатов. Для пересборки используются те же правила,
что и в ``standard_rosters`` (уникальные 4-сеты, Изумрудная тень, C6 Мидзуки,
главные статы Сайно и т.п.).
"""

from __future__ import annotations

import importlib
import threading
from dataclasses import replace
from typing import Dict, List, Mapping, Optional, Sequence, Tuple

from ..core.engine import Team
from ..data.artifacts_presets import ARTIFACT_PRESETS, PRESET_ORDER
from ..teams import catalog
from . import standard_rosters as SR
from .cards import CSS as CARD_CSS, render_card
from .combat_card import build_team_card, detect_substat_preset
from .icons import IconStore

# --------------------------------------------------------------------------- #
#  Кэши                                                                        #
# --------------------------------------------------------------------------- #
_lock = threading.RLock()
_module_cache: Dict[str, object] = {}
_base_cache: Dict[str, Team] = {}
_catalog_cache: Dict[str, dict] = {}
_make_ok_cache: Dict[str, bool] = {}


def _module(team_id: str):
    with _lock:
        module = _module_cache.get(team_id)
        if module is not None:
            return module
    module = importlib.import_module(catalog.builds_module(team_id))
    with _lock:
        _module_cache[team_id] = module
    return module


def base_team(team_id: str) -> Team:
    with _lock:
        team = _base_cache.get(team_id)
        if team is not None:
            return team
    module = _module(team_id)
    teams = module.all_teams()
    if not teams:
        raise ValueError(f"{team_id}: all_teams() вернул пусто")
    team = next(iter(teams.values()))
    with _lock:
        _base_cache[team_id] = team
    return team


def _make_team_matches_base(team_id: str, base: Team) -> bool:
    """Проверить, воспроизводит ли make_team(**базовые kwargs) базовый отряд."""
    with _lock:
        if team_id in _make_ok_cache:
            return _make_ok_cache[team_id]
    module = _module(team_id)
    kw = SR._base_kwargs(module)
    ok = False
    if kw is not None:
        try:
            probe = module.make_team("база", **kw)
            ok = SR._same(probe.compute().dps, base.compute().dps)
        except Exception:
            ok = False
    with _lock:
        _make_ok_cache[team_id] = ok
    return ok


# --------------------------------------------------------------------------- #
#  Пресеты                                                                     #
# --------------------------------------------------------------------------- #
def _preset_key(preset_map: Mapping[str, float]) -> Optional[str]:
    for key in PRESET_ORDER:
        name, _description, stats = ARTIFACT_PRESETS[key]
        if stats == preset_map:
            return key
    return None


def _detected_preset(build) -> Optional[str]:
    found = detect_substat_preset(build.extra_stats)
    if found is None:
        return None
    return _preset_key(found[1])


def _apply_preset(team: Team, char: str, preset_id: str) -> Team:
    build = team.build(char)
    old = detect_substat_preset(build.extra_stats)
    if old is None:
        raise ValueError(f"{char}: не удалось определить текущий пресет артефактов")
    _old_name, old_map = old
    _name, _description, new_map = ARTIFACT_PRESETS[preset_id]

    extra = dict(build.extra_stats)
    for key, value in old_map.items():
        extra[key] = extra.get(key, 0.0) - value
    for key, value in new_map.items():
        extra[key] = extra.get(key, 0.0) + value
    extra = {key: value for key, value in extra.items() if abs(value) > 1e-9}
    return SR._swap(team, char, replace(build, extra_stats=extra))


# --------------------------------------------------------------------------- #
#  Каталог                                                                     #
# --------------------------------------------------------------------------- #
def catalog_team(team_id: str) -> dict:
    with _lock:
        cached = _catalog_cache.get(team_id)
        if cached is not None:
            return cached

    base = base_team(team_id)
    characters = []
    for index, build in enumerate(base.builds):
        char = build.name
        weapons = SR._options(char, "weapon", build)
        artifacts = SR._options(char, "artifacts", build)
        weapon_index = next(
            (i for i, w in enumerate(weapons) if SR._wkey(w) == SR._wkey(build.weapon)),
            0,
        )
        artifact_index = next(
            (i for i, a in enumerate(artifacts) if SR._akey(a) == SR._akey(build.artifacts)),
            0,
        )
        preset_id = _detected_preset(build)

        preset_options = [
            {"id": key, "label": ARTIFACT_PRESETS[key][0],
             "description": ARTIFACT_PRESETS[key][1]}
            for key in PRESET_ORDER
        ]
        if preset_id is None:
            preset_options = [{"id": "", "label": "Не менять", "description": ""}]

        characters.append({
            "id": f"c{index}",
            "name": char,
            "element": build.element,
            "element_label": {
                "anemo": "Анемо", "geo": "Гео", "electro": "Электро",
                "dendro": "Дендро", "hydro": "Гидро", "pyro": "Пиро",
                "cryo": "Крио", "physical": "Физический",
            }.get(build.element, build.element),
            "faction": build.character.faction,
            "options": {
                "constellations": [
                    {"id": str(c), "label": f"C{c}", "description": ""}
                    for c in range(7)
                ],
                "weapons": [
                    {"id": f"w{i}", "label": SR._label("weapon", weapon),
                     "description": ""}
                    for i, weapon in enumerate(weapons)
                ],
                "artifacts": [
                    {"id": f"a{i}", "label": SR._label("artifacts", arts),
                     "description": ""}
                    for i, arts in enumerate(artifacts)
                ],
                "presets": preset_options,
            },
            "selected": {
                "constellation": str(build.constellation),
                "weapon": f"w{weapon_index}",
                "artifacts": f"a{artifact_index}",
                "preset": preset_id or "",
            },
        })

    result = {"id": team_id, "name": base.display_name,
              "characters": characters}
    with _lock:
        _catalog_cache[team_id] = result
    return result


# --------------------------------------------------------------------------- #
#  Сборка выбранного варианта                                                  #
# --------------------------------------------------------------------------- #
def _find_option(options: Sequence[dict], option_id: str) -> int:
    for index, option in enumerate(options):
        if option["id"] == option_id:
            return index
    raise ValueError(f"неизвестный вариант: {option_id!r}")


def _selection_for(team: Team, catalog: dict,
                   selection: Mapping[str, Mapping[str, str]]) -> List[dict]:
    """Развернуть id выбора в реальные объекты оружия/сетов/пресетов."""
    resolved = []
    for index, build in enumerate(team.builds):
        char = catalog["characters"][index]
        chosen = dict(char["selected"])
        chosen.update(selection.get(char["id"], {}))

        options = char["options"]
        weapon_index = _find_option(options["weapons"], chosen["weapon"])
        artifact_index = _find_option(options["artifacts"], chosen["artifacts"])
        preset_id = chosen.get("preset", "") or ""
        if preset_id and preset_id not in ARTIFACT_PRESETS:
            raise ValueError(f"неизвестный пресет: {preset_id!r}")

        resolved.append({
            "id": char["id"],
            "name": build.name,
            "build": build,
            "constellation": int(chosen["constellation"]),
            "weapon": SR._options(build.name, "weapon", build)[weapon_index],
            "artifacts": SR._options(build.name, "artifacts", build)[artifact_index],
            "preset": preset_id,
        })
    return resolved


def _build_direct(team_id: str, base: Team, resolved: Sequence[dict]) -> Team:
    """Пересобрать отряд без make_team: через <char>_build или замену полей."""
    module = _module(team_id)
    team = base
    for item in resolved:
        char = item["name"]
        old = team.build(char)
        fn = SR._build_fn(module, char)
        used_fn = False
        if fn is not None:
            try:
                maker = SR._Maker(module, base, char, "c")
                new_build = maker._call_fn(fn, {
                    "constellation": item["constellation"],
                    "weapon": item["weapon"],
                    "artifacts": item["artifacts"],
                })
                used_fn = True
            except Exception:
                new_build = replace(
                    old,
                    constellation=item["constellation"],
                    weapon=item["weapon"],
                    artifacts=tuple(SR._flat(item["artifacts"])),
                )
        else:
            new_build = replace(
                old,
                constellation=item["constellation"],
                weapon=item["weapon"],
                artifacts=tuple(SR._flat(item["artifacts"])),
            )
        if not used_fn and char == "Сайно" and item["weapon"] is not old.weapon:
            new_build = replace(
                new_build, extra_stats=SR._cyno_main(old, item["weapon"]))
        team = SR._swap(team, char, new_build)
    return team


def _build_via_make_team(team_id: str, base: Team, resolved: Sequence[dict]) -> Optional[Team]:
    module = _module(team_id)
    if not _make_team_matches_base(team_id, base):
        return None
    kw = SR._base_kwargs(module)
    if kw is None:
        return None
    for item in resolved:
        old = base.build(item["name"])
        for axis, key in (("c", "constellation"), ("weapon", "weapon"),
                          ("artifacts", "artifacts")):
            value = item[key]
            base_value = {"c": old.constellation, "weapon": old.weapon,
                          "artifacts": old.artifacts}[axis]
            same = (value == base_value if axis != "artifacts"
                    else SR._akey(value) == SR._akey(base_value))
            if same:
                continue
            param = SR._team_param(module, item["name"], axis)
            if param is None:
                return None
            kw[param] = value
    tries = [kw]
    # Некоторые make_team ждут один набор, а не кортеж.
    only_single = dict(kw)
    changed = False
    for key, value in only_single.items():
        if isinstance(value, tuple) and len(value) == 1:
            only_single[key] = value[0]
            changed = True
    if changed:
        tries.append(only_single)
    for kwargs in tries:
        try:
            team = module.make_team("конструктор", **kwargs)
            team.compute()
            return replace(team, name=base.name)
        except Exception:
            continue
    return None


def _scope_card_css(css: str, scope: str) -> str:
    """Ограничить селекторы ``cards.CSS`` одной обёрткой.

    ``render_card`` рассчитан на самостоятельную страницу, поэтому его CSS
    задаёт переменные ``:root`` и стили ``html, body``. Для встраивания в
    страницу конструктора переносим эти правила на обёртку карточки, а
    остальные селекторы делаем её потомками.
    """
    out: List[str] = []
    i = 0
    n = len(css)
    while i < n:
        if css.startswith("/*", i):
            end = css.find("*/", i + 2)
            if end < 0:
                out.append(css[i:])
                break
            out.append(css[i:end + 2])
            i = end + 2
            continue
        if css[i].isspace():
            out.append(css[i])
            i += 1
            continue
        j = i
        while j < n:
            if css.startswith("/*", j):
                end = css.find("*/", j + 2)
                j = n if end < 0 else end + 2
                continue
            if css[j] in "{;}":
                break
            j += 1
        if j >= n:
            out.append(css[i:])
            break
        if css[j] != "{":
            out.append(css[i:j + 1])
            i = j + 1
            continue
        prelude = css[i:j].strip()
        depth = 1
        k = j + 1
        while k < n and depth:
            if css.startswith("/*", k):
                end = css.find("*/", k + 2)
                k = n if end < 0 else end + 2
                continue
            if css[k] == "{":
                depth += 1
            elif css[k] == "}":
                depth -= 1
            if depth == 0:
                break
            k += 1
        inner = css[j + 1:k]
        if prelude.startswith(("@media", "@supports", "@layer")):
            out.append(prelude + "{" + _scope_card_css(inner, scope) + "}")
        elif prelude.startswith("@"):
            out.append(css[i:k + 1])
        else:
            selectors = []
            for raw in prelude.split(","):
                selector = raw.strip()
                if not selector:
                    continue
                if selector in (":root", "html", "body"):
                    scoped = scope
                elif selector == "*":
                    scoped = scope + " *"
                else:
                    scoped = scope + " " + selector
                if scoped not in selectors:
                    selectors.append(scoped)
            out.append(", ".join(selectors) + "{" + inner + "}")
        i = k + 1
    return "".join(out)


_CARD_CSS_CACHE: Optional[str] = None


def _constructor_card_css() -> str:
    global _CARD_CSS_CACHE
    if _CARD_CSS_CACHE is None:
        _CARD_CSS_CACHE = _scope_card_css(
            CARD_CSS, ".constructor-summary")
    return _CARD_CSS_CACHE


def build_card(team_id: str, selection: Mapping[str, Mapping[str, str]],
               store: IconStore | None = None) -> dict:
    """Собрать карточки по выбору. Возвращает HTML/CSS обычной карточки,
    подробную боевую карточку и предупреждения."""
    base = base_team(team_id)
    catalog = catalog_team(team_id)
    resolved = _selection_for(base, catalog, selection)

    warnings: List[str] = []
    team = _build_via_make_team(team_id, base, resolved)
    if team is None:
        team = _build_direct(team_id, base, resolved)

    # Правила уникальных 4-сетов, Изумрудной тени и C6 Мидзуки — те же,
    # что в standard_rosters.
    for item in resolved:
        old = base.build(item["name"])
        if SR._akey(item["artifacts"]) != SR._akey(old.artifacts):
            team, note = SR._apply_rules(
                team, base, item["name"], "artifacts", item["artifacts"])
            if team is None:
                raise ValueError(note)
            if note:
                warnings.append(note)
        if item["constellation"] != old.constellation:
            team, note = SR._apply_rules(
                team, base, item["name"], "c", item["constellation"])
            if team is None:
                raise ValueError(note)
            if note:
                warnings.append(note)

    # Пресеты меняем последними: они не влияют на выбор сетов.
    for item in resolved:
        if item["preset"]:
            current = team.build(item["name"])
            if _detected_preset(current) != item["preset"]:
                team = _apply_preset(team, item["name"], item["preset"])

    team = replace(team, name=base.name)
    result = team.compute()
    store = store or IconStore()
    card = build_team_card(team_id, team, store, result)
    # В названии конструктора не должно оставаться старого оружия из
    # базового team_name — показываем только созвездия и имена.
    card["name"] = ", ".join(
        f"C{build.constellation} {build.name}" for build in team.builds)
    return {
        "summary_html": render_card(result, store),
        "summary_css": _constructor_card_css(),
        "card": card,
        "warnings": warnings,
    }
