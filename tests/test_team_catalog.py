"""Проверки структуры: каталог, папки по ДД и отсутствие связей «отряд → отряд»."""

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
    path.parent.name: path.parent
    for dd_dir in TEAMS_DIR.iterdir()
    if dd_dir.is_dir() and not dd_dir.name.startswith("_")
    for path in dd_dir.glob("*/builds.py")
}


class TeamCatalogTest(unittest.TestCase):
    def test_every_team_is_registered_once(self) -> None:
        entries = catalog.all_entries()
        slugs = [entry.slug for entry in entries]
        self.assertEqual(len(slugs), len(set(slugs)), "дубли в каталоге")
        self.assertEqual(set(slugs), set(TEAM_DIRS))
        dd_folders = {
            path.name for path in TEAMS_DIR.iterdir()
            if path.is_dir() and not path.name.startswith("_")
        }
        self.assertEqual(dd_folders, set(catalog.DD_FOLDERS.values()))
        self.assertEqual(
            len(catalog.DD_FOLDERS), len(set(catalog.DD_FOLDERS.values())),
            "разные ДД не должны вести в одну папку",
        )
        for folder in dd_folders:
            self.assertTrue(
                (TEAMS_DIR / folder / "__init__.py").is_file(), folder)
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
            self.assertTrue(
                (TEAMS_DIR / entry.dd_folder / entry.slug / "builds.py").is_file(),
                entry.slug,
            )
            module = importlib.import_module(entry.builds_module)
            builder = getattr(module, entry.function)
            teams = builder()
            self.assertTrue(teams, entry.slug)
            for team in teams.values():
                self.assertEqual(
                    team.dd_name(),
                    entry.dd,
                    f"{entry.slug}: ДД {team.dd_name()!r} не совпадает с "
                    f"каталогом {entry.dd!r}",
                )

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
        packages = {entry.package: entry.slug for entry in catalog.all_entries()}
        violations: list[str] = []
        for path in TEAMS_DIR.rglob("*.py"):
            if "__pycache__" in path.parts:
                continue
            relative_parts = path.relative_to(TEAMS_DIR).parts
            owner = (
                relative_parts[1]
                if len(relative_parts) >= 3
                and relative_parts[0] in catalog.DD_FOLDERS.values()
                and relative_parts[1] in TEAM_DIRS
                else None
            )
            module_parts = tuple(
                path.relative_to(ROOT).with_suffix("").parts)
            package = (
                module_parts
                if path.name == "__init__.py"
                else module_parts[:-1]
            )
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    if node.level:
                        if node.level > len(package):
                            continue
                        base = package[:len(package) - (node.level - 1)]
                        target_parts = base + tuple(
                            (node.module or "").split("."))
                    elif node.module:
                        target_parts = tuple(node.module.split("."))
                    else:
                        continue
                    targets = [".".join(target_parts)]
                elif isinstance(node, ast.Import):
                    targets = [alias.name for alias in node.names]
                else:
                    continue
                for target in targets:
                    for team_package, slug in packages.items():
                        if (target == team_package
                                or target.startswith(team_package + ".")):
                            if slug != owner:
                                violations.append(
                                    f"{path.relative_to(ROOT)}:{node.lineno}: "
                                    f"импорт команды {slug}")
                            break
        self.assertFalse(
            violations,
            "Отряды не должны импортировать другие отряды:\n"
            + "\n".join(violations),
        )


if __name__ == "__main__":
    unittest.main()
