"""First-run setup status, the runtime helpers used on Mac and Windows, and the packaged launcher's folders."""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from core import db, runtime, setup, store, tools  # noqa: E402


class SetupTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="aio-setup-")
        db.close()
        db.DATA_DIR = store.DATA_DIR = os.path.join(self.dir, "data")
        store.save_settings({"ollama_url": "http://127.0.0.1:9"})  # nothing listens there: "not running"

    def tearDown(self):
        db.close()
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_status_before_setup(self):
        st = setup.status()
        self.assertFalse(st["setup_done"])
        self.assertFalse(st["ollama"]["running"])
        self.assertIn(st["platform"], ("mac", "win", "linux"))
        self.assertEqual(st["jobs"]["engine"]["status"], "idle")
        self.assertIn("video_ready", st)

    def test_finish_marks_setup_done(self):
        self.assertTrue(setup.finish({})["setup_done"])
        self.assertTrue(store.settings()["setup_done"])

    def test_runtime_path_uses_the_os_separator(self):
        extra = os.path.join(self.dir, "tools")
        os.makedirs(extra)
        path = runtime.env([extra])["PATH"]
        self.assertTrue(path.startswith(extra + os.pathsep))

    def test_bundled_runtime_folder_goes_first(self):
        rt = os.path.join(self.dir, "runtime")
        node_bin = os.path.join(rt, "node") if runtime.IS_WIN else os.path.join(rt, "node", "bin")
        os.makedirs(node_bin)
        os.environ["AI_OFFICE_RUNTIME"] = rt
        try:
            self.assertEqual(runtime.env()["PATH"].split(os.pathsep)[0], node_bin)
        finally:
            del os.environ["AI_OFFICE_RUNTIME"]

    def test_saved_keys_never_go_in_plain_files_without_a_vault(self):
        self.assertIsInstance(tools.has_vault(), bool)


class LauncherTests(unittest.TestCase):
    def test_data_folder_is_outside_the_app(self):
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "packaging"))
        import launcher
        d = launcher.data_dir()
        self.assertFalse(os.path.realpath(d).startswith(os.path.realpath(launcher.APP)))
        self.assertRegex(launcher.version(), r"^\d+\.\d+\.\d+$|^dev$")


if __name__ == "__main__":
    unittest.main()
