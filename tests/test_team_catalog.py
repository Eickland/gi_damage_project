"""Проверки структуры: единый каталог и отсутствие связей «отряд → отряд»."""

from __future__ import annotations

import ast
import importlib
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from gi_damage.teams import catalog
from scripts.generate_teams import check_generated, load_family

ROOT = Path(__file__).resolve().parents[1]
TEAMS_DIR = ROOT / "gi_damage" / "teams"
TEAM_DIRS = {
    path.name: path for path in TEAMS_DIR.iterdir()
    if path.is_dir() and (path / "builds.py").is_file()
}


class TeamCatalogTest(unittest.TestCase):
    def test_every_team_is_registered_once(self) -> None:
        entries = catalog.all_entries()
        slugs = [entry.slug for entry in entries]
        self.assertEqual(len(slugs), len(set(slugs)), "дубли в каталоге")
        self.assertEqual(set(slugs), set(TEAM_DIRS))
        for group in catalog.CATALOG:
            self.assertTrue(group.title)
            self.assertTrue(group.entries)

    def test_scopes_are_consistent(self) -> None:
        all_slugs = catalog.all_slugs()
        report = set(catalog.report_slugs())
        cards = set(catalog.card_slugs())
        liyue = set(catalog.liyue_slugs())
        drafts = {
            entry.slug for group in catalog.CATALOG
            if group.kind == catalog.DRAFT for entry in group.entries
        }
        self.assertTrue(report <= cards)
        self.assertTrue(cards <= all_slugs)
        self.assertTrue(liyue <= all_slugs)
        self.assertFalse(report & liyue)
        self.assertFalse(drafts & (report | cards | liyue))

    def test_every_entry_resolves(self) -> None:
        for entry in catalog.all_entries():
            module = importlib.import_module(
                f"gi_damage.teams.{entry.slug}.builds")
            builder = getattr(module, entry.function)
            teams = builder()
            self.assertTrue(teams, entry.slug)

    def test_generated_entries_and_wrappers_match_factories(self) -> None:
        errors = check_generated()
        self.assertFalse(
            errors,
            "Каталог и сгенерированные обёртки разошлись:\n"
            + "\n".join(errors),
        )

    def test_generated_family_variants_are_nonempty_and_unique(self) -> None:
        for key in {entry.family for entry in catalog.generated_entries()}:
            family, _module = load_family(key)
            variants = family.variants()
            self.assertTrue(variants, key)
            slugs = [family.slug(variant) for variant in variants]
            self.assertEqual(len(slugs), len(set(slugs)), key)

    def test_team_modules_do_not_import_other_teams(self) -> None:
        violations: list[str] = []
        for path in TEAMS_DIR.rglob("*.py"):
            package = list(path.relative_to(ROOT).parent.parts)
            owner = package[2] if (
                len(package) > 2 and package[2] in TEAM_DIRS) else None
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                targets: set[str] = set()
                if isinstance(node, ast.ImportFrom):
                    if node.level:
                        base = package[:len(package) - (node.level - 1)]
                        parts = base + (node.module or "").split(".")
                        if (len(parts) >= 3
                                and parts[:2] == ["gi_damage", "teams"]):
                            targets.add(parts[2])
                    elif node.module:
                        parts = node.module.split(".")
                        if parts[:2] == ["gi_damage", "teams"] and len(parts) >= 3:
                            targets.add(parts[2])
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        parts = alias.name.split(".")
                        if (len(parts) >= 3
                                and parts[:2] == ["gi_damage", "teams"]):
                            targets.add(parts[2])
                for target in targets:
                    if target in TEAM_DIRS and target != owner:
                        violations.append(
                            f"{path.relative_to(ROOT)}:{node.lineno}: "
                            f"импорт команды {target}")
        self.assertFalse(
            violations,
            "Отряды не должны импортировать другие отряды:\n"
            + "\n".join(violations),
        )


if __name__ == "__main__":
    unittest.main()
