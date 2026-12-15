"""Сборка комбо с тегами Водяницы и Мадам Пин."""

from __future__ import annotations

from dataclasses import replace

from ...core.buffs import Buff
from ...core.entities import with_rotation
from ...data.tags import OFF, ON, VODYA_LEAD_ELEM


def tag_first(sources, tag: str, limit: float,
              source_tag: bool = False):
    """Пометить первые `limit` ударов тегом `tag`."""
    out = []
    left = float(limit)
    for src in sources:
        if left <= 0:
            out.append(src)
            continue
        occurrences = []
        for o in src.occurrences:
            if left <= 0:
                occurrences.append(o)
                continue
            take = min(o.count, left)
            if take:
                occurrences.append(replace(
                    o, count=take, state=frozenset(o.state) | {tag}))
            if take < o.count:
                occurrences.append(replace(o, count=o.count - take))
            left -= take
        extra = tuple(src.extra_tags)
        if source_tag and tag not in extra:
            extra += (tag,)
        out.append(replace(src, occurrences=tuple(occurrences),
                           extra_tags=extra))
    return tuple(out)


def off_field_first(sources, limit: float):
    """Первые `limit` ударов пометить как off-field (снять on-field)."""
    out = []
    left = float(limit)
    for src in sources:
        if left <= 0:
            out.append(src)
            continue
        occurrences = []
        for o in src.occurrences:
            if left <= 0:
                occurrences.append(o)
                continue
            take = min(o.count, left)
            if take:
                occurrences.append(replace(
                    o, count=take, state=(frozenset(o.state) - {ON}) | {OFF}))
            if take < o.count:
                occurrences.append(replace(o, count=o.count - take))
            left -= take
        out.append(replace(src, occurrences=tuple(occurrences)))
    return tuple(out)
