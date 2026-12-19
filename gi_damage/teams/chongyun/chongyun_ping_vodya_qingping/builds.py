"""Чун Юнь / Цин Пин / Мадам Пин / Водяница."""

from __future__ import annotations

from dataclasses import replace

from ....core.cycle import Phase
from ....core.engine import Config, Team
from ....core.entities import Build, Enemy, add_state_tags, with_rotation
from ....core.stats import S
from ....data.artifacts import (BLIZZARD, EMPYREAN, MILLELITH, NOBLESSE)
from ....data.artifacts_presets import (STANDART_SUBSTAT_FULL_HP_PRESET,
                                           stats_with_preset)
from ....data.characters.chongyun import (CHONGYUN_COMBO_DICT,
                                      CHONGYUN_NAME,CHONGYUN_ROTATION_TIMES)
from ....data.characters.ping import PING_COMBO_DICT, PING_KIT, PING_NAME
from ....data.characters.qingping import (QING_COMBO_DICT, QING_KIT,
                                          QING_NAME)
from ....data.characters.vodyanitsa import VODYA_COMBO_DICT
from ....data.tags import (BANEWARD, BANEWARD_OFF, CLEANSING, CLEANSING_OFF,
                          TTDS, VODYA_LEAD_ELEM,LAYERED_FROST,NOBLE)
from ....data.weapons import (CODEX_FAVONIUS, DEATHMATCH, SONG_OF_STILLNESS,
                             TTDS_CATALYSATOR,SERPENT_SPINE)
from ..._shared.ganyu_vodya import off_field_first, tag_first

NAME = "C6R0 Чун Юнь, C0R0 Водяница, C0R0 Мадам Пин, C6R0 Цин Пин"
ROTATION = ("Цин Пин EQ / Мадам Пин EQ / Водяница E / "
            "Чун Юнь EQ N4d N4d N4d")

CHONGYUN_TIME = CHONGYUN_ROTATION_TIMES["4nd3"]
QING_TIME = 1.6
PING_TIME = 2.1
VODYA_TIME = 1.5

def _chongyun(chongyun_c: int = 6):
    combo = CHONGYUN_COMBO_DICT["4nd3"]
    # Сначала собираем источники выбранного созвездия: патч C6 меняет
    # Cloud-Parting Star уже после tag_first, иначе теги на нём теряются.
    sources = tuple(
        Build(character=combo, constellation=chongyun_c).all_sources())
    sources = tag_first(sources, VODYA_LEAD_ELEM, 25)
    sources = tag_first(sources, NOBLE, 8)
    constellations = {
        number: replace(c, sources=(), patches={})
        for number, c in combo.constellations.items()
    }
    return replace(
        combo,
        sources=sources,
        constellations=constellations,
    )


def _qing():
    sources = off_field_first(QING_COMBO_DICT["eq"].sources, 10)
    sources = tag_first(sources, VODYA_LEAD_ELEM, 5)
    sources = tag_first(sources, CLEANSING_OFF, 6, source_tag=True)
    sources = tag_first(sources, BANEWARD_OFF, 8)
    sources = tag_first(sources, NOBLE, 6)
    sources = tag_first(sources, LAYERED_FROST, 6)
    return with_rotation(QING_KIT, sources=sources)


def _ping():
    sources = off_field_first(PING_COMBO_DICT["eq_liyue3"].sources, 10)
    sources = tag_first(sources, VODYA_LEAD_ELEM, 5)
    sources = tag_first(sources, NOBLE, 6)
    return with_rotation(PING_KIT, sources=sources)


def chongyun_build(constellation: int = 6,
                   weapon=SERPENT_SPINE.at(1),
                   artifacts=(BLIZZARD,)) -> Build:
    return Build(
        character=_chongyun(constellation), constellation=constellation,
        weapon=weapon, artifacts=tuple(artifacts),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466, "dmg_bonus.cryo": 0.466,
            S.CRIT_VALUE: 0.622}),
        time=CHONGYUN_TIME)


def make_team(name: str = NAME, chongyun_c: int = 6) -> Team:
    vodya = Build(
        character=VODYA_COMBO_DICT["sc_off_field"], constellation=0,
        weapon=TTDS_CATALYSATOR.at(5), artifacts=(MILLELITH,),
        extra_stats=stats_with_preset({
            S.HP_PCT: 0.466 * 3},
            preset=STANDART_SUBSTAT_FULL_HP_PRESET), time=VODYA_TIME)
    ping = Build(
        character=_ping(), constellation=0,
        weapon=DEATHMATCH.at(1), artifacts=(NOBLESSE,),
        extra_stats=stats_with_preset({S.ATK_PCT: 0.466, "dmg_bonus.hydro": 0.466,
            S.CRIT_VALUE:  0.622,}),
        time=PING_TIME)
    qingping = Build(
        character=_qing(), constellation=6,
        weapon=CODEX_FAVONIUS.at(5), artifacts=(EMPYREAN,),
        extra_stats=stats_with_preset({
            S.ATK_PCT: 0.466 , "dmg_bonus.cryo": 0.466,
            S.CRIT_VALUE: 0.622}), time=QING_TIME)
    chongyun = chongyun_build(chongyun_c)

    return Team(
        name=name, builds=[vodya, qingping, ping, chongyun],
        enemy=Enemy(res={"cryo": 0.1, "hydro": 0.1},
                    def_mult=0.4875, elevation=0.0),
        rotation=ROTATION, config=Config())


def all_teams():
    return {NAME: make_team()}
