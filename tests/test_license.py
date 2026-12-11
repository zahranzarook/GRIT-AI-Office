"""Product keys: signed keys, trial, expiry and version cover."""
import datetime
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import db, ed25519, license, store  # noqa: E402

SECRET = bytes(range(32))
PUBLIC = ed25519.public_key(SECRET)


class LicenseTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="aio-lic-")
        db.close()
        db.DATA_DIR = store.DATA_DIR = self.dir
        self._pub, license.PUBLIC_KEY = license.PUBLIC_KEY, PUBLIC

    def tearDown(self):
        license.PUBLIC_KEY = self._pub
        db.close()
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_key_round_trip_and_tamper(self):
        key = license.make_key(SECRET, edition=2, max_major=1, days=90)
        self.assertTrue(key.startswith("GRIT-"))
        info = license.parse_key(key)
        self.assertEqual(info["edition"], "Beta")
        self.assertEqual(info["expires"], (datetime.date.today() + datetime.timedelta(days=90)).isoformat())
        self.assertEqual(license.parse_key(key.lower().replace("-", " "))["key_id"], info["key_id"])  # forgiving
        body = key.replace("-", "")
        bad = body[:20] + ("A" if body[20] != "A" else "B") + body[21:]
        with self.assertRaises(ValueError):
            license.parse_key(bad)
        other = license.make_key(bytes(32), edition=1)
        with self.assertRaises(ValueError):
            license.parse_key(other)  # signed by someone else
        with self.assertRaises(ValueError):
            license.parse_key("GRIT-12345")

    def test_trial_then_expired_then_active(self):
        s = license.status()
        self.assertEqual(s["state"], "trial")
        self.assertEqual(s["days_left"], license.TRIAL_DAYS)
        old = (datetime.date.today() - datetime.timedelta(days=license.TRIAL_DAYS + 1)).isoformat()
        db.set_settings({"_license.trial_start": old})
        self.assertEqual(license.status()["state"], "expired")
        self.assertFalse(license.can_work())
        with self.assertRaises(ValueError):
            license.activate("GRIT-NOPE-NOPE")
        license.activate(license.make_key(SECRET, edition=1), "Sam", "sam@example.com")
        s = license.status()
        self.assertEqual((s["state"], s["edition"], s["name"]), ("active", "Standard", "Sam"))
        self.assertTrue(license.can_work())
        self.assertNotIn("_license.key", store.settings())  # not in the settings the window sees

    def test_ended_key_and_version_cover(self):
        old = datetime.date.today() - datetime.timedelta(days=200)
        license.activate(license.make_key(SECRET, edition=2, days=30, today=old))
        db.set_settings({"_license.trial_start": old.isoformat()})
        s = license.status()
        self.assertEqual(s["state"], "key_expired")
        self.assertFalse(license.can_work())
        license.activate(license.make_key(SECRET, edition=1, max_major=0))
        orig = license._major
        license._major = lambda: 1
        try:
            self.assertEqual(license.status()["state"], "wrong_version")
        finally:
            license._major = orig


if __name__ == "__main__":
    unittest.main()
