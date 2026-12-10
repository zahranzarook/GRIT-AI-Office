"""Folder access tests: the two modes, adding/creating/removing folders, read-only folders, path tricks,
and the checks agents go through (new hires, video folders)."""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from core import db, hire, permissions, store  # noqa: E402


class FolderTests(unittest.TestCase):
    def setUp(self):
        self.dir = os.path.realpath(tempfile.mkdtemp(prefix="aio-folders-"))
        self.home = os.path.join(self.dir, "home")
        os.makedirs(os.path.join(self.home, "Documents"))
        os.makedirs(os.path.join(self.home, "Desktop", "Clients"))
        os.makedirs(os.path.join(self.home, "Private"))
        self._env = os.environ.get("HOME")
        self._uprof = os.environ.get("USERPROFILE")
        os.environ["HOME"] = os.environ["USERPROFILE"] = self.home  # Windows reads USERPROFILE for ~
        db.close()
        db.DATA_DIR = store.DATA_DIR = os.path.join(self.dir, "data")
        self._studio = store.STUDIO_DIR
        store.STUDIO_DIR = os.path.join(self.home, "AI Office Files")

    def tearDown(self):
        db.close()
        store.STUDIO_DIR = self._studio
        if self._env is not None:
            os.environ["HOME"] = self._env
        if self._uprof is not None:
            os.environ["USERPROFILE"] = self._uprof
        shutil.rmtree(self.dir, ignore_errors=True)

    def p(self, *parts):
        return os.path.join(self.home, *parts)

    def test_default_is_chosen_folders_with_the_office_folder(self):
        self.assertEqual(permissions.mode(), "chosen")
        fl = permissions.folders()
        self.assertTrue(fl[0]["builtin"])
        self.assertTrue(permissions.allowed(self.p("AI Office Files", "Team", "Aiko", "sheet.xlsx"), write=True))
        self.assertFalse(permissions.allowed(self.p("Private", "notes.txt")))

    def test_added_folder_is_allowed_and_removable(self):
        permissions.add(self.p("Desktop", "Clients"))
        self.assertTrue(permissions.allowed(self.p("Desktop", "Clients", "a", "b.docx"), write=True))
        fid = permissions.folders()[1]["id"]
        permissions.remove(fid)
        self.assertFalse(permissions.allowed(self.p("Desktop", "Clients", "b.docx")))

    def test_read_only_folder(self):
        permissions.add(self.p("Desktop", "Clients"), access="read")
        self.assertTrue(permissions.allowed(self.p("Desktop", "Clients", "x.pdf")))
        self.assertFalse(permissions.allowed(self.p("Desktop", "Clients", "x.pdf"), write=True))

    def test_all_folders_mode(self):
        permissions.set_mode("all")
        self.assertTrue(permissions.allowed(self.p("Private", "anything.txt"), write=True))
        permissions.set_mode("chosen")
        self.assertFalse(permissions.allowed(self.p("Private", "anything.txt")))

    def test_create_makes_the_folder_in_documents_and_adds_it(self):
        fl, made = permissions.create("Invoices 2027")
        self.assertTrue(os.path.isdir(made))
        self.assertEqual(os.path.dirname(made), os.path.realpath(self.p("Documents")))
        self.assertTrue(permissions.allowed(os.path.join(made, "inv.xlsx"), write=True))

    def test_path_tricks_do_not_escape(self):
        permissions.add(self.p("Desktop", "Clients"))
        sneaky = self.p("Desktop", "Clients", "..", "..", "Private", "x.txt")
        self.assertFalse(permissions.allowed(sneaky))
        lookalike = self.p("Desktop", "Clients-old", "x.txt")  # same start, different folder
        self.assertFalse(permissions.allowed(lookalike))

    def test_symlink_out_of_a_folder_is_blocked(self):
        permissions.add(self.p("Desktop", "Clients"))
        link = self.p("Desktop", "Clients", "shortcut")
        try:
            os.symlink(self.p("Private"), link)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks not available")
        self.assertFalse(permissions.allowed(os.path.join(link, "x.txt")))

    def test_whole_home_or_root_cannot_be_added_as_a_folder(self):
        for bad in (self.home, os.sep):
            with self.assertRaises(ValueError):
                permissions.add(bad)

    def test_missing_folder_cannot_be_added(self):
        with self.assertRaises(ValueError):
            permissions.add(self.p("Nope"))

    def test_require_message_is_friendly(self):
        with self.assertRaises(PermissionError) as e:
            permissions.require(self.p("Private"), write=True)
        self.assertIn("Settings › Folders", str(e.exception))

    def test_new_hire_works_in_the_office_folder(self):
        f = hire.work_folder({"name": "Aiko"})
        self.assertTrue(f.startswith(store.STUDIO_DIR))

    def test_new_hire_with_a_folder_outside_needs_permission(self):
        bot = {"name": "Aiko", "folder": self.p("Private", "Aiko")}
        with self.assertRaises(PermissionError):
            hire.work_folder(bot)
        permissions.add(self.p("Private"))
        self.assertTrue(os.path.isdir(hire.work_folder(bot)))

    def test_agents_only_search_the_office_folders(self):
        roots = [r for r, _ in permissions.search_roots()]
        self.assertNotIn(self.p("Desktop"), roots)
        permissions.set_mode("all")
        roots = [r for r, _ in permissions.search_roots()]
        self.assertIn(self.p("Desktop"), roots)

    def test_changes_are_audited(self):
        permissions.add(self.p("Desktop", "Clients"))
        permissions.set_mode("all")
        acts = [r[0] for r in db.conn().execute("SELECT action FROM audit_log")]
        self.assertIn("folders.add", acts)
        self.assertIn("folders.mode", acts)


if __name__ == "__main__":
    unittest.main()
