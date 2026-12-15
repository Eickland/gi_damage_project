"""
Движок расчёта: отряд, разрешение статов по состояниям, урон.

Порядок работы
--------------
1. `StatResolver` считает статы каждого персонажа для каждого нужного
   СОСТОЯНИЯ (набора тегов). Постоянные баффы применяются всегда,
   временные — только если их теги входят в состояние.
2. Динамические баффы (зависящие от статов других персонажей) разрешаются
   итеративно: значения берутся с предыдущей итерации. По умолчанию 4 прохода —
   этого хватает для цепочек вида «МС Сахарозы → МС Мидзуки → бонус отряду».
3. Каждый источник урона считается отдельно для каждого своего «вхождения»
   (состояние + количество ударов).
4. Реакции считаются для всех персонажей и распределяются по долям.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Dict, FrozenSet, Iterable, List, Mapping, Optional, Sequence, Tuple

from .buffs import Buff, BuffContext, State, state
from .entities import Build, Enemy
from .formulas import (amplifying_multiplier, defense_multiplier, elemental_damage, lunar_direct,
                       lunar_reaction, stellar_swirl_direct,
                       stellar_swirl_reaction,stellar_conduct_direct)
from .reactions import ReactionEvent, distribute, pick_primary
from .sources import ELEMENTAL, STELLAR_SWIRL,STELLAR_CONDUCT, LUNAR_MODELS, LUNAR, DamageSource
from .stats import S, Stats, crit_multiplier
from .cycle import Phase

# --------------------------------------------------------------------------- #
#  Конфигурация расчёта                                                        #
# --------------------------------------------------------------------------- #
#: тег «на поле» (см. data/tags.py: ON)
ON_FIELD = "on_field"

@dataclass
class Config:
    """Настройки движка.

    excel_compat — воспроизводить поведение исходной таблицы Excel:
                   множитель (1 + «Base stellar swirl DMG%») применяется дважды
                   в уроне РЕАКЦИИ звёздного рассеивания.
                   False = строго по формуле (один раз).
    resolve_passes — сколько итераций разрешения динамических баффов.
    """

    excel_compat: bool = False
    resolve_passes: int = 4


# --------------------------------------------------------------------------- #
#  Разрешение статов                                                           #
# --------------------------------------------------------------------------- #
class StatResolver:
    """Считает статы персонажа в заданном состоянии."""

    #: условный «владелец» для баффов, заданных на уровне отряда
    TEAM_OWNER = "__team__"

    def __init__(self, builds: Sequence[Build], passes: int = 4,
                 team_buffs: Sequence[Buff] = (),
                 team_tags: Iterable[str] = (),
                 character_tags: Optional[Mapping[str, Iterable[str]]] = None,
                 rotation_time: float = 0.0):
        self.builds: Dict[str, Build] = {b.name: b for b in builds}
        self.passes = max(1, passes)
        self._base: Dict[str, Stats] = {n: b.base_stats() for n, b in self.builds.items()}
        # Теги фракций/резонансов: team_tags действуют на весь отряд,
        # character_tags — только на конкретного персонажа (метка фракции).
        self.team_tags = frozenset(team_tags)
        self.character_tags: Dict[str, FrozenSet[str]] = {
            name: frozenset(tags)
            for name, tags in (character_tags or {}).items()
        }
        #: время текущей ротации; доступно баффам через BuffContext.rotation_time
        self.rotation_time = rotation_time
        # (владелец, бафф) для всего отряда
        self._buffs: List[Tuple[str, Buff]] = []
        for b in builds:
            self._buffs.extend(b.all_buffs())
        # Отрядные баффы (резонанс, еда, статуи и т.п.) — учитываются ОДИН раз,
        # независимо от количества сборок. Владелец у них условный, поэтому
        # адресуйте их через TEAM или через явные имена персонажей;
        # SELF/OTHERS здесь смысла не имеют.
        for b in team_buffs:
            self._buffs.append((self.TEAM_OWNER, b))
        self._cache: Dict[Tuple[str, State, int], Stats] = {}
        self._depth = self.passes - 1  # текущий «уровень» для внешних запросов

    # -- публичный API ------------------------------------------------------- #
    def base(self, character: str) -> Stats:
        """Статы без единого баффа отряда (строки вида «EM no % buff»)."""
        return self._base[character]

    def effective_state(self, character: str, st: State | Iterable[str]) -> State:
        """Состояние с добавленными тегами фракций и резонансов."""
        out = frozenset(st) | self.team_tags
        extra = self.character_tags.get(character)
        if extra:
            out |= extra
        return out

    def stats(self, character: str, st: State | Iterable[str]) -> Stats:
        return self._compute(character, frozenset(st), self._depth)

    def previous(self, character: str, st: State) -> Stats:
        """Значение с предыдущей итерации (для динамических баффов)."""
        return self._compute(character, frozenset(st), max(0, self._current_depth - 1))

    def active_buffs(self, character: str, st: State | Iterable[str]) -> List[Tuple[str, Buff]]:
        """Все баффы, которые действуют на персонажа в состоянии `st`.

        Возвращает список пар (владелец, Buff) в том же порядке, в котором
        движок применяет их при расчёте статов. Полезно для отчётов:
        «сколько баффов поймал персонаж в этом окне».
        """
        st = self.effective_state(character, st)
        return [(owner, bf) for owner, bf in self._buffs
                if bf.applies_to(owner, character) and bf.active_in(st)]

    # -- внутреннее ---------------------------------------------------------- #
    _current_depth = 0

    def _compute(self, character: str, st: State, depth: int) -> Stats:
        st = self.effective_state(character, st)
        key = (character, st, depth)
        cached = self._cache.get(key)
        if cached is not None:
            return cached
        result = self._base[character].copy()
        prev_depth = self._current_depth
        self._current_depth = depth
        try:
            for owner, bf in self._buffs:
                if not bf.applies_to(owner, character):
                    continue
                if not bf.active_in(st):
                    continue
                if callable(bf.value):
                    if depth == 0:
                        continue  # на нулевой итерации динамические баффы не применяем
                    ctx = BuffContext(self, owner, character, st)
                    value = bf.value(ctx)
                else:
                    value = float(bf.value)
                result.add(bf.stat, value)
        finally:
            self._current_depth = prev_depth
        self._cache[key] = result
        return result


# --------------------------------------------------------------------------- #
#  Результаты                                                                  #
# --------------------------------------------------------------------------- #
@dataclass
class HitResult:
    source: str
    state: State
    count: float
    per_hit: float

    @property
    def total(self) -> float:
        return self.per_hit * self.count


@dataclass
class CharacterResult:
    name: str
    hits: List[HitResult] = field(default_factory=list)
    reaction: float = 0.0
    reaction_breakdown: Dict[str, float] = field(default_factory=dict)

    @property
    def direct(self) -> float:
        return sum(h.total for h in self.hits)

    @property
    def total(self) -> float:
        return self.direct + self.reaction

    def by_source(self) -> Dict[str, float]:
        out: Dict[str, float] = {}
        for h in self.hits:
            out[h.source] = out.get(h.source, 0.0) + h.total
        return out


@dataclass(frozen=True)
class BuildSetup:
    """Снимок того, из чего собран персонаж, — для отчётов и сравнений."""

    character: str
    constellation: int
    weapon: str
    artifacts: str
    time: float

    def describe(self) -> str:
        parts = [f"C{self.constellation}"]
        if self.weapon:
            parts.append(self.weapon)
        if self.artifacts:
            parts.append(self.artifacts)
        return " · ".join(parts)


@dataclass
class TeamResult:
    team_name: str
    characters: Dict[str, CharacterResult]
    rotation_time: float
    #: раскладка отряда: имя -> BuildSetup. Нужна, чтобы отчёт мог показать,
    #: что в переборе осталось постоянным, а что заменяется.
    setup: Dict[str, "BuildSetup"] = field(default_factory=dict)
    rotation: str = ""
    #: сколько персонажей каждой фракции было в отряде
    factions: Dict[str, int] = field(default_factory=dict)
    #: активные резонансы фракций, например «Нодкрай — Лунное знамение (2)»
    resonances: Tuple[str, ...] = ()

    @property
    def dpr(self) -> float:
        """Damage per rotation — суммарный урон за ротацию."""
        return sum(c.total for c in self.characters.values())

    @property
    def dps(self) -> float:
        return self.dpr / self.rotation_time if self.rotation_time else float("nan")

    def totals(self) -> Dict[str, float]:
        return {n: c.total for n, c in self.characters.items()}


# --------------------------------------------------------------------------- #
#  Контекст отряда (для множителей таланта, зависящих от ротации)              #
# --------------------------------------------------------------------------- #
@dataclass
class TeamContext:
    rotation_time: float
    times: Dict[str, float]
    resolver: StatResolver

    def has(self, tag: str) -> bool:
        """Есть ли у отряда тег (например, резонанс Ли Юэ)."""
        return tag in self.resolver.team_tags


# --------------------------------------------------------------------------- #
#  Стаки Polestar (звёздный проводник)                                        #
# --------------------------------------------------------------------------- #
@dataclass
class PolarPlan:
    dd: str
    always: float          # постоянные стаки отряда
    dd_stacks: float       # удары ДД на поле
    pocket: float          # удары из кармана (вне поля)
    dd_share: float        # доля времени ДД на поле

    def stacks(self, character: str, st) -> float:
        on_field = ON_FIELD in st
        if on_field:
            return self.dd_stacks if character == self.dd else self.always
        return self.pocket


# --------------------------------------------------------------------------- #
#  Отряд                                                                       #
# --------------------------------------------------------------------------- #
@dataclass
class Team:
    name: str
    builds: Sequence[Build]
    enemy: Enemy = field(default_factory=Enemy)
    reactions: Sequence[ReactionEvent] = field(default_factory=tuple)
    #: баффы уровня ОТРЯДА (резонанс стихий, еда, бафферы вне сборок).
    #: Применяются ровно один раз — в отличие от Build.extra_buffs, которые
    #: с target=TEAM продублируются, если положить их в несколько сборок.
    buffs: Sequence[Buff] = field(default_factory=tuple)
    rotation: str = ""
    config: Config = field(default_factory=Config)
    #: если задано — используется вместо суммы времён персонажей
    rotation_time_override: Optional[float] = None
    phases: Sequence[Phase] = field(default_factory=tuple)
    #: ДД отряда (для стаков Polestar). None — у кого больше всего времени.
    dd: Optional[str] = None

    # ---- вспомогательное --------------------------------------------------- #
    @property
    def rotation_time(self) -> float:
        if self.rotation_time_override is not None:
            return self.rotation_time_override
        return sum(b.time for b in self.builds)

    @property
    def display_name(self) -> str:
        """Название для отчётов: R в «CxRy» — пробуждение сигнатурного оружия
        персонажа, с другим оружием R0 (gi_damage/data/signatures.py)."""
        from ..data.signatures import display_name
        return display_name(self.name, self.builds)

    def build(self, name: str) -> Build:
        for b in self.builds:
            if b.name == name:
                return b
        raise KeyError(name)

    def elements(self) -> Dict[str, str]:
        return {b.name: b.element for b in self.builds}

    def dd_name(self) -> str:
        """ДД отряда: явно заданный или тот, кто дольше всех на поле."""
        if self.dd is not None:
            return self.dd
        return max(self.builds, key=lambda b: b.time).name

    def faction_state(self):
        """Фракции отряда и их резонансные теги (см. data/factions.py)."""
        from ..data.factions import resolve_factions
        return resolve_factions(
            {b.name: b.character.faction for b in self.builds},
            enlightened={b.name: b.character.enlightened for b in self.builds},
        )

    def stat_resolver(self) -> "StatResolver":
        """Разрешитель статов с учётом фракций/резонансов отряда."""
        factions = self.faction_state()
        return StatResolver(self.builds, self.config.resolve_passes, self.buffs,
                            team_tags=factions.team_tags,
                            character_tags=factions.member_tags,
                            rotation_time=self.rotation_time)

    def polar_plan(self) -> "PolarPlan":
        """Стаки Polestar для ударов отряда.

        постоянные = сумма polar_always всех персонажей;
        ДД (удары на поле)       = постоянные + polar_on_field ДД;
        удары из кармана (вне поля) = постоянные + polar_on_field ДД × доля
                                       времени ДД на поле в ротации;
        саппорт на поле (не ДД)  = постоянные.
        """
        dd = self.dd_name()
        always = sum(b.polar_always() for b in self.builds)
        dd_build = self.build(dd)
        share = dd_build.time / self.rotation_time if self.rotation_time else 0.0
        on = dd_build.polar_on_field()
        return PolarPlan(dd=dd, always=always, dd_stacks=always + on,
                         pocket=always + on * share, dd_share=share)

    # ---- расчёт ------------------------------------------------------------ #
    def compute(self) -> TeamResult:
        phases = [p for p in self.phases if p.count > 0]
        if not phases:
            return self._compute_rotation()
        parts = []
        for ph in phases:
            builds = [ph.builds[b.name](b) if b.name in ph.builds else b
                      for b in self.builds]
            sub = replace(self, phases=(), builds=builds,
                          reactions=self.reactions if ph.reactions is None else ph.reactions,
                          rotation=ph.rotation or self.rotation)
            parts.append((ph, sub._compute_rotation()))
        return self._merge_phases(parts)    
    
    def _compute_rotation(self) -> TeamResult:
        resolver = self.stat_resolver()
        factions = self.faction_state()
        ctx = TeamContext(self.rotation_time,
                          {b.name: b.time for b in self.builds},
                          resolver)

        results = {b.name: CharacterResult(b.name) for b in self.builds}
        plan = self.polar_plan()

        # --- прямой урон ---------------------------------------------------- #
        for b in self.builds:
            multipliers = b.extra_multipliers()
            crit_mode = b.effective_crit_mode()
            for src in b.all_sources():
                for occurrence in src.occurrences:
                    if not occurrence.count:
                        continue
                    st = occurrence.state
                    stats = resolver.stats(b.name, st)
                    polar = plan.stacks(b.name, st)
                    amplifying = occurrence.amplifying or src.amplifying
                    value = self._source_damage(src, stats, b, multipliers,
                                                crit_mode, ctx, polar,
                                                amplifying=amplifying)
                    results[b.name].hits.append(
                        HitResult(src.name, st, occurrence.count, value))

        # --- урон реакций --------------------------------------------------- #
        elements = self.elements()
        for event in self.reactions:
            per_char: Dict[str, float] = {}
            for b in self.builds:
                st = frozenset(
                    {event.field_override.get(b.name, b.effective_field())}
                    | set(event.tags)
                    | (set(event.trigger_tags) if b.name == event.trigger else set())
                    | set(event.char_tags.get(b.name, ()))
                )
                stats = resolver.stats(b.name, st)
                per_char[b.name] = self._reaction_damage(event, stats, b)
            primary = pick_primary(per_char, event, elements)
            shares = distribute(per_char, primary, event.weights)
            for name, value in shares.items():
                gained = value * event.count
                results[name].reaction += gained
                results[name].reaction_breakdown[event.name] = (
                    results[name].reaction_breakdown.get(event.name, 0.0) + gained)

        setup = {
            b.name: BuildSetup(
                character=b.character.name,
                constellation=b.constellation,
                weapon=(f"{b.weapon.name} R{b.weapon.refinement}"
                        if b.weapon is not None else ""),
                artifacts="/".join(a.name for a in b.artifacts),
                time=b.time,
            )
            for b in self.builds
        }
        return TeamResult(self.display_name, results, self.rotation_time,
                          setup=setup, rotation=self.rotation,
                          factions=dict(factions.counts),
                          resonances=factions.labels())

    def _merge_phases(self, parts) -> TeamResult:
        chars: Dict[str, CharacterResult] = {}
        for ph, res in parts:
            for name, cr in res.characters.items():
                out = chars.setdefault(name, CharacterResult(name))
                for h in cr.hits:
                    out.hits.append(HitResult(h.source, h.state,
                                              h.count * ph.count, h.per_hit))
                out.reaction += cr.reaction * ph.count
                for k, v in cr.reaction_breakdown.items():
                    out.reaction_breakdown[k] = (
                        out.reaction_breakdown.get(k, 0.0) + v * ph.count)

        total_time = sum(ph.count * res.rotation_time for ph, res in parts)
        # setup берём из первой фазы, время слота — суммарное за цикл
        first = parts[0][1].setup
        setup = {n: replace(s, time=sum(ph.count * res.setup[n].time
                                        for ph, res in parts))
                 for n, s in first.items()}
        rotation = " → ".join(
            dict.fromkeys(ph.rotation for ph, _ in parts if ph.rotation))
        factions = self.faction_state()
        return TeamResult(self.display_name, chars, total_time, setup=setup,
                          rotation=rotation, factions=dict(factions.counts),
                          resonances=factions.labels())

    # ---- отдельные формулы ------------------------------------------------- #
    def _source_damage(self, src: DamageSource, stats: Stats, b: Build,
                       multipliers, crit_mode: str, ctx: TeamContext,
                       polar: Optional[float] = None,
                       amplifying=None) -> float:
        tags = src.tags()
        # Стат × Множитель (+ доп. слагаемые extra_scaling, напр. «+150% МС»).
        # Дальше в формулы идёт уже готовая база с mv = 1.
        stat_value = src.base_term(stats, ctx)
        mv = 1.0
        crit = crit_multiplier(stats, src.crit_mode or crit_mode, *tags)
        res = self._res(src.element, stats, src.res_override)
        elevation = self.enemy.elevation + stats.elevation(*tags)

        if src.model == STELLAR_SWIRL:
            value = stellar_swirl_direct(
                stat_value, mv, stats, tags, res, crit, elevation,
                flat_base=src.flat_base + stats.flat_base_dmg(*tags))
        elif src.model == STELLAR_CONDUCT:
            value = stellar_conduct_direct(
                stat_value, mv, stats, tags, res, crit, elevation,
                flat_base=src.flat_base + stats.flat_base_dmg(*tags),
                polar_stacks=(src.polar_override if src.polar_override is not None
                              else polar if polar is not None else 1))
        elif src.model in LUNAR_MODELS:
            value = lunar_direct(
                stat_value, mv, stats, tags, res, crit, elevation,
                flat_base=src.flat_base + stats.flat_base_dmg(*tags),
                reaction=src.model)
        else:
            def_mult = self.enemy.def_mult if src.applies_def else 1.0
            ignore = stats.def_ignore(*tags)
            if src.applies_def and ignore:
                # Масштабируем заданный def_mult отношением формульных множителей,
                # чтобы базовая калибровка цели (0.4875) не менялась.
                lvl, elvl = b.character.level, self.enemy.level
                def_mult *= (defense_multiplier(lvl, elvl, def_ignore=ignore)
                             / defense_multiplier(lvl, elvl))
            value = elemental_damage(
                stat_value * mv, stats, tags, def_mult, res, crit, elevation,
                flat_base=src.flat_base + stats.flat_dmg(*tags))

        for m in src.multipliers:
            value *= multipliers[m](stats)
        if amplifying is not None:
            # Melt / Vaporize — множитель к урону самого удара, а не отдельный
            # источник. Теги удара добавляем к тегам реакции, чтобы работали
            # и общие "reaction_bonus", и точечные "reaction_bonus.melt".
            value *= amplifying_multiplier(amplifying.multiplier, stats,
                                           *amplifying.tags, *tags)
        return value

    def _res(self, element: str, stats: Stats, override: Optional[float]) -> float:
        """Множитель сопротивления цели для конкретного удара.

        Приоритет: res_override источника -> базовое сопротивление Enemy.res
        минус накопленные снижения -> готовый множитель Enemy.res_mult.

        Снижение сопротивления берётся из статов АТАКУЮЩЕГО в его текущем
        состоянии, поэтому оно может быть временным (работать только внутри
        окна) — ровно как любой другой бафф.
        """
        if override is not None:
            return override
        return self.enemy.res_multiplier(element, stats.res_reduction(element))

    def _reaction_damage(self, event: ReactionEvent, stats: Stats, b: Build) -> float:
        lunar = event.model in LUNAR_MODELS
        if lunar:
            tags = (event.element, event.model, LUNAR, "reaction")
        else:
            tags = (event.element, "stellar_swirl", "reaction")
        crit = crit_multiplier(stats, b.effective_crit_mode(), *tags)
        res = self._res(event.element, stats, event.res_override)
        elevation = self.enemy.elevation + stats.elevation(*tags)
        if lunar:
            return lunar_reaction(
                event.multiplier, stats, tags, res, crit, elevation,
                base_dmg=event.base_dmg, flat_base=stats.flat_base_dmg(*tags))
        return stellar_swirl_reaction(
            event.multiplier, stats, tags, res, crit, elevation,
            base_dmg=event.base_dmg, flat_base=stats.flat_base_dmg(*tags),
            excel_compat=self.config.excel_compat)
