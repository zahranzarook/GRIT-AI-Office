# Database

File: `data/office.db` (SQLite, part of Python). Code: `core/db.py`.

## Migrations
- `MIGRATIONS` in `core/db.py` is an ordered list of `(number, name, function)`. Applied numbers are stored in `schema_migrations`.
- At start-up every missing migration runs once, in order, each in its own transaction (all or nothing).
- Before migrating an existing database, a copy goes to `data/backups/office-<date>-before-v<N>.db`.
- **Never edit or remove a shipped migration.** Add a new one with the next number. Keep Python 3.9 syntax.

| # | Name | What it does |
| --- | --- | --- |
| 1 | core tables | Creates the tables below |
| 2 | import JSON | Copies `settings.json`, `team_v3.json`, `brands_v3.json` from older versions (files are left in place) |
| 3 | system scans | Table for saved hardware/Ollama scans |

## Tables
| Table | Holds | Used by |
| --- | --- | --- |
| settings | key → JSON value (keys starting `_` are internal flags) | `store.settings()`, `store.save_settings()` |
| agents | one row per agent: position, JSON config, schema_version, active | `store.bots()`, `store.save_bots()` |
| brands | one row per brand/project: position, JSON config | `store.brands()`, `store.save_brands()` |
| teams, team_members | teams, leader, members (Phase 4) | — |
| authorized_folders, agent_folder_access | folders the owner allowed, and per-agent access (Phase 2–3) | — |
| tasks, task_events | persistent task queue and step log (Phase 4) | — |
| audit_log | who changed what (owner, system or an agent) | settings saves, model downloads, default model |
| models | registered models; role `default` = the office's model | `core/models.py` |
| system_scans | last 20 hardware/Ollama scans | `core/models.py` |

## Rules
- Write through `db.transaction()` (or the helpers) so multi-step changes are atomic.
- Never store API keys or passwords in the database; they belong in the OS credential store.
- First start seeds the 7 starter agents once (Amara, Kofi and others are ready-made hires in New hire, `store.READY_HIRES`) (`_seeded_agents`); if the owner deletes them all, they stay deleted.
