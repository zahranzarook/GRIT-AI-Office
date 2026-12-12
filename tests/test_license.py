"""Product keys: signed keys, trial, online activation (one key, one computer), offline period, developer mode."""
import base64
import datetime
import json
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import db, ed25519, license, store  # noqa: E402

SECRET = bytes(range(32))
PUBLIC = ed25519.public_key(SECRET)


class FakeServer:
    """Stands in for pay.grittech.io/licence/*: one key, one computer."""
    def __init__(self):
        self.bound, self.revoked, self.offline = {}, set(), False
        self.trial_devices, self.trial_start = {}, {}  # one free trial per computer; when each trial key began

    def token(self, key_id, device, days=30, issued=None, trial=None):
        now = issued or datetime.datetime.utcnow()
        extra = {"e": "Trial", "t": trial, "n": 7} if trial else {}
        body = json.dumps(dict({"v": 1, "k": key_id, "d": device, "i": now.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
                                "u": (now + datetime.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%S.000Z")}, **extra)).encode()
        b = lambda x: base64.urlsafe_b64encode(x).decode().rstrip("=")
        return b(body) + "." + b(ed25519.sign(SECRET, body))

    def __call__(self, path, body):
        if self.offline:
            raise license.Offline("no network")
        k = license.parse_key(body["key"], PUBLIC)["key_id"]
        dev = body["device"]["id"]
        if k in self.revoked:
            return 403, {"error": "This key has been switched off.", "code": "revoked"}
        if path == "/licence/release":
            if self.bound.get(k) == dev:
                del self.bound[k]
            return 200, {"ok": True}
        if path == "/licence/check" and self.bound.get(k) != dev:
            return 409, {"error": "This key isn't active on this computer any more.", "code": "moved"}
        if self.bound.get(k, dev) != dev:
            return 409, {"error": "This key is already in use on another computer.", "code": "in_use"}
        if license.parse_key(body["key"], PUBLIC)["edition"] == "Trial":
            if self.trial_devices.get(dev, k) != k:
                return 403, {"error": "This computer has already had its free trial. Buy a product key to keep using GRIT AI Office.", "code": "trial_used"}
            self.trial_devices[dev] = k
            self.trial_start.setdefault(k, datetime.date.today().isoformat())
            self.bound[k] = dev
            return 200, {"ok": True, "activation": self.token(k, dev, days=8, trial=self.trial_start[k])}
        self.bound[k] = dev
        return 200, {"ok": True, "activation": self.token(k, dev)}


class LicenseTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="aio-lic-")
        db.close()
        db.DATA_DIR = store.DATA_DIR = self.dir
        self._pub, license.PUBLIC_KEY = license.PUBLIC_KEY, PUBLIC
        self._post, self.server = license._post, FakeServer()
        license._post = self.server
        license._DEVICE.clear()
        license._DEVICE["id"] = "a" * 32
        license._trial_cache.clear()
        self._vault, self.vault = license._vault, {}
        license._vault = lambda v=None: self.vault.__setitem__("d", v) or v if v else self.vault.get("d", "")

    def tearDown(self):
        license.PUBLIC_KEY, license._post = self._pub, self._post
        license._vault = self._vault
        license._trial_cache.clear()
        license._DEVICE.clear()
        db.close()
        shutil.rmtree(self.dir, ignore_errors=True)

    def end_trial(self):
        old = (datetime.date.today() - datetime.timedelta(days=license.TRIAL_DAYS + 1)).isoformat()
        db.set_settings({"_license.trial_start": old})
        license._trial_cache.clear()
        self.vault.clear()

    def test_trial_survives_reset_and_clock(self):
        license.activate(self.trial_key())
        self.end_trial()
        self.assertEqual(license.status()["state"], "expired")
        db.set_settings({"_license.trial_start": ""})  # the office's data wiped: the computer's own copy still counts
        license._trial_cache.clear()
        self.assertEqual(license.status()["state"], "expired")
        future = (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
        db.set_settings({"_license.last_seen": future, "_license.trial_start": datetime.date.today().isoformat()})
        self.vault.clear(); license._trial_cache.clear()
        self.assertEqual(license.status()["days_left"], license.TRIAL_DAYS - 3)  # the clock turned back: no extra days

    def test_key_round_trip_and_tamper(self):
        key = license.make_key(SECRET, edition=2, max_major=1, days=90)
        info = license.parse_key(key)
        self.assertEqual(info["edition"], "Beta")
        self.assertEqual(license.parse_key(key.lower().replace("-", " "))["key_id"], info["key_id"])
        body = key.replace("-", "")
        with self.assertRaises(ValueError):
            license.parse_key(body[:20] + ("A" if body[20] != "A" else "B") + body[21:])
        with self.assertRaises(ValueError):
            license.parse_key(license.make_key(bytes(32), edition=1))  # signed by someone else

    def trial_key(self):
        return license.make_key(SECRET, edition=4)

    def test_first_launch_needs_trial_key(self):
        s = license.status()
        self.assertEqual(s["state"], "no_key")
        self.assertFalse(license.can_work())
        self.assertIn("account/?tab=downloads", s["find_url"])
        s = license.activate(self.trial_key())
        self.assertEqual((s["state"], s["edition"], s["days_left"]), ("trial", "Trial", 7))
        self.assertTrue(license.can_work())
        self.assertFalse(license.developer_allowed())
        self.server.offline = True  # a trial needs no internet after activating
        self.assertEqual(license.refresh(force=True)["state"], "trial")

    def test_guard_stops_every_way_in(self):
        from core import agent, llm, video
        license._AT["t"] = 0.0
        for call in (lambda: llm.chat([{"role": "user", "content": "hi"}]), lambda: agent.run_bot({"tool": "chat"}, "", None),
                     lambda: video.make_episode("x")):
            with self.assertRaises(PermissionError) as e:
                call()
            self.assertIn("free trial key", str(e.exception))
        license.activate(self.trial_key())
        license.guard()  # allowed now

    def test_offer_shows_price_only_when_selling(self):
        import io, urllib.request
        real = urllib.request.urlopen
        answers = [b'{"price": 49, "selling": true}', b'{"price": 49, "selling": false}',
                   b'{"price": 39.99, "selling": true, "developer": {"price": 149.99, "selling": true}}']
        urllib.request.urlopen = lambda req, timeout=5: io.BytesIO(answers.pop(0))
        try:
            license._OFFER.update(t=0.0, v=None)
            self.assertEqual(license.offer(), {"price": 49, "selling": True})
            license._OFFER.update(t=0.0, v=None)
            self.assertEqual(license.offer(), {})
            license._OFFER.update(t=0.0, v=None)
            self.assertEqual(license.offer(), {"price": 39.99, "selling": True, "dev_price": 149.99})
            urllib.request.urlopen = lambda req, timeout=5: (_ for _ in ()).throw(OSError("offline"))
            license._OFFER.update(t=0.0, v=None)
            self.assertEqual(license.offer(), {})  # offline: no price, no error
        finally:
            urllib.request.urlopen = real
            license._OFFER.update(t=0.0, v=None)

    def test_one_trial_per_computer(self):
        license.activate(self.trial_key())
        db.set_settings({"_license.key": "", "_license.activation": ""})  # someone wipes the key and tries a new account's
        with self.assertRaises(ValueError) as e:
            license.activate(self.trial_key())
        self.assertIn("already had its free trial", str(e.exception))
        self.assertEqual(license.status()["state"], "no_key")

    def test_trial_ends_after_7_days_even_reinstalled(self):
        key = self.trial_key()
        license.activate(key)
        kid = license.parse_key(key)["key_id"]
        self.server.trial_start[kid] = (datetime.date.today() - datetime.timedelta(days=8)).isoformat()
        db.close(); shutil.rmtree(self.dir, ignore_errors=True); os.makedirs(self.dir)  # the office's data deleted
        license._trial_cache.clear(); self.vault.clear()
        license.activate(key)  # the server still knows when this trial began
        s = license.status()
        self.assertEqual(s["state"], "expired")
        self.assertFalse(license.can_work())
        license.activate(license.make_key(SECRET, edition=1))  # buying a key: back to work
        self.assertEqual(license.status()["state"], "active")

    def test_trial_lock_and_activation(self):
        license.activate(self.trial_key())
        self.assertEqual(license.status()["state"], "trial")
        self.assertEqual(license.TRIAL_DAYS, 7)
        self.end_trial()
        self.assertEqual(license.status()["state"], "expired")
        self.assertFalse(license.can_work())
        license.activate(license.make_key(SECRET, edition=1), "Sam", "sam@example.com")
        s = license.status()
        self.assertEqual((s["state"], s["edition"], s["name"]), ("active", "Standard", "Sam"))
        self.assertFalse(license.developer_allowed())  # Standard runs the office, not developer mode
        self.assertNotIn("_license.key", store.settings())

    def test_one_key_one_computer_and_release(self):
        key = license.make_key(SECRET, edition=1)
        license.activate(key)
        license._DEVICE["id"] = "b" * 32  # another computer
        with self.assertRaises(ValueError) as e:
            license.activate(key)
        self.assertIn("another computer", str(e.exception))
        license._DEVICE["id"] = "a" * 32
        license.release()
        self.assertEqual(license.status()["state"], "no_key")
        license._DEVICE["id"] = "b" * 32
        self.assertEqual(license.activate(key)["state"], "active")

    def test_copied_activation_doesnt_work_on_another_computer(self):
        license.activate(license.make_key(SECRET, edition=1))
        self.end_trial()
        license._DEVICE["id"] = "c" * 32  # the data folder copied to another computer
        self.assertEqual(license.status()["state"], "not_active")
        self.assertFalse(license.can_work())

    def test_offline_then_needs_check_and_switched_off(self):
        key = license.make_key(SECRET, edition=1)
        license.activate(key)
        self.end_trial()
        self.server.offline = True
        with self.assertRaises(ValueError):
            license.activate(key)  # activating needs the internet
        self.assertEqual(license.refresh(force=True)["state"], "active")  # offline: keeps working
        kid = license.parse_key(key)["key_id"]
        old = datetime.datetime.utcnow() - datetime.timedelta(days=40)
        db.set_settings({"_license.activation": self.server.token(kid, "a" * 32, issued=old)})
        self.assertEqual(license.status()["state"], "needs_check")
        self.server.offline = False
        self.assertEqual(license.refresh(force=True)["state"], "active")
        self.server.revoked.add(kid)
        s = license.refresh(force=True)
        self.assertEqual(s["state"], "not_active")
        self.assertIn("switched off", s["message"])

    def test_beta_and_trial_keep_developer_mode_locked(self):
        license.activate(self.trial_key())
        self.assertFalse(license.developer_allowed())  # trial
        license.activate(license.make_key(SECRET, edition=2, days=90))
        self.assertEqual(license.status()["state"], "active")
        self.assertFalse(license.developer_allowed())  # beta key

    def test_only_developer_key_unlocks_developer_mode(self):
        license.activate(license.make_key(SECRET, edition=1))
        self.assertFalse(license.developer_allowed())  # Standard ($39.99)
        license.activate(license.make_key(SECRET, edition=5))
        s = license.status()
        self.assertEqual((s["state"], s["edition"]), ("active", "Developer"))
        self.assertTrue(license.developer_allowed())  # Developer ($149.99)

    def test_ended_key_and_version_cover(self):
        old = datetime.date.today() - datetime.timedelta(days=200)
        license.activate(license.make_key(SECRET, edition=2, days=300, today=old))
        db.set_settings({"_license.key": license.make_key(SECRET, edition=2, days=30, today=old)})
        self.end_trial()
        self.assertEqual(license.status()["state"], "key_expired")
        orig = license._major
        license._major = lambda: 5
        try:
            license.activate(license.make_key(SECRET, edition=1, max_major=1))
        except ValueError:
            pass
        try:
            self.assertEqual(license.status()["state"], "wrong_version")
        finally:
            license._major = orig


if __name__ == "__main__":
    unittest.main()
