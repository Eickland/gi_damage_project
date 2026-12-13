from ..core.stats import S

"Стандартный набор подстатов из артефактов"
STANDART_SUBSTAT_PRESET = {
            S.ATK_PCT: 0.049*4,
            S.HP_PCT: 0.049*4,
            S.DEF_PCT: 0.062*4,
            S.FLAT_ATK: 16.5*4+311,
            S.FLAT_DEF: 19.6*4,
            S.FLAT_HP: 250*4+4780,
            S.BASE_EM: 20*4,
            S.CRIT_VALUE: 0.066 * 20,    
}

STANDART_SUBSTAT_FULL_ATK_PRESET = {
            S.ATK_PCT: 0.049*8,
            S.HP_PCT: 0.049*4,
            S.DEF_PCT: 0.062*4,
            S.FLAT_ATK: 16.5*4+311,
            S.FLAT_DEF: 19.6*4,
            S.FLAT_HP: 250*4+4780,
            S.BASE_EM: 20*4,
            S.CRIT_VALUE: 0.066 * 4,    
}

STANDART_SUBSTAT_FULL_HP_PRESET = {
            S.ATK_PCT: 0.049*2,
            S.HP_PCT: 0.049*8,
            S.DEF_PCT: 0.062*4,
            S.FLAT_ATK: 16.5*4+311,
            S.FLAT_DEF: 19.6*4,
            S.FLAT_HP: 250*8+4780,
            S.BASE_EM: 20*4,
            S.CRIT_VALUE: 0.066 * 4,    
}

STANDART_SUBSTAT_PRESET_EM_SCALE = {
            S.ATK_PCT: 0.049*2,
            S.HP_PCT: 0.049*2,
            S.DEF_PCT: 0.062*4,
            S.FLAT_ATK: 16.5*4+311,
            S.FLAT_DEF: 19.6*4,
            S.FLAT_HP: 250*4+4780,
            S.BASE_EM: 20*6,
            S.CRIT_VALUE: 0.066 * 20,    
}

HIGH_SUBSTAT_PRESET = {
            S.ATK_PCT: 0.049*4,
            S.HP_PCT: 0.049*4,
            S.DEF_PCT: 0.062*4,
            S.FLAT_ATK: 16.5*4+311,
            S.FLAT_DEF: 19.6*4,
            S.FLAT_HP: 250*4+4780,
            S.BASE_EM: 20*4,
            S.CRIT_VALUE: 0.066 * 26,    
}

EM_HIGH_SUBSTAT_PRESET = {
            S.ATK_PCT: 0.049*4,
            S.HP_PCT: 0.049*4,
            S.DEF_PCT: 0.062*4,
            S.FLAT_ATK: 16.5*4+311,
            S.FLAT_DEF: 19.6*4,
            S.FLAT_HP: 250*4+4780,
            S.BASE_EM: 20*8,
            S.CRIT_VALUE: 0.066 * 26,    
}

EM_ER_SUBSTAT_PRESET = {
            S.ATK_PCT: 0.049*2,
            S.HP_PCT: 0.049*2,
            S.DEF_PCT: 0.062*4,
            S.FLAT_ATK: 16.5*4+311,
            S.FLAT_DEF: 19.6*4,
            S.FLAT_HP: 250*4+4780,
            S.BASE_EM: 20*8,
            S.CRIT_VALUE: 0.066 * 4,    
}

#: Саппорт-пресет без крит-статов: МС, АТК/НР/ЗЩ и фиксированные цветок/перо.
SUPPORT_SUBSTAT_PRESET = {
            S.ATK_PCT: 0.049*2,
            S.HP_PCT: 0.049*2,
            S.DEF_PCT: 0.062*2,
            S.FLAT_ATK: 16.5*4+311,
            S.FLAT_DEF: 19.6*4,
            S.FLAT_HP: 250*4+4780,
            S.BASE_EM: 20*8,
}

#: Человеческие имена пресетов для конструктора и карточек.
#: id -> (название, короткое описание, карта статов).
ARTIFACT_PRESETS = {
    "standard": (
        "Стандартный",
        "20 крит-роллов; АТК/НР/ЗЩ по 4, МС 4",
        STANDART_SUBSTAT_PRESET,
    ),
    "atk": (
        "АТК-упор",
        "8 роллов АТК%, 4 крит-ролла",
        STANDART_SUBSTAT_FULL_ATK_PRESET,
    ),
    "em": (
        "МС-скейл",
        "6 роллов МС, 20 крит-роллов",
        STANDART_SUBSTAT_PRESET_EM_SCALE,
    ),
    "crit": (
        "Крит-максимум",
        "24 крит-ролла, остальное стандартно",
        HIGH_SUBSTAT_PRESET,
    ),
    "em_max": (
        "МС-максимум",
        "8 роллов МС, 26 крит-роллов",
        EM_HIGH_SUBSTAT_PRESET,
    ),
    "em_support": (
        "МС-поддержка",
        "8 роллов МС, мало крита",
        EM_ER_SUBSTAT_PRESET,
    ),
    "support": (
        "Поддержка",
        "8 роллов МС, без крит-статов",
        SUPPORT_SUBSTAT_PRESET,
    ),
}

#: Порядок пресетов в выпадающем списке.
PRESET_ORDER = ("standard", "atk", "em", "crit", "em_max", "em_support",
                "support")


def stats_with_preset(main_stats, preset=None):
    """Главные статы + сабстаты из пресета (по умолчанию стандартный).

    В билдах отрядов храните только главные статы, а этот хелпер добавляет
    к ним пресет сабстатов. Даже если пресет не совпадает с конфигом
    симулятора — в проекте используется именно пресет.
    """
    if preset is None:
        preset = STANDART_SUBSTAT_PRESET
    out = dict(main_stats)
    for key, value in preset.items():
        out[key] = out.get(key, 0.0) + value
    return out
