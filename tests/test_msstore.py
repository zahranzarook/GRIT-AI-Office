"""The Microsoft Store version: no self-update, no Developer mode, no add-on installs, and its package files."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "packaging", "windows", "msix"))

from core import db, maintain, runtime, setup, store  # noqa: E402
import make_msix  # noqa: E402


class StoreVersion:
    """Pretend this copy is (or isn't) the Microsoft Store version."""
    def __init__(self, on):
        self.on = on

    def __enter__(self):
        self.before = dict(runtime._STORE)
        runtime._STORE["ms"] = self.on

    def __exit__(self, *exc):
        runtime._STORE.clear()
        runtime._STORE.update(self.before)


class DetectTests(unittest.TestCase):
    def tearDown(self):
        runtime._STORE.clear()

    def test_the_download_is_not_the_store_version(self):
        runtime._STORE.clear()
        self.assertFalse(runtime.ms_store())  # the repo's version.json has no "channel"

    def test_the_channel_flag_marks_the_store_version(self):
        d = tempfile.mkdtemp(prefix="aio-ms-")
        try:
            os.makedirs(os.path.join(d, "packaging"))
            with open(os.path.join(d, "packaging", "version.json"), "w") as f:
                json.dump({"version": "1.0.0", "channel": "msstore"}, f)
            runtime._STORE.clear()
            with mock.patch.object(runtime, "APP_DIR", d):
                self.assertTrue(runtime.ms_store())
        finally:
            shutil.rmtree(d, ignore_errors=True)


class StoreBehaviourTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="aio-ms-")
        db.close()
        db.DATA_DIR = store.DATA_DIR = os.path.join(self.dir, "data")
        official = os.path.join(self.dir, "official")
        os.makedirs(os.path.join(official, "core"))
        os.makedirs(os.path.join(official, "packaging"))
        with open(os.path.join(official, "app.py"), "w") as f:
            f.write("print('official')\n")
        with open(os.path.join(official, "packaging", "version.json"), "w") as f:
            json.dump({"version": "1.2.0", "update_url": "https://example.invalid/latest.json"}, f)
        maintain.use_home(os.path.join(self.dir, "home"), official)
        maintain.UPDATE.update(checked=0, latest=None, error="")

    def tearDown(self):
        db.close()
        runtime._STORE.clear()
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_no_developer_mode_in_the_store_version(self):
        with StoreVersion(True):
            with self.assertRaises(PermissionError) as e:
                maintain.go_custom()
            self.assertIn("grittech.io", str(e.exception))
            self.assertTrue(maintain.status()["ms_store"])
        self.assertFalse(os.path.exists(maintain.CUSTOM))

    def test_the_store_version_never_checks_or_installs_updates(self):
        with StoreVersion(True), mock.patch("urllib.request.urlopen") as get:
            up = maintain.check_updates(force=True)
            get.assert_not_called()
            self.assertIsNone(up["latest"])
            self.assertEqual(up["error"], "")
            self.assertFalse(maintain.can_install())

    def test_the_store_version_sends_the_owner_to_ollamas_page(self):
        with StoreVersion(True), mock.patch.object(setup, "platform_name", return_value="win"), \
                mock.patch.object(setup.system_scan, "ollama_info", return_value={"running": False}), \
                mock.patch.dict(os.environ, {"LOCALAPPDATA": self.dir}), \
                mock.patch("webbrowser.open") as browser, mock.patch("subprocess.run") as run:
            with self.assertRaises(RuntimeError) as e:
                setup._install_engine()
            browser.assert_called_once_with(setup.OLLAMA_PAGE)
            run.assert_not_called()  # never runs Ollama's installer itself
            self.assertIn("Check again", str(e.exception))


class PackageTests(unittest.TestCase):
    def test_store_version_numbers(self):
        self.assertEqual(make_msix.store_version("0.10.5"), "0.10.5.0")
        self.assertEqual(make_msix.store_version("2"), "2.0.0.0")
        for bad in ("1.2.3.4", "1.x", "", "70000.0.0"):
            with self.assertRaises(ValueError):
                make_msix.store_version(bad)

    def test_identity_from_partner_center_settings(self):
        env = {"MSIX_NAME": "12345GRIT.GRITAIOffice", "MSIX_PUBLISHER": "CN=ABC-123", "MSIX_PUBLISHER_NAME": "GRIT & Co"}
        self.assertEqual(make_msix.identity(env), ("12345GRIT.GRITAIOffice", "CN=ABC-123", "GRIT & Co", False))
        self.assertTrue(make_msix.identity({})[3])  # test values when they aren't set
        with self.assertRaises(ValueError):
            make_msix.identity(dict(env, MSIX_PUBLISHER="ABC-123"))
        with self.assertRaises(ValueError):
            make_msix.identity(dict(env, MSIX_NAME="bad name!"))

    def test_package_folder(self):
        import xml.dom.minidom
        stage = tempfile.mkdtemp(prefix="aio-msix-")
        try:
            os.makedirs(os.path.join(stage, "app", "packaging"))
            unused = os.path.join(stage, make_msix.UNUSED[0])
            os.makedirs(unused)
            with open(os.path.join(unused, "[Content_Types].xml"), "w") as f:
                f.write("<Types/>")
            with open(os.path.join(os.path.dirname(unused), "default.docx"), "wb") as f:
                f.write(b"PK")
            shutil.copyfile(os.path.join(ROOT, "packaging", "version.json"), os.path.join(stage, "app", "packaging", "version.json"))
            env = {"MSIX_NAME": "12345GRIT.GRITAIOffice", "MSIX_PUBLISHER": "CN=ABC-123", "MSIX_PUBLISHER_NAME": "GRIT & Co"}
            self.assertFalse(make_msix.prepare(stage, "0.10.5", env))
            doc = xml.dom.minidom.parse(os.path.join(stage, "AppxManifest.xml"))
            ident = doc.getElementsByTagName("Identity")[0]
            self.assertEqual(ident.getAttribute("Version"), "0.10.5.0")
            self.assertEqual(ident.getAttribute("Publisher"), "CN=ABC-123")
            self.assertEqual(doc.getElementsByTagName("PublisherDisplayName")[0].firstChild.data, "GRIT & Co")
            appx = doc.getElementsByTagName("Application")[0]
            self.assertEqual(appx.getAttribute("Executable"), "python\\pythonw.exe")
            self.assertTrue(os.path.isfile(os.path.join(stage, "python", "Lib", "site-packages", "grit_office_start.py")))
            with open(os.path.join(stage, "app", "packaging", "version.json")) as f:
                self.assertEqual(json.load(f)["channel"], "msstore")
            self.assertFalse(os.path.exists(unused))  # MakeAppx refuses its "[Content_Types].xml"
            self.assertTrue(os.path.isfile(os.path.join(os.path.dirname(unused), "default.docx")))
            with open(os.path.join(stage, "app", "x[1].txt"), "w") as f:
                f.write("x")
            with self.assertRaises(ValueError):
                make_msix.drop_unpackable(stage)
        finally:
            shutil.rmtree(stage, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
