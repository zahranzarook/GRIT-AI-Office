"""Standard / Custom mode, restore points, update checks and problem reports."""
import json
import os
import shutil
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from core import db, maintain, store  # noqa: E402


class MaintainTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="aio-maint-")
        db.close()
        db.DATA_DIR = store.DATA_DIR = os.path.join(self.dir, "data")
        self.official = os.path.join(self.dir, "official")
        os.makedirs(os.path.join(self.official, "core"))
        os.makedirs(os.path.join(self.official, "packaging"))
        os.makedirs(os.path.join(self.official, "video-engine"))
        for rel, text in (("app.py", "print('official')\n"), ("core/x.py", "A = 1\n"), ("CLAUDE.md", "# notes\n"),
                          ("video-engine/big.txt", "engine"), ("packaging/version.json", json.dumps({"version": "1.2.0", "support_email": "help@example.com"}))):
            with open(os.path.join(self.official, rel), "w") as f:
                f.write(text)
        maintain.use_home(os.path.join(self.dir, "home"), self.official)
        maintain.UPDATE.update(checked=0, latest=None, error="")

    def tearDown(self):
        db.close()
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_custom_copy_guides_and_back_to_standard(self):
        self.assertEqual(maintain.status()["mode"], "standard")
        st = maintain.go_custom()
        self.assertEqual(st["mode"], "custom")
        self.assertTrue(os.path.isfile(os.path.join(maintain.CUSTOM, "core", "x.py")))
        self.assertFalse(os.path.exists(os.path.join(maintain.CUSTOM, "video-engine")))
        for g in ("CLAUDE.md", "AGENTS.md", "GEMINI.md"):
            self.assertIn("Custom mode", open(os.path.join(maintain.CUSTOM, g)).read())
        self.assertEqual(len(st["snapshots"]), 1)
        with open(os.path.join(maintain.CUSTOM, "core", "x.py"), "w") as f:
            f.write("A = 2\n")
        back = maintain.go_standard()
        self.assertEqual(back["mode"], "standard")
        self.assertFalse(os.path.exists(maintain.CUSTOM))
        self.assertEqual(open(os.path.join(back["backup"], "core", "x.py")).read(), "A = 2\n")  # kept, never deleted

    def test_custom_mode_on_a_compiled_install_fetches_the_code(self):
        import zipfile
        from core import license
        os.remove(os.path.join(self.official, "app.py"))
        os.remove(os.path.join(self.official, "core", "x.py"))
        for rel in ("app.cpython-312-darwin.so", "core/x.cpython-312-darwin.so", "core/license.cpython-312-darwin.so"):
            with open(os.path.join(self.official, rel), "wb") as f:
                f.write(b"\x00machine code")
        self.assertTrue(maintain.compiled(self.official))

        def fake_source(dest):
            with zipfile.ZipFile(dest, "w") as z:
                z.writestr("app.py", "print('readable')\n")
                z.writestr("core/x.py", "A = 1\n")
                z.writestr("../evil.py", "no")
            return dest
        real = license.developer_source
        license.developer_source = fake_source
        try:
            maintain.go_custom()
        finally:
            license.developer_source = real
        c = maintain.CUSTOM
        self.assertEqual(open(os.path.join(c, "core", "x.py")).read(), "A = 1\n")
        self.assertFalse(os.path.exists(os.path.join(c, "core", "x.cpython-312-darwin.so")))  # the readable copy wins
        self.assertFalse(os.path.exists(os.path.join(c, "app.cpython-312-darwin.so")))
        self.assertTrue(os.path.exists(os.path.join(c, "core", "license.cpython-312-darwin.so")))  # keys stay machine code
        self.assertFalse(os.path.exists(os.path.join(self.dir, "home", "evil.py")))
        self.assertEqual(maintain.status()["mode"], "custom")

    def test_custom_mode_on_a_compiled_install_without_the_code_stays_standard(self):
        from core import license
        os.remove(os.path.join(self.official, "app.py"))
        with open(os.path.join(self.official, "app.cpython-312-darwin.so"), "wb") as f:
            f.write(b"\x00")

        def refused(dest):
            raise ValueError("Developer mode comes with the GRIT AI Office Developer licence.")
        real = license.developer_source
        license.developer_source = refused
        try:
            with self.assertRaises(ValueError):
                maintain.go_custom()
        finally:
            license.developer_source = real
        self.assertEqual(maintain.status()["mode"], "standard")
        self.assertFalse(os.path.exists(maintain.CUSTOM))
        self.assertFalse(os.path.exists(maintain.CUSTOM + ".new"))

    def test_restore_point_undoes_a_change(self):
        maintain.go_custom()
        sid = maintain.status()["snapshots"][0]["id"]
        with open(os.path.join(maintain.CUSTOM, "core", "x.py"), "w") as f:
            f.write("broken(\n")
        time.sleep(1.1)  # restore points are named by the second
        maintain.restore(sid)
        self.assertEqual(open(os.path.join(maintain.CUSTOM, "core", "x.py")).read(), "A = 1\n")
        self.assertGreaterEqual(len(maintain.snapshots()), 2)  # the broken state was kept too
        with self.assertRaises(ValueError):
            maintain.restore("../../etc")

    def test_update_check_reads_latest_json(self):
        latest = os.path.join(self.dir, "latest.json")
        with open(latest, "w") as f:
            json.dump({"version": "1.3.0", "notes": "Faster videos",
                       "downloads": {"mac_arm64": "https://x/a.dmg", "mac_x86_64": "https://x/b.dmg", "windows": "https://x/c.exe"}}, f)
        import pathlib
        os.environ["AI_OFFICE_UPDATE_URL"] = pathlib.Path(latest).as_uri()
        try:
            maintain.check_updates(force=True)
        finally:
            del os.environ["AI_OFFICE_UPDATE_URL"]
        u = maintain.status()["update"]
        self.assertTrue(u["available"])
        self.assertEqual(u["version"], "1.3.0")
        self.assertTrue(maintain.vtuple("0.10.0") > maintain.vtuple("0.9.9"))

    def test_report_hides_secrets(self):
        maintain.log("calling with key AIzaSyA1234567890abcdefghijklmnopqrstu and gsk_abcdefghijklmnopqrstuvwxyz12 from a@b.com")
        d = maintain.report_details()
        self.assertIn("1.2.0", d)
        self.assertNotIn("AIzaSy", d)
        self.assertNotIn("gsk_", d)
        self.assertNotIn("a@b.com", d)
        with self.assertRaises(ValueError):
            maintain.save_report("")


class LauncherTests(unittest.TestCase):
    def test_custom_code_only_when_mode_is_custom(self):
        sys.path.insert(0, os.path.join(ROOT, "packaging"))
        import launcher
        d = tempfile.mkdtemp(prefix="aio-launch-")
        try:
            launcher.data_dir = lambda: d
            self.assertIsNone(launcher.custom_code())
            os.makedirs(os.path.join(d, "custom-code"))
            open(os.path.join(d, "custom-code", "app.py"), "w").close()
            json.dump({"mode": "custom"}, open(os.path.join(d, "mode.json"), "w"))
            self.assertEqual(launcher.custom_code(), os.path.join(d, "custom-code"))
            launcher.mark_failed("test")
            self.assertIn("test", json.load(open(os.path.join(d, "mode.json")))["failed"])
        finally:
            shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
