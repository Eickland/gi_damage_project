"""
Наборы артефактов.

ВАЖНО: главные и побочные статы конкретных предметов сюда НЕ вносятся —
они задаются в сборке (Build.extra_stats). Здесь только эффекты наборов.
"""

from __future__ import annotations

from ..core.buffs import OTHERS, SELF, TEAM, Buff, temp
from ..core.entities import ArtifactSet
from ..core.stats import S
from .factions import LIYUE, NATLAN, WITCHCRAFT
from .tags import *

# --------------------------------------------------------------------------- #
INSTRUCTOR = ArtifactSet(
    name="Инструктор",
    pieces=4,
    stats_by_pieces={
        # 2 предмета: +80 МС носителю набора
        2: {S.BASE_EM: 80.0},
    },
    buffs_by_pieces={
        # 4 предмета: после срабатывания реакции +120 МС ВСЕМ членам отряда
        # (включая носителя) на 8 с. Условие срабатывания не моделируется —
        # считаем, что окно INST открыто.
        4: (
            Buff(S.BASE_EM, 120.0, target=TEAM, requires=(INST,), temporary=True,
                 source="Инструктор 4ч: +120 МС всему отряду"),
        ),
    },
    note="",
)

VIRIDESCENT = ArtifactSet(
    name="Изумрудная тень",
    pieces=4,
    buffs_by_pieces={
        4: (
            Buff("res_reduction.cryo", 0.40, target=TEAM, requires=(VV_CRYO,), temporary=True,
                 source="Изумрудная тень 4ч: -40% сопр. к стихии рассеивания"),
            Buff("res_reduction.pyro", 0.40, target=TEAM, requires=(VV_PYRO,), temporary=True,
                 source="Изумрудная тень 4ч: -40% сопр. к стихии рассеивания"),
            Buff("res_reduction.hydro", 0.40, target=TEAM, requires=(VV_HYDRO,), temporary=True,
                 source="Изумрудная тень 4ч: -40% сопр. к стихии рассеивания"),
            Buff("res_reduction.electro", 0.40, target=TEAM, requires=(VV_ELECTRO,), temporary=True,
                 source="Изумрудная тень 4ч: -40% сопр. к стихии рассеивания"),
            Buff(S.SSW_BONUS, 0.20, target=SELF, requires=(ON,),
             source="+20% урона звёздного рассеивания"),
        ),
    },
    note=("2ч: +15% анемо урона; 4ч: +60% урона рассеивания, +20% к урону звездного рассеивания и -40% сопр. цели "
          "к стихии рассеивания."),
)

MILLELITH = ArtifactSet(
    name="Милеллит",
    pieces=4,
    stats_by_pieces={2:{S.HP_PCT: 0.2}},
    buffs_by_pieces={
        4: (Buff(S.ATK_PCT, 0.2, target=TEAM,
                 source="Милеллит 4ч: +20% атаки всему отряду"),
            )
        },
    note="",
)

NOBLESSE = ArtifactSet(
    name="Знать",
    pieces=4,
    buffs_by_pieces={
        2: (Buff(f"{S.DMG_BONUS}.burst", 0.20, target=SELF,
                 source="Знать 2ч: +20% урона взрыва"),),
        4: (Buff(S.ATK_PCT, 0.2, target=TEAM, requires=(NOBLE,), temporary=True,
                 source="Знать 4ч: +20% атаки всему отряду"),
            )
        },
    note="",
)

GLADIATOR = ArtifactSet(
    name="Гладиатор",
    pieces=2,
    stats_by_pieces={2: {S.ATK_PCT: 0.18}},
    note="2ч: +18% АТК.",
)

HEART_OF_FORGE = ArtifactSet(
    name="Сердце горна",
    pieces=4,
    stats_by_pieces={
        # 2 предмета: +18% атаки носителю
        2: {S.ATK_PCT: 0.18},
    },
    buffs_by_pieces={
        4: (Buff(S.SSW_BONUS, 0.50, target=TEAM,
         source="Сердце горна 4ч:+50% урона звёздного команде"),
            Buff(S.SC_BONUS, 0.50, target=TEAM,
         source="Сердце горна 4ч:+50% урона звёздного команде"),
            Buff(S.ATK_PCT, 0.12, target=SELF,
         source="Сердце горна 4ч:+12% атаки носителю"))
        },
    note="",
)

SCARLET_PROOF = ArtifactSet(
    name="Багряное доказательство",
    pieces=4,
    stats_by_pieces={
        # 2 предмета: +18% атаки носителю
        2: {S.ATK_PCT: 0.18},
    },
    buffs_by_pieces={
        4: (Buff(S.SSW_BONUS, 0.40, target=SELF,
         source="Багряное доказательство 4ч:+40% урона звёздного рассеивания"),
            Buff(S.CRIT_VALUE, 0.32, target=SELF,
         source="Багряное доказательство 4ч:+16% крит шанса носителю"))
        },
    note="",
)

DISENCHANTMENT = ArtifactSet(
    name="Разочарование",
    pieces=4,
    stats_by_pieces={
        # 2 предмета: +18% атаки носителю
        2: {S.ATK_PCT: 0.18},
    },
    buffs_by_pieces={
        4: (Buff(S.SC_BONUS, 0.40, target=SELF,
         source="Разочарование 4ч:+40% урона звёздного проводника"),
            Buff(S.CRIT_VALUE,
                 lambda ctx: 0.32 if ctx.team_has_model("stellar_conduct") else 0.0,
                 target=SELF,
         source="Разочарование 4ч:+16% крит шанса носителю (только в отрядах звёздного проводника)"))
        },
    note="",
)

VOURUKASHA = ArtifactSet(
    name = "Сияние Вурукаши",
    pieces=2,
    stats_by_pieces={
        2: {S.HP_PCT: 0.2},
    },    
)

AUBADE = ArtifactSet(
    name = "Рассветная песнь",
    pieces=4,
    stats_by_pieces={
        2: {S.BASE_EM: 80},
    },
    buffs_by_pieces={
        4: (Buff(S.LUNAR_BONUS, 0.60, target=SELF, requires=(OFF,),
                 source="Рассветная песнь 4ч: +60% урона лунных реакций вне поля"),),
        4: (Buff(S.LUNAR_BONUS, 0.60, target=SELF, requires=(AUBADE_SPECIAL,),
                 source="Рассветная песнь 4ч: +60% урона лунных реакций для ударов на поле, занимающие менее 3с после переключения персонажа"),),
    },
)

NIGHT_SKY = ArtifactSet(
    name = "Ночь открытия неба",
    pieces=4,
    stats_by_pieces={
        2: {S.BASE_EM: 80},
    },
    buffs_by_pieces={
        # 4 части работают только в «Лунном знамении» (2+ персонажа Нодкрая):
        # значение КШ соответствует «Высшему сиянию».
        4: (Buff(S.CRIT_VALUE, 0.30 * 2, target=SELF, requires=(MOON_OMEN,),
                 source="Ночь открытия неба 4ч: +30% крит. шанса (Лунное знамение)"),
            Buff(S.LUNAR_BONUS, 0.10, target=TEAM, requires=(MOON_OMEN,),
                 source="Ночь открытия неба 4ч: +10% урона лунных реакций отряду (Лунное знамение)"),),
    },
)

SERENADE = ArtifactSet(
    name = "Серенада",
    pieces=4,
    buffs_by_pieces={
        # 4 части работают только в «Лунном знамении» (2+ персонажа Нодкрая):
        # +120 МС соответствует «Высшему сиянию».
        4: (Buff(S.BASE_EM, 120.0, target=TEAM, requires=(MOON_OMEN,),
                 source="Серенада 4ч: +120 МС отряду (Лунное знамение)"),
            Buff(S.LUNAR_BONUS, 0.10, target=TEAM, requires=(MOON_OMEN,),
                 source="Серенада 4ч: +10% урона лунных реакций отряду (Лунное знамение)"),),
    },
)

# --------------------------------------------------------------------------- #
#  Дар небес — набор для персонажей Ведьмовства                                #
# --------------------------------------------------------------------------- #
#: Стихии, для которых создаются отдельные ключи dmg_bonus.<стихия>.
_ELEMENTS = ("anemo", "geo", "electro", "dendro", "hydro", "pyro", "cryo")


def _wearer_element_bonus(element: str, amount: float):
    """Бонус урона элементу носителя, только если носитель — Ведьмовство."""
    def value(ctx) -> float:
        if ctx.owner_faction() != WITCHCRAFT:
            return 0.0
        return amount if ctx.owner_element() == element else 0.0
    return value


CELESTIAL_GIFT = ArtifactSet(
    name="Дар небес",
    pieces=4,
    buffs_by_pieces={
        4: (
            # Базовый эффект: +20% урона элемента носителя (Ведьмовство).
            *[Buff(f"{S.DMG_BONUS}.{element}",
                   _wearer_element_bonus(element, 0.20), target=TEAM,
                   excludes=(WITCHCRAFT_COVEN,),
                   source="Дар небес 4ч: +20% урона элемента носителя "
                          "(Ведьмовство)")
              for element in _ELEMENTS],
            # Резонанс Ведьмовства: +40% урона элемента носителя.
            *[Buff(f"{S.DMG_BONUS}.{element}",
                   _wearer_element_bonus(element, 0.40), target=TEAM,
                   requires=(WITCHCRAFT_COVEN,),
                   source="Дар небес 4ч: +40% урона элемента носителя "
                          "(резонанс Ведьмовства)")
              for element in _ELEMENTS],
            # Элемент активного персонажа: даём общим бонусом урона ударам
            # на поле, не выясняя конкретную стихию. Если стихия совпадает
            # со стихией носителя, бонусы одного типа не складываются —
            # в этом случае уже работает +40% элементу носителя выше.
            Buff(S.DMG_BONUS,
                 lambda ctx: (0.40 if (
                     ctx.owner_faction() == WITCHCRAFT
                     and ctx.recipient_element() != ctx.owner_element()
                 ) else 0.0),
                 target=TEAM, requires=(ON, WITCHCRAFT_COVEN),
                 source="Дар небес 4ч: +40% урона элемента активного персонажа "
                        "(резонанс Ведьмовства)"),
        ),
    },
    note="4ч: бонус урона элемента носителя-Ведьмовства; с резонансом "
         "Ведьмовства — 40% элементу носителя и активного персонажа. "
         "2ч (восстановление энергии) в проекте не моделируется: ВЭ нет в статах.",
)

#: Свиток героя: 4ч — бонус урона элемента носителя и элемента,
#: которого в отряде больше всего; при равенстве — элемента ДД по времени.
HERO_SCROLL_BASE = 0.12
HERO_SCROLL_NATLAN = 0.40


def _hero_scroll_bonus(element: str):
    def value(ctx) -> float:
        amount = (HERO_SCROLL_NATLAN
                  if ctx.owner_faction() == NATLAN else HERO_SCROLL_BASE)
        if element == ctx.owner_element():
            return amount
        second = ctx.majority_element() or ctx.dd_element()
        return amount if element == second else 0.0
    return value


HERO_SCROLL = ArtifactSet(
    name="Свиток героя",
    pieces=4,
    buffs_by_pieces={
        4: tuple(
            Buff(f"{S.DMG_BONUS}.{element}", _hero_scroll_bonus(element),
                 target=TEAM,
                 source="Свиток героя 4ч: +12% урона элемента носителя "
                        "и самого частого элемента отряда "
                        "(Натлан: 40%)")
            for element in _ELEMENTS
        ),
    },
    note="4ч: +12% (Натлан: +40%) урона элемента носителя и элемента, "
         "которого в отряде больше всего; при равенстве — элемента ДД. "
         "Один и тот же элемент не получает бонус дважды.",
)

DEEPWOOD = ArtifactSet(
    name = "Воспоминания леса",
    pieces=4,
    stats_by_pieces={
        2: {"dmg_bonus.dendro": 0.15},
    },
    buffs_by_pieces={
        4: (Buff("res_reduction.dendro", 0.30, target=TEAM,
                 source="Воспоминания леса 4ч: −30% дендро сопротивления"),),
    },
)

SHIMENAWA = ArtifactSet(
    name="Воспоминания Симэнавы",
    pieces=4,
    stats_by_pieces={
        # 2 предмета: +18% АТК носителю.
        2: {S.ATK_PCT: 0.18},
    },
    buffs_by_pieces={
        # 4 предмета: +50% урона обычной, заряженной и атаки в падении.
        4: (
            Buff(f"{S.DMG_BONUS}.normal", 0.50, target=SELF,
                 source="Воспоминания Симэнавы 4ч: +50% урона обычной атаки"),
            Buff(f"{S.DMG_BONUS}.charged", 0.50, target=SELF,
                 source="Воспоминания Симэнавы 4ч: +50% урона заряженной атаки"),
            Buff(f"{S.DMG_BONUS}.plunge", 0.50, target=SELF,
                 source="Воспоминания Симэнавы 4ч: +50% урона атаки в падении"),
        ),
    },
    note="2ч: +18% АТК; 4ч: +50% урона обычной, заряженной и атаки в падении.",
)

GOLDEN_TROUPE = ArtifactSet(
    name="Золотая труппа",
    pieces=4,
    stats_by_pieces={2: {"dmg_bonus.skill": 0.20}},
    buffs_by_pieces={
        4: (
            Buff("dmg_bonus.skill", 0.25, target=SELF,
                 source="Золотая труппа 4ч: +25% урона навыка"),
            Buff("dmg_bonus.skill", 0.25, target=SELF, requires=(OFF,),
                 source="Золотая труппа 4ч: +25% урона навыка вне поля"),
        ),
    },
    note="2ч: +20% урона навыка; 4ч: ещё +25%, +25% вне поля.",
)

BLIZZARD = ArtifactSet(
    name="Заблудший в метели",
    pieces=4,
    stats_by_pieces={2: {"dmg_bonus.cryo": 0.15}},
    buffs_by_pieces={
        4: (Buff(S.CRIT_RATE, 0.20, target=SELF,
                 source="Заблудший в метели 4ч: +20% КШ по крио"),),
    },
    note="2ч: +15% крио; 4ч: +20% крит. шанса по крио.",
)

GILDED = ArtifactSet(
    name="Позолоченные сны",
    pieces=4,
    stats_by_pieces={2: {S.BASE_EM: 80}},
    buffs_by_pieces={
        4: (
            Buff(S.ATK_PCT, lambda ctx: 0.14 * ctx.count_allies(same_element=True),
                 target=SELF,
                 source="Позолоченные сны 4ч: +14% АТК за союзника той же стихии (до 3)"),
            Buff(S.BASE_EM, lambda ctx: 50.0 * ctx.count_allies(same_element=False),
                 target=SELF,
                 source="Позолоченные сны 4ч: +50 МС за союзника иной стихии (до 3)"),
        ),
    },
)


STELLAR_SET = ArtifactSet(
    name="Эпохальное пришествие",
    pieces=4,
    stats_by_pieces={
        # 2 предмета: +18% атаки носителю
        2: {S.ATK_PCT: 0.18},
    },
    buffs_by_pieces={
        4: (Buff("crit_value.cryo", 0.80, target=SELF,
                 source="Звёздный сет 4ч: +40% крит. шанса носителю (работает и вне поля)"),),
    },
    note="",
)

LONG_NIGHT_OATH = ArtifactSet(
    name="Клятва долгой ночи",
    pieces=4,
    stats_by_pieces={
        2: {"dmg_bonus.plunge":0.25},
        
        4: {"dmg_bonus.plunge":0.75}
    }
)

def _empyrean_team_bonus(ctx) -> float:
    """30% урона только просветлённым при резонансе Ли Юэ (2+ просветлённых)."""
    return (0.30 if ctx.has(ENLIGHTENED_RESONANCE) and ctx.has(ENLIGHTENED)
            else 0.0)


EMPYREAN = ArtifactSet(
    name="Эмпирейское бытие",
    pieces=4,
    buffs_by_pieces={
        4: (
            Buff(f"{S.DMG_BONUS}.skill", 0.25, target=SELF,
                 source="Эмпирейское бытие 4ч: +25% урона навыка"),
            Buff(f"{S.DMG_BONUS}.burst", 0.25, target=SELF,
                 source="Эмпирейское бытие 4ч: +25% урона взрыва"),
            Buff(S.DMG_BONUS, _empyrean_team_bonus, target=TEAM,
                 source="Эмпирейское бытие 4ч: +30% урона элементам "
                        "только просветлённым при резонансе Ли Юэ "
                        "(2+ просветлённых)"),
        ),
    },
    note="4ч: +25% урона навыка и взрыва носителю; +30% урона всеми "
         "элементами только просветлённым при резонансе Ли Юэ "
         "(2+ просветлённых).",
)

RISING_WINDS = ArtifactSet(
    name="Восходящие ветра",
    pieces=4,
    stats_by_pieces={
        2: {S.ATK_PCT:0.18},
        
        4: {S.ATK_PCT:0.25}
    }
)


ALL = {a.name: a for a in (INSTRUCTOR, VIRIDESCENT, MILLELITH, HEART_OF_FORGE,
                           CELESTIAL_GIFT, SHIMENAWA, HERO_SCROLL, GLADIATOR,
                           EMPYREAN, BLIZZARD, GOLDEN_TROUPE)}
