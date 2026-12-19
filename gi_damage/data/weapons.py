"""
Оружие.

"""

from __future__ import annotations

from ..core.buffs import SELF, Buff, TEAM, temp, OTHERS
from ..core.entities import Weapon
from ..core.stats import S
from .factions import LIYUE
from .tags import TTDS, ON, OFF, ELEGY, MOON_OMEN

# --------------------------------------------------------------------------- #
WANDERER_SONG = Weapon(
    name="Песнь странника",
    base_atk=510.0,
    stats={S.CRIT_VALUE: 0.551},
    refinement=5,
    stats_by_refinement={
        5: {
            S.ATK_PCT: 0.20,
            S.BASE_EM: 80.0,
            "dmg_bonus": 0.16,
        },
    },
    note="Усредненный бонус за 6 ротаций",
)

#: Та же «Песнь странника», но элементальный бонус пассивки — электро
#: (для Яэ Мико). Значения те же, что у WANDERER_SONG.
WANDERER_SONG_ELECTRO = Weapon(
    name="Песнь странника",
    base_atk=510.0,
    stats={S.CRIT_VALUE: 0.551},
    refinement=5,
    stats_by_refinement={
        5: {
            S.ATK_PCT: 0.20,
            S.BASE_EM: 80.0,
            "dmg_bonus.electro": 0.16,
        },
    },
    note="Усредненный бонус за 6 ротаций, элементальный бонус — электро",
)

#: «Песнь странника» с крио элементальным бонусом (для Ризли).
WANDERER_SONG_CRYO = Weapon(
    name="Песнь странника",
    base_atk=510.0,
    stats={S.CRIT_VALUE: 0.551},
    refinement=5,
    stats_by_refinement={
        5: {
            S.ATK_PCT: 0.20,
            S.BASE_EM: 80.0,
            "dmg_bonus.cryo": 0.16,
        },
    },
    note="Усредненный бонус за 6 ротаций, элементальный бонус — крио",
)

def _cryo_electro_count(ctx) -> int:
    return sum(1 for el in ctx.elements().values() if el in ("cryo", "electro"))


#: За каждого крио или электро персонажа в отряде (включая носителя):
#: +20 МС и +6% урона звёздных реакций (SC и SSW) на R1, +25% за пробуждение.
WINTER = Weapon(
    name="Застывшее сердце зимы",
    base_atk=510.0,
    stats={S.CRIT_VALUE: 0.551},
    refinement=1,
    buffs_by_refinement={
        r: (Buff(S.BASE_EM, lambda ctx, k=20.0 * (1 + 0.25 * (r - 1)): k * _cryo_electro_count(ctx),
                 target=SELF,
                 source=f"Застывшее сердце зимы R{r}: +{20 * (1 + 0.25 * (r - 1)):g} МС "
                        f"за каждого крио/электро персонажа"),
            Buff(S.SC_BONUS, lambda ctx, k=0.06 * (1 + 0.25 * (r - 1)): k * _cryo_electro_count(ctx),
                 target=SELF,
                 source=f"Застывшее сердце зимы R{r}: +{0.06 * (1 + 0.25 * (r - 1)):.1%} урона "
                        f"звёздного проводника за каждого крио/электро персонажа"),
            Buff(S.SSW_BONUS, lambda ctx, k=0.06 * (1 + 0.25 * (r - 1)): k * _cryo_electro_count(ctx),
                 target=SELF,
                 source=f"Застывшее сердце зимы R{r}: +{0.06 * (1 + 0.25 * (r - 1)):.1%} урона "
                        f"звёздного рассеивания за каждого крио/электро персонажа"))
        for r in range(1, 6)
    },
    note="Пассивка зависит от числа крио/электро персонажей в отряде (с носителем).",
)

SAC_JADE = Weapon(
    name="Sacrificial Jade",
    base_atk=454.0,
    stats={S.CRIT_VALUE: 0.368*2},
    refinement=1,
    stats_by_refinement={
        1: {
            S.BASE_EM: 40,
        },
        2: {
            S.BASE_EM: 50,
        },
        3: {
            S.BASE_EM: 60,
        },
        4: {
            S.BASE_EM: 70,
        },
        5: {
            S.BASE_EM: 80,
        },
    },
    note="",
)

SUNNY_MORNING_SLEEP_IN = Weapon(
    name="Сон солнечным утром",
    base_atk=542.0,
    stats={S.BASE_EM: 265},
    refinement=1,
    stats_by_refinement={
        1: {
            S.BASE_EM: 248.0,
        },
        2: {
            S.BASE_EM: 248.0*1.25,
        },
        3: {
            S.BASE_EM: 248.0*1.5,
        },
        4: {
            S.BASE_EM: 248.0*1.75,
        },
        5: {
            S.BASE_EM: 248.0*2,
        },
    },
    note="",
)

STARCALLERS_WATCH = Weapon(
    name="Starcaller's Watch",
    base_atk=542.0,
    stats={S.BASE_EM: 265},
    refinement=1,
    stats_by_refinement={
        1: {
            S.BASE_EM: 100.0,
        },
    },
    note="",
)

RELIQUARY_OF_TRUTH = Weapon(
    name="Reliquary of Truth",
    base_atk=542.0,
    stats={S.CRIT_VALUE: 0.882},
    refinement=1,
    stats_by_refinement={
        1: {
            S.BASE_EM: 80,
            S.CRIT_VALUE: 0.16
        },
    },
    note="",
)

#: Starsealed Edict: каждое пробуждение +25% от бонусов R1
STARSEALED_K = {r: 1 + 0.25 * (r - 1) for r in range(1, 6)}
STARSEALED_SC_CD = 0.36      # R1: +36% КУ урона звёздного проводника

STARSEALED = Weapon(
    name="Starsealed Edict",
    base_atk=542.0,
    stats={S.CRIT_VALUE: 0.882},
    refinement=1,
    stats_by_refinement={
        r: {
            S.BASE_EM: (48 + 72) * k,
            S.CRIT_VALUE: 0.24 * k,
            # КУ только для урона звёздного проводника (в балансе КУ = крит-вэлью)
            "crit_value.stellar_conduct": STARSEALED_SC_CD * k,
        }
        for r, k in STARSEALED_K.items()
    },
    note="Сигна Мити. R1: +120 МС, +24% крит-вэлью, +36% КУ звёздного проводника; "
         "+25% от R1 за каждое пробуждение.",
)

DAWNING_FROST = Weapon(
    name="Dawning Frost",
    base_atk=510.0,
    stats={S.CRIT_VALUE: 0.551},
    refinement=1,
    stats_by_refinement={
        1: {
            S.BASE_EM: 72+48,
        },
        2: {
            S.BASE_EM: 90+60,
        },
        3: {
            S.BASE_EM: 108+72,
        },
        4: {
            S.BASE_EM: 126+84,
        },
        5: {
            S.BASE_EM: 144+96,
        },
    },
    note="",
)

EXAIPHANES = Weapon(
    name="Пробуждение",
    base_atk=608.0,
    stats={S.CRIT_VALUE: 0.331*2+0.42},
    refinement=3,
    stats_by_refinement={
        3: {
            S.ATK_PCT: 0.24,
        },
        5: {
            S.ATK_PCT: 0.40,
        },
    },
    note="Сигна Крио ГГ.",
)

SILVER_LIGHT = Weapon(
    name="Серебряный свет",
    base_atk=510.0,
    refinement=5,
    stats={S.ATK_PCT: 0.413},
    stats_by_refinement={
        5: {
            S.BASE_EM: 208,
        },
    },
    note="Ивентовое оружие",
)

EMBERWELL = Weapon(
    name="Источник пламени",
    base_atk=510.0,
    refinement=5,
    stats={S.BASE_EM: 165},
    stats_by_refinement={
        5: {
            S.ATK_PCT: 0.32,
            S.SSW_BONUS: 0.32,
        },
    },
    note="Крафтовое оружие из снежной",
)

TTDS_BONUS_HALF = {r: 0.12 + 0.03 * (r - 1) for r in range(1, 6)}
TTDS_BONUS_FULL = {r: 0.24 + 0.06 * (r - 1) for r in range(1, 6)}
#: Начиная с этой длительности ротации действует полный бонус «Эпоса».
TTDS_ROTATION_THRESHOLD = 20.5


def ttds_atk_bonus(refinement: int, rotation_time: float) -> float:
    """Бонус АТК «Эпоса»: полный при длинной ротации, половинный при короткой."""
    bonuses = (
        TTDS_BONUS_FULL
        if rotation_time >= TTDS_ROTATION_THRESHOLD
        else TTDS_BONUS_HALF
    )
    return bonuses[refinement]


def _ttds_atk_buff(refinement: int) -> Buff:
    return temp(
        S.ATK_PCT,
        lambda ctx: ttds_atk_bonus(refinement, ctx.rotation_time),
        requires=(TTDS,),
        target=TEAM,
        source=(
            f"Эпос R{refinement}: +{TTDS_BONUS_FULL[refinement]:.0%} атаки "
            f"при ротации ≥ {TTDS_ROTATION_THRESHOLD:g} с, "
            f"+{TTDS_BONUS_HALF[refinement]:.0%} при более короткой"
        ),
    )


TTDS_CATALYSATOR = Weapon(
    name="Эпос",
    base_atk=401.0,
    refinement=5,
    stats={S.HP_PCT: 0.352},
    buffs_by_refinement={r: (_ttds_atk_buff(r),) for r in TTDS_BONUS_FULL},
    note="",
)

SYMPHONIST_BONUS = {r: 0.32 + 0.08* (r-1) for r in range(1,6)}

SYMPHONIST = Weapon(
    name="Симфонист ароматов",
    base_atk=608.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.662},
    buffs_by_refinement={
        r: (temp(S.ATK_PCT, SYMPHONIST_BONUS[r], requires=(ON,), target=TEAM,
                 source=f"Симфонист R{r}: +{SYMPHONIST_BONUS[r]:.0%} "
                        f"атаки персонажу"),)
        for r in SYMPHONIST_BONUS
    },
    stats_by_refinement={
        1: {
            S.ATK_PCT: 0.24+0.32,
        },
        2: {
            S.ATK_PCT: 0.3+0.4,
        },
        3: {
            S.ATK_PCT: 0.36+0.48,
        },
        4: {
            S.ATK_PCT: 0.42+0.56,
        },
        5: {
            S.ATK_PCT: 0.48+0.64,
        },
    },
    note="",
)

MAELSTROM_BONUS = {r:((0.08+0.02*r)*3)*1.75 for r in range(1, 6)}

MAELSTROM = Weapon(
    name="Ода водоворота",
    base_atk=542.0,
    refinement=1,
    stats={S.HP_PCT: 0.662},
    buffs_by_refinement={
        r: (temp(S.ATK_PCT, MAELSTROM_BONUS[r], requires=(ON,), target=TEAM,
                 source=f"Ода водоворота R{r}: +{MAELSTROM_BONUS[r]:.0%} "
                        f"атаки активному персонажу"),)
        for r in MAELSTROM_BONUS
    },
    stats_by_refinement={
        1: {
            S.HP_PCT: (0.04*3)*1.75,
        },
        2: {
            S.HP_PCT: (0.05*3)*1.75,
        },
        3: {
            S.HP_PCT: (0.06*3)*1.75,
        },
        4: {
            S.HP_PCT: (0.07*3)*1.75,
        },
        5: {
            S.HP_PCT: (0.08*3)*1.75,
        },
    },
    note="Сигна Водяницы",
)

FINALE = Weapon(
    name="Финал глубин",
    base_atk=565.0,
    refinement=5,
    stats={S.ATK_PCT: 0.276},
    stats_by_refinement={
        5: {
            S.ATK_PCT: 0.24,
        },
    },
    note="Без лечения",
)

HARBINGER = Weapon(
    name="Предвестник",
    base_atk=401.0,
    refinement=5,
    stats={S.CRIT_VALUE: 0.469},
    stats_by_refinement={
        5: {
            S.CRIT_VALUE: 0.28*2,
        },
    },
    note="Хп больше 90%",
)

SLINGSHOT = Weapon(
    name="Рогатка",
    base_atk=401.0,
    refinement=5,
    stats={S.CRIT_VALUE: 0.312*2},
    note="Хп больше 90%",
)

BOUGH = Weapon(
    name="Новая ветвь",
    base_atk=510.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.551},
    stats_by_refinement={
        1: {
            S.ATK_PCT: 0.06*3,
            S.SSW_BONUS: 0.08*3,
            S.SC_BONUS: 0.08*3,
        },
        2: {
            S.ATK_PCT: 0.075*3,
            S.SSW_BONUS: 0.1*3,
            S.SC_BONUS: 0.1*3,
        },
        3: {
            S.ATK_PCT: 0.09*3,
            S.SSW_BONUS: 0.12*3,
            S.SC_BONUS: 0.12*3,
        },
        4: {
            S.ATK_PCT: 0.105*3,
            S.SSW_BONUS: 0.14*3,
            S.SC_BONUS: 0.14*3,
        },
        5: {
            S.ATK_PCT: 0.12*3,
            S.SSW_BONUS: 0.16*3,
            S.SC_BONUS: 0.16*3,
        },
    },
    note="Оружие из баннера",
)

AZURELIGHT = Weapon(
    name="Лазурное сияние",
    base_atk=674.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.441},
    stats_by_refinement={
        1: {
            S.ATK_PCT: 0.24,
        },
    },
    note="",
)

FROSTFEATHER = Weapon(
    name="Морозное перо белого озера",
    base_atk=674.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.221*2},
    stats_by_refinement={
        1: {
            S.ATK_PCT: 0.08*3,
            S.CRIT_VALUE: 0.5
        },
        2: {
            S.ATK_PCT: 0.1*3,
            S.CRIT_VALUE: 0.65
        },
        3: {
            S.ATK_PCT: 0.12*3,
            S.CRIT_VALUE: 0.8
        },
        4: {
            S.ATK_PCT: 0.14*3,
            S.CRIT_VALUE: 0.95
        },
        5: {
            S.ATK_PCT: 0.16*3,
            S.CRIT_VALUE: 1.1
        },
    },
    note="Сигнатурное оружие Одетты",
)

CHRYSALIS = Weapon(
    name="За пределами кокона",
    base_atk=674.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.221*2},
    stats_by_refinement={
        1: {
            S.SSW_BONUS: 0.36,
            S.CRIT_VALUE: 0.56
        },
        2: {
            S.SSW_BONUS: 0.45,
            S.CRIT_VALUE: 0.72
        },
        3: {
            S.SSW_BONUS: 0.54,
            S.CRIT_VALUE: 0.88
        },
        4: {
            S.SSW_BONUS: 0.63,
            S.CRIT_VALUE: 1.04
        },
        5: {
            S.SSW_BONUS: 0.72,
            S.CRIT_VALUE: 1.20
        },
    },
    note="Сигнатурное оружие Весны",
)

SACFRAG = Weapon(
    name="Церемон",
    base_atk=454.0,
    stats={S.BASE_EM: 221},
    refinement=5,
    note="",
)

FAV_BOW = Weapon(
    name="Лук фавония",
    base_atk=454.0,
    refinement=5,
    note="",
)

FAV_SWORD = Weapon(
    name="Меч фавония",
    base_atk=454.0,
    refinement=5,
    note="",
)

FAV_GREATSWORD = Weapon(
    name="Двуручный меч фавония",
    base_atk=454.0,
    refinement=5,
    note="Двуручник, 61.3% ВЭ (на урон не влияет). Пассивка — частицы энергии, урона не даёт.",
)

FAV_LANCE = Weapon(
    name="Копье фавония",
    base_atk=454.0,
    refinement=5,
    note="",
)

TIDAL_SHADOW = Weapon(
    name="Тень волны",
    base_atk=510.0,
    refinement=5,
    stats={S.ATK_PCT: 0.413},
    stats_by_refinement={
        5: {
            S.ATK_PCT: 0.48,
        },
    },
    note="",
)

SERPENT_SPINE = Weapon(
    name="Меч драконьей кости",
    base_atk=510.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.276*2},
    stats_by_refinement={
        1: {
            "dmg_bonus": 0.3,
        },
        2: {
            "dmg_bonus": 0.35,
        },
        3: {
            "dmg_bonus": 0.4,
        },
        4: {
            "dmg_bonus": 0.45,
        },
        5: {
            "dmg_bonus": 0.5,
        },
    },
    note="",
)

FLOWER = Weapon(
    name="Цветок в латах",
    base_atk=565.0,
    refinement=5,
    stats={S.BASE_EM: 0.110},
    stats_by_refinement={
        5: {
            S.ATK_PCT: 0.24,
            S.BASE_EM: 96
        },
    },
    note="",
)

ATONEMENT = Weapon(
    name="Клинок искупления",
    base_atk=565.0,
    refinement=5,
    stats={S.ATK_PCT: 0.276},
    stats_by_refinement={
        5: {
            S.ATK_PCT: 0.32,
            S.BASE_EM: 128
        },
    },
    note="",
)

TEASPOON = Weapon(
    name="Чайная ложка",
    base_atk=674.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.44},
    stats_by_refinement={
        1: {
            S.ATK_PCT: 0.28,
            S.SC_BONUS: 0.16*3
        },
        2: {
            S.ATK_PCT: 0.35,
            S.SC_BONUS: 0.2*3
        },
        3: {
            S.ATK_PCT: 0.42,
            S.SC_BONUS: 0.24*3
        },
        4: {
            S.ATK_PCT: 0.49,
            S.SC_BONUS: 0.28*3
        },
        5: {
            S.ATK_PCT: 0.56,
            S.SC_BONUS: 0.32*3
        },
    },
    note="",
)

THOUSAND_SUNS = Weapon(
    name="Тысяча солнц",
    base_atk=741.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.11*2},
    stats_by_refinement={
        1: {
            S.CRIT_VALUE: 0.2,
            S.ATK_PCT: 0.28
        },
    },
    note="",
)

#: Бонус урона звёздных реакций по рангу пробуждения (24% на R1, +6% за ранг).
BREEZEBORNE_BONUS = {r: 0.24 + 0.06 * (r - 1) for r in range(1, 6)}

BREEZEBORNE_BOW = Weapon(
    name="Напевы ветра",
    base_atk=510.0,
    refinement=1,
    stats={
        S.CRIT_VALUE: 2 * 0.276,
    },
    buffs_by_refinement={
        # Постоянный бафф: действует на все удары отряда.
        r: (Buff(S.SSW_BONUS, BREEZEBORNE_BONUS[r], target=TEAM,
                 source=f"Напевы ветра R{r}: +{BREEZEBORNE_BONUS[r]:.0%} "
                        f"урона звёздных реакций отряду"),
            Buff(S.SC_BONUS, BREEZEBORNE_BONUS[r], target=TEAM,
                 source=f"Напевы ветра R{r}: +{BREEZEBORNE_BONUS[r]:.0%} "
                        f"урона звёздных реакций отряду"),)
        for r in BREEZEBORNE_BONUS
    },
)

ELEGY_BONUS_ATK = {r: 0.2 + 0.05 * (r - 1) for r in range(1, 6)}
ELEGY_BONUS_EM = {r: 100 + 20 * (r - 1) for r in range(1, 6)}

ELEGY_BOW = Weapon(
    name="Элегия",
    base_atk=608.0,
    refinement=1,
    buffs_by_refinement={
        r: (temp(S.ATK_PCT, ELEGY_BONUS_ATK[r], ELEGY, target=TEAM,
                 source=f"Элегия R{r}: +{ELEGY_BONUS_ATK[r]:.0%} "
                        f""),
            temp(S.BASE_EM, ELEGY_BONUS_EM[r], ELEGY, target=TEAM,
                 source=f"Элегия R{r}: +{ELEGY_BONUS_EM[r]:.0%} "
                        f""),)
        for r in ELEGY_BONUS_ATK
    },
)

#: Пассивка Смертельного боя (одна цель рядом): +24% АТК на R1, +6% за ранг.
DEATHMATCH_ATK = {r: 0.24 + 0.06 * (r - 1) for r in range(1, 6)}

DEATHMATCH = Weapon(
    name="Смертельный бой",
    base_atk=454.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.368 * 2},
    stats_by_refinement={r: {S.ATK_PCT: DEATHMATCH_ATK[r]} for r in DEATHMATCH_ATK},
    note="Копьё из боевого пропуска. Пассивка — вариант «меньше 2 врагов рядом».",
)

SCARLET_SANDS_BONUS = {r: 0.52 + 0.13 * (r - 1) + 3 * (0.28 + 0.07 * (r - 1))
                       for r in range(1, 6)}

SCARLET_SANDS = Weapon(
    name="Посох алых песков",
    base_atk=542.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.441 * 2},
    buffs_by_refinement={
        r: (Buff(S.FLAT_ATK,
                 lambda ctx, k=SCARLET_SANDS_BONUS[r]: k * ctx.own("em"),
                 target=SELF,
                 source=f"Посох алых песков R{r}: +{SCARLET_SANDS_BONUS[r]:.0%} МС в атаку"),)
        for r in SCARLET_SANDS_BONUS
    },
    note="Стаки Dream of the Scarlet Sands считаются полными (3).",
)


ECHOES = Weapon(
    name="Отголоски сердца",
    base_atk=565.0,
    refinement=5,
    stats={S.ATK_PCT: 0.276},
    stats_by_refinement={5:{S.BASE_EM:120,S.SC_BONUS:0.32}},
    note="",
)

KAGURA = Weapon(
    name="Истина кагура",
    base_atk=608.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.662},
    stats_by_refinement={1:{"dmg_bonus.skill":0.72,S.SC_BONUS:0.36},
        2:{"dmg_bonus.skill":0.90,S.SC_BONUS:0.45},
        3:{"dmg_bonus.skill":0.18*6,S.SC_BONUS:0.18*3},
        4:{"dmg_bonus.skill":0.21*6,S.SC_BONUS:0.21*3},
        5:{"dmg_bonus.skill":0.24*6,S.SC_BONUS:0.24*3},
        },
    
    note="",
)

# --------------------------------------------------------------------------- #
#  Оружие отрядов лунной кристаллизации (значения R5)                          #
# --------------------------------------------------------------------------- #
FLUTE_OF_EZPITZAL = Weapon(
    name="Флейта",
    base_atk=454.0,
    refinement=5,
    stats={S.DEF_PCT: 0.69},
    stats_by_refinement={5: {S.DEF_PCT: 0.32}},

    note="Одноручный меч. Пассивка R5: +32% ЗЩ.",
)

COVENANT_FROST_SNOW = Weapon(
    name="Завет мороза",
    base_atk=510.0,
    refinement=5,
    stats={S.DEF_PCT: 0.517},
    stats_by_refinement={5: {S.BASE_EM: 200.0}},
    note="Лук. Пассивка R5: +200 МС.",
)

salutation_returned_bonus = {r: 0.4 + 0.1*(r-1) for r in range(1,6)}

GOLDEN_OATH = Weapon(
    name="Золотая клятва",
    base_atk=542.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.882},
    stats_by_refinement={1: {S.DEF_PCT: 0.16},
                         2: {S.DEF_PCT: 0.16*1.25},
                        3: {S.DEF_PCT: 0.16*1.5},
                        4: {S.DEF_PCT: 0.16*1.75},
                        5: {S.DEF_PCT: 0.16*2},},
    buffs_by_refinement={r: (Buff("dmg_bonus.geo",salutation_returned_bonus[r],target=SELF),
                             Buff("lunar_bonus.lunar_crystallize",salutation_returned_bonus[r],target=SELF),
                             Buff("dmg_bonus.geo",salutation_returned_bonus[r]/2,target=OTHERS),
                             Buff("lunar_bonus.lunar_crystallize",salutation_returned_bonus[r]/2,target=OTHERS),)
                         for r in salutation_returned_bonus},
    note="",
)

DRAGONS_BANE = Weapon(
    name="Погибель драконов",
    base_atk=454.0,
    refinement=5,
    stats={S.BASE_EM: 221.0},
    stats_by_refinement={5: {S.DMG_BONUS: 0.36}},
    note="Копьё. Пассивка R5: +36% урона.",
)

PROTOTYPE_AMBER = Weapon(
    name="Янтарь",
    base_atk=510.0,
    refinement=5,
    stats={S.HP_PCT: 0.413},
    note="Катализатор. Пассивка не учитывается.",
)

nocturne_bonus = {r: 0.4 + 0.1*(r-1) for r in range(1,6)}

NOCTURNE = Weapon(
    name="Ноктюрн",
    base_atk=542.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.882},
    # крит-вэлью ко ВСЕМ лунным реакциям (ключ "crit_value.lunar")
    stats_by_refinement={1: {S.HP_PCT: 0.24,
                             "crit_value.lunar":0.6},
                         2: {S.HP_PCT: 0.28,
                              "crit_value.lunar":0.8},
                        3: {S.HP_PCT: 0.32,
                             "crit_value.lunar":1},
                        4: {S.HP_PCT: 0.36,
                             "crit_value.lunar":1.2},
                        5: {S.HP_PCT: 0.4,
                             "crit_value.lunar":1.4},},
    note="",
)

MOONSHARD = Weapon(
    name="Осколок луны",
    base_atk=542.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.882},
    stats_by_refinement={1: {S.DEF_PCT: 0.2,
                             "lunar_bonus.lunar_crystallize":0.64},
                         2: {S.DEF_PCT: 0.25,
                              "lunar_bonus.lunar_crystallize":0.8},
                        3: {S.DEF_PCT: 0.3,
                             "lunar_bonus.lunar_crystallize":0.96},
                        4: {S.DEF_PCT: 0.35,
                             "lunar_bonus.lunar_crystallize":1.12},
                        5: {S.DEF_PCT: 0.4,
                             "lunar_bonus.lunar_crystallize":1.28},},
    note="",
)

# --------------------------------------------------------------------------- #
#  Оружие отрядов лунных бутонов                                               #
# --------------------------------------------------------------------------- #
BLACKMARROW = Weapon(
    name="Blackmarrow",
    base_atk=454.0,
    refinement=5,
    stats={S.BASE_EM: 221.0},
    # +24% урона лунных бутонов и ещё +24% при Moonsign: Ascendant Gleam.
    # Второй +24% — бафф с requires=(MOON_OMEN,): в отряде с 2+ персонажами
    # Нодкрая он работает, без «Лунного знамения» — нет.
    stats_by_refinement={5: {"lunar_bonus.lunar_bloom": 0.24}},
    buffs=(Buff("lunar_bonus.lunar_bloom", 0.24, target=SELF,
                requires=(MOON_OMEN,),
                source="Blackmarrow: +24% урона лунных бутонов (Лунное знамение)"),),
    note="Катализатор. Значения пассивки — как в описании.",
)

#: Пассивка Реликвии истины по рангу: КШ, МС (Secret of Lies), КУ (Moon of Truth)
RELIQUARY_PASSIVE = {r: (0.08 + 0.02 * (r - 1), 80.0 + 20.0 * (r - 1), 0.24 + 0.06 * (r - 1))
                     for r in range(1, 6)}
#: Оба эффекта активны одновременно → МС и КУ ×1.5
RELIQUARY_BOTH = 1.5

#: Реликвия истины, когда выполнены ВСЕ условия (навык + урон лунных бутонов):
#: КШ, МС ×1.5 и КУ ×1.5. Для персонажей без лунных бутонов — RELIQUARY_OF_TRUTH.
RELIQUARY_OF_TRUTH_LUNAR = Weapon(
    name="Reliquary of Truth",
    base_atk=542.0,
    stats={S.CRIT_VALUE: 0.882},
    refinement=1,
    stats_by_refinement={
        r: {S.CRIT_VALUE: 2 * cr + cd * RELIQUARY_BOTH, S.BASE_EM: em * RELIQUARY_BOTH}
        for r, (cr, em, cd) in RELIQUARY_PASSIVE.items()
    },
    note="Сигна Нефер; Secret of Lies + Moon of Truth одновременно.",
)

NIGHTWEAVER_PASSIVE = {r: ((60 + 15 * (r - 1))*2)
                     for r in range(1, 6)}

Millennial_Hymn_bonus = {r: 0.4 + 0.1*(r-1) for r in range(1,6)}

NIGHTWEAVER_LUNAR = Weapon(
    name="Nightweaver",
    base_atk=542.0,
    stats={S.BASE_EM: 0.265},
    refinement=1,
    stats_by_refinement={
        r: {S.BASE_EM: NIGHTWEAVER_PASSIVE[r]}
        for r in NIGHTWEAVER_PASSIVE
    },
    buffs_by_refinement = {r:(Buff("lunar_bonus.lunar_bloom",Millennial_Hymn_bonus[r],target=TEAM),)
                           for r in Millennial_Hymn_bonus},
    note="Сигна Лаумы",
)

SPINDLELUTE = Weapon(
    name="Spindlelute",
    base_atk=510.0,
    refinement=5,
    stats_by_refinement={5: {S.BASE_EM: 200.0}},
    note="Катализатор. Пассивка R5: +200 МС.",
)


#: Ключ Хадж-нисут: каждое пробуждение +25% от бонусов R1
KHAJ_NISUT_HP = {r: 0.20 * (1 + 0.25 * (r - 1)) for r in range(1, 6)}
KHAJ_NISUT_EM_PER_HP = {r: 0.002 * (1 + 0.25 * (r - 1)) for r in range(1, 6)}


def _khaj_nisut_em(k: float):
    # HP владельца вне поля — так же, как остальные баффы саппортов от HP
    return lambda ctx: k * ctx.own("hp", frozenset({OFF}))


KEY_OF_KHAJ_NISUT = Weapon(
    name="Ключ Хадж-нисут",
    base_atk=542.0,
    refinement=1,
    stats={S.HP_PCT: 0.662},
    stats_by_refinement={r: {S.HP_PCT: KHAJ_NISUT_HP[r]} for r in KHAJ_NISUT_HP},
    buffs_by_refinement={
        r: (Buff(S.FLAT_EM, _khaj_nisut_em(KHAJ_NISUT_EM_PER_HP[r]), target=TEAM,
                 source=f"Ключ Хадж-нисут R{r}: +{KHAJ_NISUT_EM_PER_HP[r]:.2%} "
                        f"макс. HP владельца в МС всему отряду"),)
        for r in KHAJ_NISUT_EM_PER_HP
    },
    note="Сигна Нилу. R1: +20% HP; МС отряду = 0.2% макс. HP владельца.",
)

CODEX_FAVONIUS = Weapon(
    name="Кодекс фавония",
    base_atk=510.0,
    refinement=1,
    note="Катализатор. Учитывается только базовая атака.",
)

OATHSWORN_EYE = Weapon(
    name="Око клятвы",
    base_atk=565.0,
    refinement=5,
    note="Катализатор. ВЭ 30.6% и пассивка на ВЭ в проекте не моделируются.",
)


#: Артемизия: каждое пробуждение +25% от бонусов R1
ARTEMISIA_K = {r: 1 + 0.25 * (r - 1) for r in range(1, 6)}
ARTEMISIA_EM = 64.0        # R1: +64 МС за союзника той же стихии
ARTEMISIA_ATK = 0.12       # R1: +12% АТК за союзника иной стихии
ARTEMISIA_CAP = 3


def _artemisia_counts(ctx):
    """(союзников той же стихии, иной стихии) — всего не больше 3,
    в первую очередь — совпадающие."""
    els = ctx.elements()
    own = els[ctx.owner]
    others = [el for name, el in els.items() if name != ctx.owner]
    same = min(ARTEMISIA_CAP, sum(1 for el in others if el == own))
    diff = min(ARTEMISIA_CAP - same, sum(1 for el in others if el != own))
    return same, diff


ARTEMISIA = Weapon(
    name="Артемизия",
    base_atk=510.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.276 * 2},
    buffs_by_refinement={
        r: (
            Buff(S.BASE_EM, lambda ctx, k=k: ARTEMISIA_EM * k * _artemisia_counts(ctx)[0],
                 target=SELF,
                 source=f"Артемизия R{r}: +{ARTEMISIA_EM * k:g} МС за союзника той же стихии"),
            Buff(S.ATK_PCT, lambda ctx, k=k: ARTEMISIA_ATK * k * _artemisia_counts(ctx)[1],
                 target=SELF,
                 source=f"Артемизия R{r}: +{ARTEMISIA_ATK * k:.0%} АТК за союзника иной стихии"),
        )
        for r, k in ARTEMISIA_K.items()
    },
    note="Лук. 27.6% КШ. За каждого союзника (до 3, сначала совпадающие): "
         "та же стихия — +64 МС, иная — +12% АТК; +25% от R1 за пробуждение.",
)


#: Серебряное сияние (сигна Анастасии): R1 +40%, каждое пробуждение +12% плоско
SILVER_RADIANCE_BONUS = {r: 0.40 + 0.12 * (r - 1) for r in range(1, 6)}   # 40/52/64/76/88%

SILVER_RADIANCE = Weapon(
    name="Серебряное сияние",
    base_atk=674.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.441},
    stats_by_refinement={
        r: {
            S.ATK_PCT: v,
            # крит. урон реакций Звёздного блеска (в балансе КУ = крит-вэлью)
            "crit_value.stellar_conduct": v,
            "crit_value.stellar_swirl": v,
        }
        for r, v in SILVER_RADIANCE_BONUS.items()
    },
    note="Лук, сигна Анастасии. 44.1% КУ. +40% АТК и +40% КУ реакций Звёздного "
         "блеска (R1), +12% к обоим за каждое пробуждение.",
)


#: Весенний прилив (сигна Даники). Даны только значения R1.
SPRING_TIDE_ATK = {1: 0.32,
                   2: 0.40,
                   3: 0.48,
                   4: 0.56,
                   5: 0.64,}       # +32% АТК носителю
SPRING_TIDE_SC = {1: 0.40,
                  2: 0.50,
                  3: 0.60,
                  4: 0.70,
                  5: 0.80,}        # +40% урона SC активного персонажа

SPRING_TIDE = Weapon(
    name="Весенний прилив",
    base_atk=741.0,
    refinement=1,
    stats={S.ATK_PCT: 0.165},
    stats_by_refinement={r: {S.ATK_PCT: v} for r, v in SPRING_TIDE_ATK.items()},
    buffs_by_refinement={
        r: (Buff(S.SC_BONUS, v, target=TEAM, requires=(ON,),
                 source=f"Весенний прилив R{r}: +{v:.0%} урона звёздного проводника "
                        f"активного персонажа"),)
        for r, v in SPRING_TIDE_SC.items()
    },
    note="Двуручник, сигна Даники. 16.5% АТК. R1: +32% АТК носителю, +40% урона "
         "звёздного проводника, который наносит активный персонаж. Пробуждения "
         "не даны.",
)

#: Магический супермеч (двуручный): 565 базовой атаки, +48% АТК.
#: Запасное оружие Сандроне на базовой линии (нет 2 электро и нет хилера).
MAGIC_SUPERSWORD = Weapon(
    name="Магический супермеч",
    base_atk=565.0,
    refinement=5,
    stats={S.ATK_PCT: 0.48},
    note="Базовая АТК 565, +48% силы атаки.",
)

#: Скитающаяся звезда: +24% МС носителя к АТК (R1, +6% за ранг), отряду — 30%
#: этого эффекта. Несколько носителей — эффекты суммируются. Бафф постоянный.
WANDERING_STAR_BONUS = {r: 0.24 + 0.06 * (r - 1) for r in range(1, 6)}
WANDERING_STAR_TEAM_SHARE = 0.30

WANDERING_STAR = Weapon(
    name="Скитающаяся звезда",
    base_atk=510.0,
    refinement=1,
    stats={S.BASE_EM: 165.0},
    buffs_by_refinement={
        r: (Buff(S.FLAT_ATK, lambda ctx, k=WANDERING_STAR_BONUS[r]: k * ctx.own("em"),
                 target=SELF,
                 source=f"Скитающаяся звезда R{r}: АТК +{WANDERING_STAR_BONUS[r]:.0%} МС носителя"),
            Buff(S.FLAT_ATK,
                 lambda ctx, k=WANDERING_STAR_BONUS[r] * WANDERING_STAR_TEAM_SHARE: k * ctx.own("em"),
                 target=OTHERS,
                 source=f"Скитающаяся звезда R{r}: отряду 30% эффекта "
                        f"(+{WANDERING_STAR_BONUS[r] * WANDERING_STAR_TEAM_SHARE:.1%} МС носителя к АТК)"),)
        for r in WANDERING_STAR_BONUS
    },
    note="Базовая АТК 510, +165 МС. Бафф постоянный.",
)

#: Сигна Ризли. Бонусы растут на 25% за пробуждение.
TREASURY_OVERSIGHT = Weapon(
    name="Казначейский надзор",
    base_atk=674.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.221 * 2},
    stats_by_refinement={
        r: {
            S.ATK_PCT: 0.16 * k,
            f"{S.DMG_BONUS}.normal": 0.48 * k,       # урон обычной атаки
            f"{S.DMG_BONUS}.charged": 0.42 * k,      # урон заряженной атаки
            S.SC_BONUS: 0.42 * k,                    # реакция «Звёздный проводник»
        }
        for r, k in ((r, 1 + 0.25 * (r - 1)) for r in range(1, 6))
    },
    note="Базовая АТК 674, крит. шанс 22.1%. Бафф постоянный.",
)

#: Разбивающий цепи (лук): +4.8% АТК за каждого члена отряда другой стихии;
#: при 3+ таких — ещё +24 МС. Пробуждения: +25% к бонусам.
CHAIN_BREAKER = Weapon(
    name="Разбивающий цепи",
    base_atk=565.0,
    refinement=1,
    stats={S.ATK_PCT: 0.276},
    buffs_by_refinement={
        r: (Buff(S.ATK_PCT, lambda ctx, k=0.048 * (1 + 0.25 * (r - 1)):
                 k * ctx.count_allies(same_element=False),
                 target=SELF,
                 source=f"Разбивающий цепи R{r}: +{0.048 * (1 + 0.25 * (r - 1)):.1%} АТК "
                        f"за каждого члена отряда другой стихии"),
            Buff(S.BASE_EM, lambda ctx, v=24.0 * (1 + 0.25 * (r - 1)):
                 v if ctx.count_allies(same_element=False) >= 3 else 0.0,
                 target=SELF,
                 source=f"Разбивающий цепи R{r}: +{24 * (1 + 0.25 * (r - 1)):g} МС "
                        f"при 3 членах отряда другой стихии"))
        for r in range(1, 6)
    },
    note="Базовая АТК 565, АТК 27.6%. Бафф постоянный.",
)

#: Баллада фьордов: МС по рангу пробуждения при 3+ разных стихиях.
BALLAD_OF_THE_FJORDS_EM = {1: 120.0, 2: 150.0, 3: 180.0, 4: 210.0, 5: 240.0}

BALLAD_OF_THE_FJORDS = Weapon(
    name="Баллада фьордов",
    base_atk=510.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.276 * 2},
    buffs_by_refinement={
        r: (Buff(S.BASE_EM,
                 lambda ctx, em=em: (
                     em if len(set(ctx.elements().values())) >= 3 else 0.0),
                 target=SELF,
                 source=f"Истории тундры R{r}: +{em:g} МС при 3+ разных стихиях"),)
        for r, em in BALLAD_OF_THE_FJORDS_EM.items()
    },
    note="Копьё. Базовая АТК 510, крит. шанс 27.6%. "
         "Бафф МС работает при 3+ разных элементах в отряде.",
)

#: Посох Хомы: HP% и добавка АТК от макс. HP по рангу.
HOMA_HP = {r: 0.20 + 0.05 * (r - 1) for r in range(1, 6)}
HOMA_ATK_PER_HP = {r: 0.018 + 0.004 * (r - 1) for r in range(1, 6)}

STAFF_OF_HOMA = Weapon(
    name="Посох Хомы",
    base_atk=608.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.662},
    stats_by_refinement={r: {S.HP_PCT: hp} for r, hp in HOMA_HP.items()},
    buffs_by_refinement={
        r: (Buff(S.FLAT_ATK, lambda ctx, k=k: k * ctx.own("hp"),
                 target=SELF,
                 source=f"Посох Хомы R{r}: +{k:.1%} макс. HP к АТК"),)
        for r, k in HOMA_ATK_PER_HP.items()
    },
    note="Копьё. CRIT DMG 66.2%; HP% и добавка АТК от макс. HP.",
)

#: Аква симулякрум: HP% и общий бонус урона по рангу.
AQUA_HP = {r: 0.16 + 0.04 * (r - 1) for r in range(1, 6)}
AQUA_DMG = {r: 0.20 + 0.05 * (r - 1) for r in range(1, 6)}

AQUA_SIMULACRA = Weapon(
    name="Аква симулякрум",
    base_atk=542.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.882},
    stats_by_refinement={r: {S.HP_PCT: hp} for r, hp in AQUA_HP.items()},
    buffs_by_refinement={
        r: (Buff(S.DMG_BONUS, dmg, target=SELF,
                 source=f"Аква симулякрум R{r}: +{dmg:.0%} урона"),)
        for r, dmg in AQUA_DMG.items()
    },
    note="Лук. CRIT DMG 88.2%; HP% и общий бонус урона.",
)

#: Усмиритель бед: элементальный бонус и АТК, дополнительная АТК вне поля.
CALAMITY_DMG = {r: 0.12 + 0.03 * (r - 1) for r in range(1, 6)}
CALAMITY_ATK = {r: 0.18 + 0.045 * (r - 1) for r in range(1, 6)}

CALAMITY_QUELLER = Weapon(
    name="Усмиритель бед",
    base_atk=741.0,
    refinement=1,
    stats={S.ATK_PCT: 0.165},
    buffs_by_refinement={
        r: (
            Buff(S.DMG_BONUS, dmg, target=SELF,
                 source=f"Усмиритель бед R{r}: +{dmg:.0%} урона всеми элементами"),
            Buff(S.ATK_PCT, atk, target=SELF,
                 source=f"Усмиритель бед R{r}: +{atk:.0%} АТК"),
            Buff(S.ATK_PCT, atk, target=SELF, requires=(OFF,),
                 source=f"Усмиритель бед R{r}: ещё +{atk:.0%} АТК вне поля"),
        )
        for r in range(1, 6)
        for dmg, atk in ((CALAMITY_DMG[r], CALAMITY_ATK[r]),)
    },
    note="Копьё. Базовая АТК 741, АТК 16.5%. R5 — двойные значения пассивки.",
)

#: Нефритовый коршун: АТК на поле по рангу.
JADE_ATK = {r: 0.30 + 0.075 * (r - 1) for r in range(1, 6)}

JADE_WINGED_SPEAR = Weapon(
    name="Нефритовый коршун",
    base_atk=674.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.221 * 2},
    buffs_by_refinement={
        r: (Buff(S.ATK_PCT, atk, target=SELF, requires=(ON,),
                 source=f"Нефритовый коршун R{r}: +{atk:.1%} АТК на поле"),)
        for r, atk in JADE_ATK.items()
    },
    note="Копьё. CRIT Rate 22.1%; АТК на поле, R5 — 60%.",
)

PING_SIGNATURE = Weapon(
    name="Сигна мадам Пин",
    base_atk=674.0,
    refinement=1,
    stats={S.CRIT_VALUE: 0.221 * 2},
    buffs_by_refinement={
        r: (
            Buff(S.ATK_PCT, value, target=SELF,
                 source=f"Сигна мадам Пин R{r}: +{value:.0%} АТК"),
            Buff(S.DMG_BONUS, value, target=SELF,
                 source=f"Сигна мадам Пин R{r}: +{value:.0%} урона"),
            Buff(S.ATK_PCT,
                 lambda ctx, v=value: v if ctx.owner_faction() == LIYUE else 0.0,
                 target=OTHERS,
                 source=f"Сигна мадам Пин R{r}: +{value:.0%} АТК "
                        "остальной команде (Ли Юэ)"),
            Buff(S.DMG_BONUS,
                 lambda ctx, v=value: v if ctx.owner_faction() == LIYUE else 0.0,
                 target=OTHERS,
                 source=f"Сигна мадам Пин R{r}: +{value:.0%} урона "
                        "остальной команде (Ли Юэ)"),
        )
        for r, value in ((1, 0.20), (5, 0.40))
    },
    note="Копьё. CRIT Rate 22.1%. R1: +20% АТК и +20% урона; "
         "R5 — по 40%. Если носитель из Ли Юэ — то же остальной команде.",
)

ZHONGLI_SIG_HP = {1: 0.16, 5: 0.32}
ZHONGLI_SIG_PER_1000 = {1: 0.007, 5: 0.014}
ZHONGLI_SIG_CAP = {1: 0.28, 5: 0.56}


def _zhongli_sig_dmg(ctx, per: float, cap: float) -> float:
    mult = 1.5 if ctx.owner_faction() == LIYUE else 1.0
    return min(cap * mult, per * mult * ctx.own("hp") / 1000.0)


ZHONGLI_SIGNATURE = Weapon(
    name="Сигна Чжунли",
    base_atk=476.0,
    refinement=1,
    stats={S.CRIT_VALUE: 1.103},
    stats_by_refinement={
        r: {S.HP_PCT: hp} for r, hp in ZHONGLI_SIG_HP.items()
    },
    buffs_by_refinement={
        r: (
            Buff(S.DMG_BONUS,
                 lambda ctx, p=per, c=cap: _zhongli_sig_dmg(ctx, p, c),
                 target=SELF,
                 source=f"Сигна Чжунли R{r}: +0.7% урона за 1000 HP"),
            Buff(S.DMG_BONUS,
                 lambda ctx, p=per, c=cap: _zhongli_sig_dmg(ctx, p, c),
                 target=OTHERS, requires=(ON,),
                 source=f"Сигна Чжунли R{r}: бонус активному персонажу"),
        )
        for r, per, cap in (
            (1, ZHONGLI_SIG_PER_1000[1], ZHONGLI_SIG_CAP[1]),
            (5, ZHONGLI_SIG_PER_1000[5], ZHONGLI_SIG_CAP[5]),
        )
    },
    note="Копьё. CRIT DMG 110.3%. R1/R5: HP% и бонус урона от макс. HP; "
         "для Ли Юэ +50%; R5 — двойные значения.",
)


SONG_OF_STILLNESS = Weapon(    name="Мелодия покоя",
    base_atk=510.0,
    refinement=5,
    stats={S.ATK_PCT: 0.413},
    buffs_by_refinement={
        5: (Buff(S.DMG_BONUS, 0.32, target=SELF,
                 source="Мелодия покоя R5: +32% урона"),),
    },
    note="Лук. ATK 41.3%. R5: +32% урона.",
)

ALL = {w.name: w for w in (WANDERER_SONG, SUNNY_MORNING_SLEEP_IN, EXAIPHANES,
                           SILVER_LIGHT, SACFRAG,FAV_BOW, BALLAD_OF_THE_FJORDS,
                           STAFF_OF_HOMA, AQUA_SIMULACRA, CALAMITY_QUELLER,
                           JADE_WINGED_SPEAR, PING_SIGNATURE,
                           ZHONGLI_SIGNATURE, SONG_OF_STILLNESS)}
