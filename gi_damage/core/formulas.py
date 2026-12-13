"""
Формулы урона.

1. Обычный элементальный урон (KQM):
   https://library.keqingmains.com/combat-mechanics/damage/damage-formula

       Урон = Базовый урон × (1 + Бонус урона) × Защита × Сопротивление
              × Крит × Возвышение

2. Прямой урон звёздного рассеивания (Stellar Swirl Direct DMG):

       База = Стат × Множитель таланта × (1 + Бонус базового урона)
              × (1 + 6·МС/(МС+2000) + Бонус урона звёздной реакции)
       Итог = (База + Доп. базовый урон) × Сопротивление × Крит × Возвышение

3. Урон реакции звёздного рассеивания:

       Урон = 1446.85 × Базовый множитель × (1 + Бонус базового урона)
              × (1 + 6·МС/(МС+2000) + Бонус урона звёздной реакции)
              × Сопротивление × Крит × Возвышение

   Базовый множитель: 0.75 для анемо-рассеивания,
   2 при 1–2 стаках вихря и 3 при 3–6 стаках для крио-детонации.

4. Усиливающие реакции (Melt / Vaporize) не наносят отдельного урона:
   они умножают урон удара, который их вызвал:

       Множитель = ReactionMultiplier × (1 + 2.78·МС/(1400+МС)
                                         + ReactionBonus%)

   ReactionMultiplier = 2 для прямого направления (пиро по крио,
   гидро по пиро) и 1.5 для обратного.
"""

from __future__ import annotations

from .stats import S, Stats

#: Базовый урон реакции звёздного рассеивания на 90 ур.
STELLAR_SWIRL_BASE_DMG = 1446.85

#: Базовый множитель анемо-рассеивания
SSW_ANEMO_MULTIPLIER = 0.75

#: Базовые множители детонации вихря по количеству стаков
SSW_VORTEX_MULTIPLIER = {1: 2.0, 2: 2.0, 3: 3.0, 4: 3.0, 5: 3.0, 6: 3.0}


def em_swirl_term(em: float) -> float:
    """6·МС / (МС + 2000) — вклад мастерства стихий в звёздное рассеивание."""
    return 6.0 * em / (em + 2000.0)


# --------------------------------------------------------------------------- #
#  Усиливающие реакции (Amplifying: Melt / Vaporize)                           #
# --------------------------------------------------------------------------- #
def em_amplifying_term(em: float) -> float:
    """2.78·МС / (1400 + МС) — вклад МС в усиливающую реакцию."""
    return 2.78 * em / (1400.0 + em)


def amplifying_multiplier(multiplier: float, stats: Stats, *tags: str) -> float:
    """Множитель усиливающей реакции (Melt / Vaporize).

        ReactionMultiplier × (1 + 2.78·МС/(1400+МС) + ReactionBonus%)

    `multiplier` — базовый множитель направления реакции: 2.0 для прямого
    Melt/Vaporize, 1.5 для обратного. Итоговое значение применяется к урону
    удара, вызвавшего реакцию (после крита, сопротивления и возвышения).
    """
    return multiplier * (1.0 + em_amplifying_term(stats.em)
                         + stats.reaction_bonus(*tags))


def ssw_multiplier(stats: Stats, *tags: str) -> float:
    """(1 + 6·МС/(МС+2000) + Бонус урона звёздной реакции)."""
    return 1.0 + em_swirl_term(stats.em) + stats.ssw_bonus(*tags)

def sc_multiplier(stats: Stats, *tags: str) -> float:
    """(1 + 6·МС/(МС+2000) + Бонус урона звёздной реакции)."""
    return 1.0 + em_swirl_term(stats.em) + stats.sc_bonus(*tags)

def base_increase(stats: Stats, *tags: str) -> float:
    """(1 + Бонус базового урона) — «Base DMG Increase%»."""
    return 1.0 + stats.ssw_base_inc(*tags)

def base_increase_sc(stats: Stats, *tags: str) -> float:
    """(1 + Бонус базового урона) — «Base DMG Increase%»."""
    return 1.0 + stats.sc_base_inc(*tags)

#: Максимум стаков Polestar
POLAR_MAX_STACKS = 12


def stellar_conduct_multiplier(polar_stacks: float = 1):
    """Множитель звёздного проводника от стаков Polestar.

    1 стак -> 1; 2 -> 1.5; дальше +0.05 за стак, максимум POLAR_MAX_STACKS
    (12 -> 2.0). Стаки могут быть дробными (среднее по времени для ударов
    из кармана): формула линейна, между 1 и 2 стаками — линейный переход
    от 1 к 1.5.
    """
    polar_stacks = min(polar_stacks, POLAR_MAX_STACKS)
    if polar_stacks <= 1:
        return 1.0
    if polar_stacks < 2:
        return 1.0 + 0.5 * (polar_stacks - 1)
    return 1.5 + (polar_stacks - 2) * 0.05

# --------------------------------------------------------------------------- #
#  Лунные реакции                                                              #
# --------------------------------------------------------------------------- #
#: Множитель прямого урона лунной реакции (Direct Lunar-…), по типу реакции
LUNAR_DIRECT_FACTOR = {
    "lunar_crystallize": 1.6,
    "lunar_charged": 3.0,
    "lunar_bloom": 1.0,
}
#: Базовый множитель урона лунной реакции (Reaction Lunar-…):
#: урон = 1446.85 × множитель × …  (урона реакции лунных бутонов не существует)
LUNAR_REACTION_MULTIPLIER = {
    "lunar_crystallize": 1.6,
    "lunar_charged": 3.0,
}


def lunar_multiplier(stats: Stats, *tags: str) -> float:
    """(1 + 6·МС/(МС+2000) + лунный бонус урона)."""
    return 1.0 + em_swirl_term(stats.em) + stats.lunar_bonus(*tags)


def lunar_direct(stat_value: float, mv: float, stats: Stats, tags,
                 res_mult: float, crit: float, elevation: float,
                 flat_base: float = 0.0,
                 reaction: str = "lunar_crystallize") -> float:
    """Прямой урон лунной реакции (Direct Lunar-…)."""
    base = (LUNAR_DIRECT_FACTOR[reaction] * stat_value * mv
            * (1.0 + stats.lunar_base_inc(*tags))
            * lunar_multiplier(stats, *tags))
    return max(0.0, (base + flat_base) * res_mult * crit * (1.0 + elevation))


def lunar_reaction(multiplier: float, stats: Stats, tags,
                   res_mult: float, crit: float, elevation: float,
                   base_dmg: float = STELLAR_SWIRL_BASE_DMG,
                   flat_base: float = 0.0) -> float:
    """Урон лунной реакции (Reaction Lunar-…): 1446.85 × базовый множитель × …"""
    base = (base_dmg * multiplier
            * (1.0 + stats.lunar_base_inc(*tags))
            * lunar_multiplier(stats, *tags))
    return max(0.0, (base + flat_base) * res_mult * crit * (1.0 + elevation))


def elemental_damage(base: float, stats: Stats, tags, def_mult: float,
                     res_mult: float, crit: float, elevation: float,
                     flat_base: float = 0.0) -> float:
    """Обычный элементальный урон."""
    return max(0.0, ((base + flat_base)
                     * (1.0 + stats.dmg_bonus(*tags))
                     * def_mult
                     * res_mult
                     * crit
                     * (1.0 + elevation)))


def stellar_swirl_direct(stat_value: float, mv: float, stats: Stats, tags,
                         res_mult: float, crit: float, elevation: float,
                         flat_base: float = 0.0) -> float:
    """Прямой урон звёздного рассеивания (из талантов)."""
    base = (stat_value * mv
            * base_increase(stats, *tags)
            * ssw_multiplier(stats, *tags))
    return max(0.0, (base + flat_base) * res_mult * crit * (1.0 + elevation))

def stellar_conduct_direct(stat_value: float, mv: float, stats: Stats, tags,
                         res_mult: float, crit: float, elevation: float,
                         flat_base: float = 0.0, polar_stacks:int = 1) -> float:
    """Прямой урон звёздного проводника (из талантов)."""
    base = (stellar_conduct_multiplier(polar_stacks)*stat_value * mv
            * base_increase_sc(stats, *tags)
            * sc_multiplier(stats, *tags))
    return max(0.0, (base + flat_base) * res_mult * crit * (1.0 + elevation))


def stellar_swirl_reaction(multiplier: float, stats: Stats, tags,
                           res_mult: float, crit: float, elevation: float,
                           base_dmg: float = STELLAR_SWIRL_BASE_DMG,
                           flat_base: float = 0.0,
                           excel_compat: bool = False) -> float:
    """Урон самой реакции звёздного рассеивания.
    """
    inc = base_increase(stats, *tags)
    base = base_dmg * multiplier * inc * ssw_multiplier(stats, *tags)
    if excel_compat:
        base *= inc
    return max(0.0, (base + flat_base) * res_mult * crit * (1.0 + elevation))


def defense_multiplier(attacker_level: int, enemy_level: int,
                       def_reduction: float = 0.0, def_ignore: float = 0.0) -> float:
    """Классический множитель защиты цели (если нужно считать его, а не задавать)."""
    enemy_def = (enemy_level + 100) * max(0.0, 1.0 - def_reduction) * max(0.0, 1.0 - def_ignore)
    return (attacker_level + 100) / (attacker_level + 100 + enemy_def)


def resistance_multiplier(res: float) -> float:
    """Множитель сопротивления цели по её итоговому сопротивлению `res` (в долях).

        res < 0      ->  1 - res/2      (сопротивление в минусе работает вполсилы)
        0 <= res<0.75->  1 - res
        res >= 0.75  ->  1 / (4·res + 1)
    """
    if res < 0:
        return 1.0 - res / 2.0
    if res < 0.75:
        return 1.0 - res
    return 1.0 / (4.0 * res + 1.0)


def inverse_resistance_multiplier(mult: float) -> float:
    """Обратная функция: по готовому множителю вернуть сопротивление цели.

    Нужна, когда цель задана готовыми множителями (как в исходной таблице),
    а сверху надо доложить ещё одно снижение сопротивления.

        1.05 -> -0.10      1.15 -> -0.30      0.90 -> +0.10
    """
    if mult > 1.0:
        return 2.0 * (1.0 - mult)
    if mult >= 0.25:
        return 1.0 - mult
    return (1.0 / mult - 1.0) / 4.0


__all__ = [
    "STELLAR_SWIRL_BASE_DMG", "SSW_ANEMO_MULTIPLIER", "SSW_VORTEX_MULTIPLIER",
    "em_swirl_term", "ssw_multiplier", "base_increase",
    "em_amplifying_term", "amplifying_multiplier",
    "elemental_damage", "stellar_swirl_direct", "stellar_swirl_reaction",
    "defense_multiplier", "resistance_multiplier",
    "inverse_resistance_multiplier", "S", "Stats",
]