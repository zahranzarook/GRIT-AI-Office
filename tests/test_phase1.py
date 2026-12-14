"""Phase 1 tests: database + migrations, store on the database, system scan, model advice, model downloads.

Run from the app folder:  python3 -m unittest discover -s tests -v
Each test uses its own temporary data folder; the real office data is never touched.
"""
import json
import os
import shutil
import sys
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from core import db, model_advisor, models, store, system_scan  # noqa: E402


class TempData(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="aio-test-")
        db.close()
        db.DATA_DIR = self.dir
        store.DATA_DIR = self.dir

    def tearDown(self):
        db.close()
        shutil.rmtree(self.dir, ignore_errors=True)


class DatabaseTests(TempData):
    def test_fresh_database_has_all_migrations(self):
        c = db.conn()
        self.assertEqual(db.version(c), db.LATEST)
        tables = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for t in ("settings", "agents", "brands", "teams", "team_members", "authorized_folders", "agent_folder_access",
                  "tasks", "task_events", "audit_log", "models", "system_scans", "schema_migrations"):
            self.assertIn(t, tables)

    def test_migrations_run_once(self):
        c = db.conn()
        self.assertEqual(db.migrate(c), [])
        n = c.execute("SELECT COUNT(*) FROM schema_migrations").fetchone()[0]
        self.assertEqual(n, len(db.MIGRATIONS))

    def test_imports_json_from_earlier_versions(self):
        with open(os.path.join(self.dir, "settings.json"), "w") as f:
            json.dump({"office_name": "Old Office", "model": "qwen3.5:9b"}, f)
        with open(os.path.join(self.dir, "team_v3.json"), "w") as f:
            json.dump([{"id": "a1", "name": "Ann", "tool": "write"}, {"id": "b2", "name": "Ben", "tool": "research"}], f)
        self.assertEqual(store.settings()["office_name"], "Old Office")
        self.assertEqual([b["name"] for b in store.bots()], ["Ann", "Ben"])  # imported, not replaced by the starters
        self.assertTrue(os.path.exists(os.path.join(self.dir, "team_v3.json")))  # the old file is left alone

    def test_update_backs_up_existing_database_first(self):
        full = db.MIGRATIONS
        try:
            db.MIGRATIONS = full[:2]
            db.conn()
            db.close()
        finally:
            db.MIGRATIONS = full
        c = db.conn()
        self.assertEqual(db.version(c), db.LATEST)
        backups = os.listdir(os.path.join(self.dir, "backups"))
        self.assertEqual(len(backups), 1)
        self.assertIn("before-v3", backups[0])

    def test_failed_migration_rolls_back(self):
        def broken(c):
            c.execute("CREATE TABLE half_done (x INTEGER)")
            raise RuntimeError("boom")
        full = db.MIGRATIONS
        try:
            db.MIGRATIONS = full + [(99, "broken", broken)]
            with self.assertRaises(RuntimeError):
                db.conn()
            db.close()
            db.MIGRATIONS = full
            c = db.conn()
            names = {r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            self.assertNotIn("half_done", names)
            self.assertEqual(db.version(c), db.LATEST)
        finally:
            db.MIGRATIONS = full

    def test_transaction_is_all_or_nothing(self):
        store.save_settings({"office_name": "Before"})
        with self.assertRaises(RuntimeError):
            with db.transaction() as c:
                c.execute("UPDATE settings SET value = ? WHERE key = 'office_name'", (json.dumps("During"),))
                raise RuntimeError("stop")
        self.assertEqual(store.settings()["office_name"], "Before")


class StoreTests(TempData):
    def test_first_start_seeds_eight_starter_agents(self):
        names = [b["name"] for b in store.bots()]
        self.assertEqual(len(names), 8)
        self.assertEqual(names[:3], ["James", "Roohi", "Xi Chen"])

    def test_removing_every_agent_is_respected(self):
        store.bots()
        store.save_bots([])
        self.assertEqual(store.bots(), [])

    def test_save_keeps_order_and_edits(self):
        bots = store.bots()
        bots[0]["name"] = "Jim"
        bots.reverse()
        store.save_bots(bots)
        again = store.bots()
        self.assertEqual(again[-1]["name"], "Jim")
        self.assertEqual(len(again), 8)

    def test_unknown_settings_are_ignored(self):
        store.save_settings({"office_name": "Nova Studio", "evil_key": "x"})
        s = store.settings()
        self.assertEqual(s["office_name"], "Nova Studio")
        self.assertNotIn("evil_key", s)

    def test_settings_changes_are_audited(self):
        store.save_settings({"office_name": "A"})
        row = db.conn().execute("SELECT action, target FROM audit_log ORDER BY id DESC LIMIT 1").fetchone()
        self.assertEqual(row[0], "settings.save")
        self.assertIn("office_name", row[1])


def fake_scan(ram, accel="metal", gpus=None, free_disk=200, installed=(), installed_ollama=True, running=True):
    return {"memory": {"total_gb": ram}, "acceleration": accel, "gpus": gpus or [],
            "disk": {"models": {"free_gb": free_disk}},
            "ollama": {"installed": installed_ollama, "running": running,
                       "models": [{"name": n, "size_gb": 3} for n in installed]}}


class AdvisorTests(unittest.TestCase):
    def rec(self, **kw):
        return model_advisor.recommend(fake_scan(**kw))

    def test_8gb_mac_gets_4b(self):
        r = self.rec(ram=8)
        self.assertEqual(r["recommended"]["tag"], "qwen3.5:4b")
        self.assertIsNotNone(r["lighter"])

    def test_16gb_mac_gets_9b(self):
        self.assertEqual(self.rec(ram=16)["recommended"]["tag"], "qwen3.5:9b")

    def test_32gb_mac_offers_a_stronger_option(self):
        r = self.rec(ram=32)
        self.assertEqual(r["recommended"]["tag"], "qwen3.5:9b")
        self.assertIn(r["stronger"]["tag"], ("qwen3.5:27b", "qwen3.5:35b"))

    def test_64gb_mac_gets_a_large_model(self):
        self.assertGreaterEqual(self.rec(ram=64)["recommended"]["params_b"], 27)

    def test_cpu_only_pc_is_warned_and_kept_small(self):
        r = self.rec(ram=16, accel="cpu")
        self.assertEqual(r["recommended"]["tag"], "qwen3.5:4b")
        self.assertEqual(r["recommended"]["speed"], "slow")
        self.assertTrue(any("graphics card" in w for w in r["warnings"]))

    def test_nvidia_8gb_card_with_lots_of_ram(self):
        r = self.rec(ram=32, accel="cuda", gpus=[{"vendor": "NVIDIA", "vram_gb": 8, "unified": False}])
        self.assertEqual(r["recommended"]["tag"], "qwen3.5:4b")
        self.assertEqual(r["stronger"]["fit"], "split")
        self.assertEqual(r["stronger"]["speed"], "slow")

    def test_tiny_machine_gets_a_flagged_small_model(self):
        r = self.rec(ram=4, accel="cpu")
        self.assertTrue(r["recommended"] is None or not r["recommended"]["for_agents"])
        self.assertTrue(r["warnings"])

    def test_models_without_tool_calling_are_never_recommended_for_agents(self):
        for ram in (8, 16, 32, 64, 128):
            r = self.rec(ram=ram)
            self.assertTrue(r["recommended"]["tools"], ram)

    def test_low_disk_excludes_big_downloads(self):
        r = self.rec(ram=32, free_disk=6)
        self.assertLessEqual(r["recommended"]["download_gb"], 4)

    def test_more_parallel_agents_need_more_memory(self):
        m = next(x for x in model_advisor.catalog() if x["tag"] == "qwen3.5:9b")
        self.assertGreater(model_advisor.need_gb(m, parallel=3), model_advisor.need_gb(m, parallel=1))

    def test_installed_unknown_model_is_listed_and_flagged(self):
        r = self.rec(ram=16, installed=["mystery:7b"])
        self.assertEqual(r["installed"][0]["tag"], "mystery:7b")
        self.assertIn("test it", r["installed"][0]["limits"])

    def test_warns_when_ollama_missing_or_stopped(self):
        self.assertTrue(any("isn't installed" in w for w in self.rec(ram=16, installed_ollama=False)["warnings"]))
        self.assertTrue(any("not running" in w for w in self.rec(ram=16, running=False)["warnings"]))

    def test_agent_model_check(self):
        sc = fake_scan(ram=16)
        self.assertIn("tool calling", model_advisor.check_for_agent("gemma3:4b", sc))
        self.assertIn("small", model_advisor.check_for_agent("qwen3.5:2b", sc))
        self.assertEqual(model_advisor.check_for_agent("qwen3.5:9b", sc), "")

    def test_catalogue_is_valid(self):
        for m in model_advisor.catalog():
            for k in ("tag", "family", "params_b", "download_gb", "context_k", "tools", "agent", "strengths", "limits", "licence"):
                self.assertIn(k, m, m.get("tag"))
            self.assertIn(m["agent"], model_advisor.AGENT_RANK)


class FakeOllama(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj):
        body = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/version":
            return self._json({"version": "0.99.0"})
        if self.path == "/api/tags":
            return self._json({"models": [{"name": "qwen3.5:4b", "size": 3.4 * 1024 ** 3,
                                            "details": {"family": "qwen35", "parameter_size": "4B", "quantization_level": "Q4_K_M"}}]})
        if self.path == "/api/ps":
            return self._json({"models": []})
        self.send_error(404)

    def do_POST(self):
        if self.path == "/api/pull":
            self.rfile.read(int(self.headers.get("Content-Length") or 0))
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson")
            self.end_headers()
            for ev in ({"status": "pulling manifest"}, {"status": "pulling abc", "total": 1000, "completed": 500},
                       {"status": "pulling abc", "total": 1000, "completed": 1000}, {"status": "verifying sha256 digest"},
                       {"status": "success"}):
                self.wfile.write((json.dumps(ev) + "\n").encode())
                self.wfile.flush()
            return
        self.send_error(404)


class ScanAndModelTests(TempData):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), FakeOllama)
        cls.url = "http://127.0.0.1:%d" % cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_scan_has_every_section(self):
        r = system_scan.scan(self.url, self.dir)
        for k in ("os", "cpu", "memory", "disk", "gpus", "acceleration", "ollama"):
            self.assertIn(k, r)
        self.assertGreater(r["memory"]["total_gb"] or 0, 0)
        self.assertIn(r["acceleration"], ("metal", "cuda", "rocm", "cpu"))

    def test_ollama_models_are_read(self):
        o = system_scan.ollama_info(self.url)
        self.assertTrue(o["running"])
        self.assertEqual(o["version"], "0.99.0")
        self.assertEqual(o["models"][0]["name"], "qwen3.5:4b")
        self.assertEqual(o["models"][0]["quantization"], "Q4_K_M")

    def test_ollama_not_running(self):
        o = system_scan.ollama_info("http://127.0.0.1:9")
        self.assertFalse(o["running"])
        self.assertTrue(o["error"])

    def test_scan_is_saved_and_reused(self):
        store.save_settings({"ollama_url": self.url})
        first = models.scan(fresh=True)
        again = models.scan(fresh=False)
        self.assertEqual(first["os"], again["os"])
        self.assertIn("saved_at", again)

    def test_download_reports_progress_and_registers_the_model(self):
        store.save_settings({"ollama_url": self.url})
        models.PULLS.clear()
        models.pull("qwen3.5:9b")
        for _ in range(50):
            if models.PULLS["qwen3.5:9b"]["status"] in ("done", "failed"):
                break
            time.sleep(0.1)
        rec = models.PULLS["qwen3.5:9b"]
        self.assertEqual(rec["status"], "done", rec)
        self.assertEqual(rec["percent"], 100)
        row = db.conn().execute("SELECT name FROM models WHERE name = 'qwen3.5:9b'").fetchone()
        self.assertIsNotNone(row)

    def test_bad_model_names_are_refused(self):
        for bad in ("", "qwen; rm -rf /", "../etc", "QWEN 3"):
            with self.assertRaises(ValueError):
                models.pull(bad)

    def test_use_requires_an_installed_model(self):
        store.save_settings({"ollama_url": self.url})
        with self.assertRaises(ValueError):
            models.use("qwen3.5:27b")
        self.assertEqual(models.use("qwen3.5:4b")["model"], "qwen3.5:4b")


if __name__ == "__main__":
    unittest.main()
