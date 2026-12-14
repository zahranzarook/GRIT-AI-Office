"""Factory reset: what it may erase, and that the product key (or the trial dates) come back after it."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import db, factory, store  # noqa: E402


class FactoryTest(unittest.TestCase):
    def test_never_erases_personal_or_app_folders(self):
        home = os.path.expanduser("~")
        for p in (home, os.sep, os.path.join(home, "Desktop"), os.path.join(home, "Documents"), store.APP_DIR,
                  os.path.dirname(store.APP_DIR)):
            self.assertFalse(factory._safe(p), p)
        self.assertTrue(factory._safe(os.path.join(tempfile.gettempdir(), "x", "data")))

    def test_from_source_only_the_data_folder(self):
        self.assertEqual(factory.data_root(), os.path.abspath(store.DATA_DIR))
        self.assertNotEqual(factory.data_root(), os.path.abspath(store.APP_DIR))

    def test_plan(self):
        p = factory.plan()
        for k in ("data", "brands", "accounts", "files", "model", "has_key"):
            self.assertIn(k, p)

    @unittest.skipIf(not factory.__file__.endswith(".py"), "reads the source")
    def test_reset_never_touches_the_licence(self):
        import inspect
        src = inspect.getsource(factory)
        self.assertNotIn("release(", src)
        self.assertNotIn("deactivate(", src)
        self.assertNotIn("GRIT AI Office trial", src)  # the trial's copy in the password store is never deleted

    def test_every_licence_setting_is_carried(self):
        db.set_settings({"_license.key": "K-2", "_license.checked": "2026-12-14", "setup_done": True})
        got = factory._licence_settings()
        self.assertEqual(got.get("_license.key"), "K-2")
        self.assertEqual(got.get("_license.checked"), "2026-12-14")
        self.assertNotIn("setup_done", got)
        db.set_settings({"_license.key": "", "_license.checked": "", "setup_done": False})

    def test_key_comes_back_and_nothing_else(self):
        path = factory.carry_file()
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write('{"_license.key": "K-1", "_license.trial_start": "2026-12-01", "_license.problem": "p", "setup_done": true, "model": "x"}')
        factory.restore_carry()
        self.assertEqual(db.get_setting("_license.key"), "K-1")
        self.assertEqual(db.get_setting("_license.trial_start"), "2026-12-01")
        self.assertEqual(db.get_setting("_license.problem"), "p")
        self.assertFalse(db.get_setting("setup_done"))
        self.assertFalse(os.path.exists(path))
        db.set_settings({"_license.key": "", "_license.trial_start": ""})


if __name__ == "__main__":
    unittest.main()
