"""
Теги состояний, используемые в данных.

Состояние источника урона — это набор таких тегов. Постоянные и
псевдопостоянные баффы не требуют тегов вообще; временные — требуют.

Добавляйте свои теги свободно: движок ничего о них не знает,
он только сравнивает множества строк.
"""

# --- где находится персонаж ------------------------------------------------ #
ON = "on_field"      # персонаж на поле
OFF = "off_field"    # персонаж вне поля

# --- окна временных усилений ----------------------------------------------- #
#: окно «Инструктор + A4 Сахарозы» (в таблице — «instructor + Sucrose»)
INST = "instructor"



#: 15с усиление звзедного урона от Крио ГГ
FROSTGLOW = "frostglow"

# --- Весна: состояние «Armed for Action» ------------------------------------ #
ARMED = "armed_for_action"

DA1 = "da1"
DA2 = "da2"
DA3 = "da3"
DA4 = "da4"
DA5 = "da5"
DA6 = "da6"

# --- Сахароза ------------------------------------ #
SUCROSE_PASSIVE = "sucrose_passive"

# --- Водяница ------------------------------------ #
VODYA_LEAD  = "vodya_lead"     # 1-й потраченный стак Lead Vocal
VODYA_CHORUS = "vodya_chorus"  # 1-й потраченный стак Chorus
#: Удар активного персонажа, тратящий стак Lead Vocal на элементальный
#: ГИДРО/КРИО урон (режим без Wandering Vortex)
VODYA_LEAD_ELEM = "vodya_lead_elem"

# --- Мидзуки ------------------------------------ #
MIZUKI_C1 = "mizuki_c1" # увеличение урона звездного рассеивания от с1

#: окно состояния «Дрейф грёз» (Dreamdrifter) Мидзуки — пока она на поле.
#: В нём работают эффекты её C2: бонус урона отряду и снижение сопротивлений цели.
DREAM = "dreamdrifter"

# --- Сандроне ------------------------------------ #
DECODING = "decoding"
SANDRONE_CA_STACKS_1 = "sandrone_ca_1"
SANDRONE_CA_STACKS_2 = "sandrone_ca_2"
SANDRONE_CA_STACKS_3 = "sandrone_ca_3"

#: окно «Эпоса»; величину баффа движок выбирает по времени ротации
TTDS = "ttds"

#Анемо сет
VV_CRYO = "vv_cryo"
VV_PYRO = "vv_pyro"
VV_HYDRO = "vv_hydro"
VV_ELECTRO = "vv_electro"

#С6 диона
CATS_TAIL = "cats_tail"

#Ци ци
SEVEN_SACRED = "seven_sacred"

#Церемония знати
NOBLE = "noble"

# --- Сайно ------------------------------------ #
#: Сайно в состоянии «Pactsworn Pathclearer» (после взрыва стихии)
PACTSWORN = "pactsworn_pathclearer"
#: «Together We Rise» (C1 Radiance) на персонаже, на которого Сайно переключился
TOGETHER_WE_RISE = "together_we_rise"
#: Тег источников «Duststalker Bolt - Starsame» (доп. базовый урон от МС, A4)
STARSAME = "starsame"

# --- Яэ Мико ------------------------------------ #
#: Тег источников «Сесшо Сакура» (бонус от МС, C6 игнор защиты)
SESSHOU_SAKURA = "sesshou_sakura"

# --- Валера ------------------------------------ #
#: Окно «Offensive Directive»: удар активного персонажа, тратящий стак
#: (электро урон звёздного проводника получает доп. базовый урон от АТК Валеры)
OFFENSIVE_DIRECTIVE = "offensive_directive"

# --- Ризли ------------------------------------ #
#: C1 Ризли: +50% урона SC 5-го удара после Luster: Vaulting Fist и
#: +50% урона Luster: Vaulting Fist после 5-го удара
WRIO_C1 = "wriothesley_c1"

# --- Николь ------------------------------------ #
#: Guidance of Theosis (Methexis): активный персонаж провёл на поле 3 с → +300 АТК
THEOSIS = "guidance_of_theosis"

# --- Цзы Бай ------------------------------------ #
#: Первый Spirit Steed's Stride после входа в Lunar Phase Shift (C1: +220%)
ZIBAI_C1 = "zibai_c1"

# --- Линея ------------------------------------ #
#: Удар лунной кристаллизации, тратящий стак Field Catalog (C1 Линеи)
FIELD_CATALOG = "field_catalog"

# --- Иллуги ------------------------------------ #
#: Удар активного персонажа, тратящий стак Nightingale's Song (взрыв Иллуги)
NIGHTINGALE = "nightingale_song"

# --- Лаума ------------------------------------ #
#: Удар лунных бутонов, тратящий стак Pale Hymn (взрыв Лаумы)
PALE_HYMN = "pale_hymn"

# --- Ху Тао ------------------------------------ #
#: Окно «Путеводитель по загробной жизни» (Paramita Papilio):
#: бонус АТК от макс. HP и пиро-инфузия обычных/заряженных атак.
PARAMITA = "paramita_papilio"

# --- Николь ------------------------------------ #
#: Уникальный тег источника «Проекция священного таинства»:
#: на него навешивается плоская добавка от пассивки Николь.
ARCANE_PROJECTION = "arcane_projection"

#Элегия
ELEGY = "ELEGY"

#Рассветная песнь
AUBADE_SPECIAL = "AUBADE_SPECIAL"
# --- Даника ------------------------------------ #
#: Удар звёздного проводника, тратящий стак C2 Даники
#: (доп. базовый урон = 100% АТК Даники). 10 стаков активному, 7 остальным.
DANIKA_C2 = "danika_c2"
#: Служебное состояние: АТК Даники без её собственного бонуса АТК от взрыва
#: (чтобы бафф «12.5% АТК отряду» не считал сам себя).
DANIKA_SNAPSHOT = "danika_snapshot"

# --- Фракции ---------------------------------- #
# Фракция персонажа задаётся в его файле: Character(..., faction=NODKRAI).
# Движок считает, сколько персонажей каждой фракции в отряде, и добавляет
# в состояние теги резонансов (см. data/factions.py). Баффы, таланты,
# оружие и артефакты могут требовать эти теги через Buff(requires=...).
#
#: Персонаж принадлежит фракции «Нодкрай» (метка на самом персонаже).
FACTION_NODKRAI = "faction_nodkrai"
#: Персонаж принадлежит фракции «Ведьмовство».
FACTION_WITCHCRAFT = "faction_witchcraft"
#: Персонаж принадлежит фракции «Ли Юэ».
FACTION_LIYUE = "faction_liyue"
#: Персонаж принадлежит фракции «Натлан».
FACTION_NATLAN = "faction_natlan"
#: Заряды Очищения Мадам Пин на удары на поле и вне поля.
CLEANSING = "cleansing"
CLEANSING_OFF = "cleansing_off"
#: Удары Breakthrough Barb / Exquisite Breakthrough Barb Е Лань.
BREAKTHROUGH = "breakthrough"
#: «Просветлённый» персонаж Ли Юэ (Enlightenment: Baneward).
ENLIGHTENED = "enlightened"
#: Резонанс Ли Юэ: в отряде 2+ просветлённых персонажа.
ENLIGHTENED_RESONANCE = "enlightened_resonance"
#: Дополнительный стак Очищения от Baneward.
BANEWARD = "baneward"
BANEWARD_OFF = "baneward_off"
#: Удары падающей атаки.
PLUNGE = "plunge"
#: Стрелы/цветение Гань Юй.
FROSTFLAKE = "frostflake"
BLOOM = "bloom"
AIMED = "aimed"
C6 = "c6"
SHENHE_Q = "shenhe_q"
SHENHE_QUILL = "shenhe_quill"
ESCOFFIER_C2 = "escoffier_c2"
#: 1+ персонажей Нодкрая: «Зарождающееся сияние» (Nascent Gleam).
MOONSIGN = "moonsign"
#: 2+ персонажей Нодкрая: «Лунное знамение» / «Высшее сияние» (Ascendant Gleam).
MOON_OMEN = "moon_omen"
#: 2+ персонажей Ведьмовства: резонанс фракции (эффекты пока не добавлены).
WITCHCRAFT_COVEN = "witchcraft_coven"

#Сяо: +15% к урону навыка после каждого применения навыка в течении 7 с (до 3 раз)
HEAVEN_FALL_1 = "heaven_fall_1"
HEAVEN_FALL_2 = "heaven_fall_2"
HEAVEN_FALL_3 = "heaven_fall_3"

#Фарузан: доп базовый урон от пассивки
HURRICANE_GUARD = "hurricane_guard"

#Чун Юнь: снижение сопротивления крио на 10% для команды после применения навыка (LAYERED_FROST)
LAYERED_FROST = "layered_frost"

#Сянь Юнь доп базовый урон к 8 атакам в падении
XIANYUN_FLAT_PLUNGE_BUFF = "xianyun_flat_plunge_buff"
__all__ = ["ON", "OFF", "INST", "DREAM", "FROSTGLOW",
           "ARMED", "DA1", "DA2", "DA3", "DA4", "DA5", "DA6","VODYA_LEAD","VODYA_CHORUS","TTDS","VV_CRYO","VV_PYRO"
           ,"VV_HYDRO","VV_ELECTRO","CATS_TAIL","SEVEN_SACRED","MIZUKI_C1","DECODING","SANDRONE_CA_STACKS_1","SANDRONE_CA_STACKS_2","SANDRONE_CA_STACKS_3",
           "NOBLE","PACTSWORN","TOGETHER_WE_RISE","SESSHOU_SAKURA","STARSAME","ELEGY","OFFENSIVE_DIRECTIVE","WRIO_C1","THEOSIS","VODYA_LEAD_ELEM",
           "ZIBAI_C1","FIELD_CATALOG","NIGHTINGALE","PALE_HYMN","SUCROSE_PASSIVE","AUBADE_SPECIAL","DANIKA_C2","DANIKA_SNAPSHOT",
           "FACTION_NODKRAI","FACTION_WITCHCRAFT","MOONSIGN","MOON_OMEN","WITCHCRAFT_COVEN",
           "FACTION_LIYUE","PARAMITA","ARCANE_PROJECTION","FACTION_NATLAN",
           "CLEANSING","CLEANSING_OFF","BREAKTHROUGH","ENLIGHTENED",
           "ENLIGHTENED_RESONANCE","BANEWARD","BANEWARD_OFF","PLUNGE",
           "FROSTFLAKE","BLOOM","AIMED","C6","SHENHE_Q","SHENHE_QUILL",
           "ESCOFFIER_C2","HEAVEN_FALL_1","HEAVEN_FALL_2","HEAVEN_FALL_3","XIANYUN_FLAT_PLUNGE_BUFF","HURRICANE_GUARD","LAYERED_FROST"]
