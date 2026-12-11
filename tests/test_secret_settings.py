"""Stock-photo keys go to the password store, never the database, and the window only sees a mask."""
import os
import tempfile
import unittest

os.environ.setdefault("AI_OFFICE_DATA", tempfile.mkdtemp())

from core import db, store, tools  # noqa: E402


class SecretSettingsTest(unittest.TestCase):
    def setUp(self):
        self.vault = {}
        self.saved = (tools.has_vault, tools.keychain_get, tools.keychain_set, tools.keychain_delete)
        tools.has_vault = lambda: True
        tools.keychain_get = lambda u, s="": self.vault.get(u, "")
        tools.keychain_set = lambda u, p, s="": self.vault.__setitem__(u, p)
        tools.keychain_delete = lambda u, s="": self.vault.pop(u, None)
        store._secret_cache.clear()

    def tearDown(self):
        tools.has_vault, tools.keychain_get, tools.keychain_set, tools.keychain_delete = self.saved
        store._secret_cache.clear()

    def test_key_goes_to_vault(self):
        store.save_settings({"unsplash_key": "abc123", "office_name": "X"})
        self.assertEqual(self.vault["unsplash_key"], "abc123")
        self.assertEqual(db.all_settings().get("unsplash_key", ""), "")
        self.assertEqual(store.settings()["unsplash_key"], "abc123")
        self.assertEqual(store.public_settings()["unsplash_key"], store.SECRET_MASK)
        store.save_settings({"unsplash_key": store.SECRET_MASK})  # saving the form again keeps it
        self.assertEqual(self.vault["unsplash_key"], "abc123")
        store.save_settings({"unsplash_key": ""})
        self.assertNotIn("unsplash_key", self.vault)

    def test_old_database_copy_moves(self):
        db.set_settings({"pixabay_key": "old"})
        self.assertEqual(store.settings()["pixabay_key"], "old")
        self.assertEqual(db.all_settings().get("pixabay_key"), "")
        self.assertEqual(self.vault["pixabay_key"], "old")


if __name__ == "__main__":
    unittest.main()
