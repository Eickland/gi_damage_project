# Результаты расчётов

Файлы в этой папке — готовые отчёты и выгрузки, которые читает сайт `gi_web`
и сервер конструктора. Запускайте команды из корня `gi_damage_project`.

| Файл | Чем обновляется |
|---|---|
| `star_teams/звездные команды.html` | `python -m scripts.render_new_teams_pdf --html-only` |
| `star_teams/ростеры звездных команд.html` | `python -m scripts.render_all_rosters` |
| `star_teams/инвест звездных команд.html` | `python -m scripts.render_all_invest` |
| `star_teams/инвест-4.html`, `инвест-5.html`, `инвест-6.html` | `python -m scripts.render_teams_at_cost --cost N --html-only` |
| `star_teams/star_teams_combat_cards.json` | `python -m scripts.render_combat_cards` |
| `liyue/liyue_teams.html` | `python -m scripts.liyue.render_liyue_teams` |
| `liyue/ростеры ли юэ.html` | `python -m scripts.liyue.render_liyue_rosters` |
| `liyue/liyue_combat_cards.json` | `python -m scripts.liyue.render_liyue_combat_cards` |

Скрипты создают нужные каталоги сами. PDF-версии считаются локальными
артефактами и не попадают в git; HTML и JSON-карточки отслеживаются.

Пути по умолчанию заданы в `scripts/paths.py`. Если меняете расположение
результатов, одновременно обновите `gi_web/content.json`, `gi_web/compose*.yaml`
и `Dockerfile.worker`.
