import os, tempfile, unittest
from core import store, db


class FilesDirTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.old = store.STUDIO_DIR
        self.saved = db.all_settings().get("files_dir", "")

    def tearDown(self):
        db.set_settings({"files_dir": self.saved})
        store._apply_files_dir(self.saved)
        store.STUDIO_DIR = self.old

    def test_change_and_reset(self):
        work = os.path.join(self.tmp, "Work")
        os.makedirs(work)
        self.assertEqual(store.set_files_dir(work), os.path.realpath(work))
        self.assertEqual(store.STUDIO_DIR, os.path.realpath(work))
        store.settings()  # stays applied
        self.assertEqual(store.STUDIO_DIR, os.path.realpath(work))
        store.set_files_dir("")
        self.assertEqual(store.STUDIO_DIR, store.DEFAULT_STUDIO_DIR)

    def test_refuses_bad_folders(self):
        for bad in (os.path.join(self.tmp, "missing"), os.path.expanduser("~"), os.sep, store.APP_DIR):
            with self.assertRaises(ValueError):
                store.set_files_dir(bad)

    def test_chosen_folder_gone_falls_back(self):
        work = os.path.join(self.tmp, "Gone")
        os.makedirs(work)
        store.set_files_dir(work)
        os.rmdir(work)
        store.settings()
        self.assertEqual(store.STUDIO_DIR, store.DEFAULT_STUDIO_DIR)


if __name__ == "__main__":
    unittest.main()
