"""Local database (SQLite, part of Python: nothing to install).

One file: data/office.db. Every change to its structure is a numbered migration in MIGRATIONS; the database records
which ones it has applied (schema_migrations) and new ones run once, in order, at start-up. Before a migration runs on
an existing database, a copy is saved in data/backups/ so an update can never lose the owner's office.

Rules for whoever edits this file (people or coding agents):
- Never change or delete a migration that has shipped. Add a new one with the next number.
- Keep Python 3.9 compatible (no match statements, no `X | Y` types).
"""
import json
import os
import shutil
import sqlite3
import threading
import time

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.environ.get("AI_OFFICE_DATA") or os.path.join(APP_DIR, "data")
DB_FILE = "office.db"

_lock = threading.RLock()
_conn = None
_conn_path = None


def path():
    return os.path.join(DATA_DIR, DB_FILE)


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%S")


# ───────────────────────── migrations ─────────────────────────

def _script(c, sql):
    """Run several statements inside the current transaction (sqlite's executescript would commit early)."""
    for stmt in sql.split(";"):
        if stmt.strip():
            c.execute(stmt)


def _m1_core(c):
    """Core tables: settings, agents, brands, teams, folder permissions, tasks, audit log, models."""
    _script(c, """
    CREATE TABLE settings (
        key        TEXT PRIMARY KEY,
        value      TEXT NOT NULL,              -- JSON
        updated_at TEXT NOT NULL
    );
    CREATE TABLE agents (
        id             TEXT PRIMARY KEY,
        position       INTEGER NOT NULL DEFAULT 0,
        config         TEXT NOT NULL,          -- JSON agent definition (see docs/AGENT_SCHEMA.md)
        schema_version INTEGER NOT NULL DEFAULT 1,
        active         INTEGER NOT NULL DEFAULT 1,
        created_at     TEXT NOT NULL,
        updated_at     TEXT NOT NULL
    );
    CREATE TABLE brands (
        id         TEXT PRIMARY KEY,
        position   INTEGER NOT NULL DEFAULT 0,
        config     TEXT NOT NULL,              -- JSON
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE TABLE teams (
        id         TEXT PRIMARY KEY,
        name       TEXT NOT NULL,
        lead_agent TEXT REFERENCES agents(id) ON DELETE SET NULL,
        config     TEXT NOT NULL DEFAULT '{}', -- JSON: shared instructions, knowledge, permissions, priority
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    CREATE TABLE team_members (
        team_id  TEXT NOT NULL REFERENCES teams(id) ON DELETE CASCADE,
        agent_id TEXT NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
        position INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY (team_id, agent_id)
    );
    CREATE TABLE authorized_folders (
        id       INTEGER PRIMARY KEY AUTOINCREMENT,
        path     TEXT NOT NULL UNIQUE,
        access   TEXT NOT NULL CHECK (access IN ('read', 'readwrite')),
        added_at TEXT NOT NULL
    );
    CREATE TABLE agent_folder_access (
        agent_id  TEXT NOT NULL REFERENCES agents(id) ON DELETE CASCADE,
        folder_id INTEGER NOT NULL REFERENCES authorized_folders(id) ON DELETE CASCADE,
        access    TEXT NOT NULL CHECK (access IN ('none', 'read', 'readwrite')),
        PRIMARY KEY (agent_id, folder_id)
    );
    CREATE TABLE tasks (
        id          TEXT PRIMARY KEY,
        parent_id   TEXT REFERENCES tasks(id) ON DELETE SET NULL,
        agent_id    TEXT,
        team_id     TEXT,
        status      TEXT NOT NULL CHECK (status IN ('queued', 'running', 'waiting_agent', 'waiting_approval',
                                                    'done', 'failed', 'cancelled')),
        input       TEXT NOT NULL DEFAULT '',
        output      TEXT NOT NULL DEFAULT '',
        error       TEXT NOT NULL DEFAULT '',
        depth       INTEGER NOT NULL DEFAULT 0,
        attempts    INTEGER NOT NULL DEFAULT 0,
        created_at  TEXT NOT NULL,
        updated_at  TEXT NOT NULL,
        finished_at TEXT
    );
    CREATE INDEX tasks_status ON tasks(status);
    CREATE INDEX tasks_agent ON tasks(agent_id);
    CREATE TABLE task_events (
        id      INTEGER PRIMARY KEY AUTOINCREMENT,
        task_id TEXT NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
        at      TEXT NOT NULL,
        kind    TEXT NOT NULL,                  -- thinking / tool / handoff / approval / error / note
        message TEXT NOT NULL DEFAULT '',
        data    TEXT NOT NULL DEFAULT '{}'
    );
    CREATE INDEX task_events_task ON task_events(task_id);
    CREATE TABLE audit_log (
        id     INTEGER PRIMARY KEY AUTOINCREMENT,
        at     TEXT NOT NULL,
        actor  TEXT NOT NULL,                   -- 'owner', 'system' or an agent id
        action TEXT NOT NULL,
        target TEXT NOT NULL DEFAULT '',
        detail TEXT NOT NULL DEFAULT ''
    );
    CREATE TABLE models (
        name          TEXT PRIMARY KEY,         -- the Ollama tag, e.g. qwen3.5:9b
        role          TEXT NOT NULL DEFAULT '', -- 'default' for the office's main model
        details       TEXT NOT NULL DEFAULT '{}',
        registered_at TEXT NOT NULL
    );
    """)


def _m2_import_json(c):
    """Bring settings, agents and brands over from the JSON files earlier versions used (kept as they were)."""
    def read(name):
        p = os.path.join(DATA_DIR, name + ".json")
        try:
            with open(p, "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return None
    t = now()
    s = read("settings")
    if isinstance(s, dict):
        for k, v in s.items():
            c.execute("INSERT OR REPLACE INTO settings(key, value, updated_at) VALUES (?, ?, ?)", (k, json.dumps(v), t))
    bots = read("team_v3")
    if isinstance(bots, list) and bots:
        for i, b in enumerate(bots):
            if isinstance(b, dict) and b.get("id"):
                c.execute("INSERT OR REPLACE INTO agents(id, position, config, schema_version, active, created_at, updated_at) "
                          "VALUES (?, ?, ?, 1, 1, ?, ?)", (b["id"], i, json.dumps(b, ensure_ascii=False), t, t))
        c.execute("INSERT OR REPLACE INTO settings(key, value, updated_at) VALUES ('_seeded_agents', 'true', ?)", (t,))
    brands = read("brands_v3")
    if isinstance(brands, list) and brands:
        for i, b in enumerate(brands):
            if isinstance(b, dict) and b.get("id"):
                c.execute("INSERT OR REPLACE INTO brands(id, position, config, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                          (b["id"], i, json.dumps(b, ensure_ascii=False), t, t))
        c.execute("INSERT OR REPLACE INTO settings(key, value, updated_at) VALUES ('_seeded_brands', 'true', ?)", (t,))


def _m3_system_scans(c):
    """Hardware / Ollama scans, so the setup wizard and Settings can show the last result without re-scanning."""
    _script(c, """
    CREATE TABLE system_scans (
        id     INTEGER PRIMARY KEY AUTOINCREMENT,
        at     TEXT NOT NULL,
        result TEXT NOT NULL                    -- JSON from core/system_scan.py
    );
    """)


def _m4_departments(c):
    """Departments: each is its own office floor with its members, plain-English instructions and teams (who passes work
    to whom). Members are listed by agent id inside config (no foreign key: saving the agents list must never wipe them)."""
    _script(c, """
    CREATE TABLE departments (
        id         TEXT PRIMARY KEY,
        position   INTEGER NOT NULL DEFAULT 0,
        config     TEXT NOT NULL,              -- JSON: name, emoji, instructions, members, teams[...]
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    );
    """)


MIGRATIONS = [
    (1, "core tables", _m1_core),
    (2, "import settings, agents and brands from JSON", _m2_import_json),
    (3, "system scans", _m3_system_scans),
    (4, "departments", _m4_departments),
]
LATEST = MIGRATIONS[-1][0]


def _applied(c):
    c.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version INTEGER PRIMARY KEY, name TEXT NOT NULL, "
              "applied_at TEXT NOT NULL)")
    return {r[0] for r in c.execute("SELECT version FROM schema_migrations")}


def _backup(reason):
    src = path()
    if not os.path.exists(src) or os.path.getsize(src) == 0:
        return None
    folder = os.path.join(DATA_DIR, "backups")
    os.makedirs(folder, exist_ok=True)
    dst = os.path.join(folder, "office-%s-%s.db" % (time.strftime("%Y%m%d-%H%M%S"), reason))
    shutil.copy2(src, dst)
    return dst


def migrate(c):
    """Apply every migration not yet applied, each in its own transaction. Returns the versions applied."""
    done = _applied(c)
    todo = [m for m in MIGRATIONS if m[0] not in done]
    if not todo:
        return []
    if done:  # an existing office is being updated: keep a copy first
        c.commit()
        _backup("before-v%d" % todo[0][0])
    applied = []
    for version, name, fn in todo:
        try:
            c.execute("BEGIN")
            fn(c)
            c.execute("INSERT INTO schema_migrations(version, name, applied_at) VALUES (?, ?, ?)", (version, name, now()))
            c.execute("COMMIT")
            applied.append(version)
        except Exception:
            c.execute("ROLLBACK")
            raise
    return applied


def version(c=None):
    c = c or conn()
    row = c.execute("SELECT MAX(version) FROM schema_migrations").fetchone()
    return row[0] or 0


# ───────────────────────── connection ─────────────────────────

def conn():
    """The shared connection (opened and migrated on first use). Use `with lock():` around multi-step writes."""
    global _conn, _conn_path
    with _lock:
        if _conn is None or _conn_path != path():
            os.makedirs(DATA_DIR, exist_ok=True)
            c = sqlite3.connect(path(), check_same_thread=False, isolation_level=None, timeout=30)
            c.row_factory = sqlite3.Row
            c.execute("PRAGMA foreign_keys = ON")
            c.execute("PRAGMA journal_mode = WAL")
            migrate(c)
            _conn, _conn_path = c, path()
        return _conn


def lock():
    return _lock


def close():
    global _conn, _conn_path
    with _lock:
        if _conn is not None:
            _conn.close()
        _conn, _conn_path = None, None


class transaction:
    """`with db.transaction() as c:` runs the block as one all-or-nothing write."""
    def __enter__(self):
        _lock.acquire()
        self.c = conn()
        self.c.execute("BEGIN")
        return self.c

    def __exit__(self, kind, value, tb):
        try:
            self.c.execute("ROLLBACK" if kind else "COMMIT")
        finally:
            _lock.release()
        return False


# ───────────────────────── small helpers used by store.py ─────────────────────────

def get_setting(key, default=None):
    with _lock:
        row = conn().execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return json.loads(row[0]) if row else default


def all_settings():
    with _lock:
        rows = conn().execute("SELECT key, value FROM settings WHERE key NOT LIKE '\\_%' ESCAPE '\\'").fetchall()
    return {r[0]: json.loads(r[1]) for r in rows}


def set_settings(values):
    t = now()
    with transaction() as c:
        for k, v in values.items():
            c.execute("INSERT INTO settings(key, value, updated_at) VALUES (?, ?, ?) "
                      "ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
                      (k, json.dumps(v, ensure_ascii=False), t))


def _rows(table):
    with _lock:
        return [json.loads(r[0]) for r in conn().execute("SELECT config FROM %s ORDER BY position, created_at" % table)]


def _replace(table, items):
    """Save the full ordered list (what the UI sends), keeping created_at for rows that already exist."""
    t = now()
    with transaction() as c:
        old = {r[0]: r[1] for r in c.execute("SELECT id, created_at FROM %s" % table)}
        keep = [i.get("id") for i in items if isinstance(i, dict) and i.get("id")]
        for gone in set(old) - set(keep):
            c.execute("DELETE FROM %s WHERE id = ?" % table, (gone,))
        for pos, item in enumerate(i for i in items if isinstance(i, dict) and i.get("id")):
            cols = "id, position, config, created_at, updated_at"
            vals = (item["id"], pos, json.dumps(item, ensure_ascii=False), old.get(item["id"], t), t)
            c.execute("INSERT INTO %s(%s) VALUES (?, ?, ?, ?, ?) ON CONFLICT(id) DO UPDATE SET position = excluded.position, "
                      "config = excluded.config, updated_at = excluded.updated_at" % (table, cols), vals)


def agents():
    return _rows("agents")


def save_agents(items):
    _replace("agents", items)


def brands():
    return _rows("brands")


def save_brands(items):
    _replace("brands", items)


def departments():
    return _rows("departments")


def save_departments(items):
    _replace("departments", items)


def audit(actor, action, target="", detail=""):
    with _lock:
        conn().execute("INSERT INTO audit_log(at, actor, action, target, detail) VALUES (?, ?, ?, ?, ?)",
                       (now(), actor, action, target, detail if isinstance(detail, str) else json.dumps(detail)))


def save_scan(result):
    with _lock:
        conn().execute("INSERT INTO system_scans(at, result) VALUES (?, ?)", (now(), json.dumps(result)))
        conn().execute("DELETE FROM system_scans WHERE id NOT IN (SELECT id FROM system_scans ORDER BY id DESC LIMIT 20)")


def last_scan():
    with _lock:
        row = conn().execute("SELECT at, result FROM system_scans ORDER BY id DESC LIMIT 1").fetchone()
    return dict(json.loads(row[1]), saved_at=row[0]) if row else None


def register_model(name, role="", details=None):
    t = now()
    with transaction() as c:
        if role == "default":
            c.execute("UPDATE models SET role = '' WHERE role = 'default'")
        c.execute("INSERT INTO models(name, role, details, registered_at) VALUES (?, ?, ?, ?) ON CONFLICT(name) DO UPDATE "
                  "SET role = excluded.role, details = excluded.details", (name, role, json.dumps(details or {}), t))
