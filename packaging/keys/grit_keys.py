"""Make GRIT AI Office product keys.

  python3 grit_keys.py new                         make GRIT's signing key (once; keep it private and backed up)
  python3 grit_keys.py make                        one Standard key (works forever, versions up to 1.x)
  python3 grit_keys.py make --edition beta --days 90 --count 20 --note "beta testers"
  python3 grit_keys.py make --edition developer    one Developer key (developer mode included)
  python3 grit_keys.py check GRIT-XXXXX-…          show what a key is

The signing key file (signing-key.json) is the master key: anyone who has it can make keys. Never send it to anyone,
never put it in a repo or a chat. Every key made is also written to issued-keys.csv next to it.
The payment system (later) uses the same make_key() with the same signing key.
"""
import argparse
import csv
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for root in (HERE, os.path.dirname(os.path.dirname(HERE))):  # next to this file, or the app's folder
    if os.path.isfile(os.path.join(root, "core", "license.py")):
        sys.path.insert(0, root)
        break
from core import ed25519, license  # noqa: E402

EDITIONS = {"standard": 1, "beta": 2, "developer": 3, "pro": 3}  # "pro" = the old name of developer


def load_secret(path):
    with open(path, encoding="utf-8") as f:
        return bytes.fromhex(json.load(f)["private_key"])


def main():
    ap = argparse.ArgumentParser(description="GRIT AI Office product keys")
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new", help="make the signing key (once)")
    n.add_argument("--out", default=os.path.join(HERE, "signing-key.json"))
    m = sub.add_parser("make", help="make product keys")
    m.add_argument("--key", default=os.path.join(HERE, "signing-key.json"), help="the signing key file")
    m.add_argument("--edition", choices=sorted(EDITIONS), default="standard")
    m.add_argument("--days", type=int, default=0, help="how long the key works from today (0 = forever)")
    m.add_argument("--max-major", type=int, default=1, help="works with versions up to this major number")
    m.add_argument("--count", type=int, default=1)
    m.add_argument("--note", default="", help="who it is for (kept in issued-keys.csv only)")
    c = sub.add_parser("check", help="show what a key is")
    c.add_argument("product_key")
    c.add_argument("--key", default=os.path.join(HERE, "signing-key.json"))
    a = ap.parse_args()

    if a.cmd == "new":
        if os.path.exists(a.out):
            sys.exit("%s already exists. Keep using it: a new signing key would make every key sold so far stop "
                     "matching new versions of the app." % a.out)
        secret = os.urandom(32)
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump({"private_key": secret.hex(), "public_key": ed25519.public_key(secret).hex(),
                       "created": datetime.date.today().isoformat(),
                       "note": "GRIT AI Office signing key. PRIVATE: anyone with this file can make product keys."}, f, indent=1)
        try:
            os.chmod(a.out, 0o600)
        except OSError:
            pass
        print("Signing key saved: %s" % a.out)
        print("Public key (goes into the app): %s" % ed25519.public_key(secret).hex())
        return

    if a.cmd == "check":
        public = None
        if os.path.exists(a.key):
            with open(a.key, encoding="utf-8") as f:
                public = bytes.fromhex(json.load(f)["public_key"])
        try:
            print(json.dumps(license.parse_key(a.product_key, public), indent=1))
        except ValueError as e:
            sys.exit(str(e))
        return

    secret = load_secret(a.key)
    log = os.path.join(os.path.dirname(os.path.abspath(a.key)), "issued-keys.csv")
    new_file = not os.path.exists(log)
    with open(log, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["made", "edition", "works until", "versions up to", "key id", "note", "product key"])
        for _ in range(max(1, a.count)):
            key = license.make_key(secret, EDITIONS[a.edition], a.max_major, a.days)
            info = license.parse_key(key, ed25519.public_key(secret))
            w.writerow([datetime.date.today().isoformat(), info["edition"], info["expires"] or "forever",
                        "%d.x" % info["max_major"], info["key_id"], a.note, key])
            print(key)
    print("Saved to %s" % log, file=sys.stderr)


if __name__ == "__main__":
    main()
