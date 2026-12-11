"""Product keys: a free trial, then the office works with a GRIT product key.

A key is a small record signed with GRIT's private key (Ed25519). The office checks it with the public key below,
offline, so keys can be made anywhere that holds the private key (for example the payment system, later) and no
server is needed to activate. The private key never ships with the app (packaging/keys/grit_keys.py makes keys).

Key contents (11 bytes, then the 64-byte signature), written in Crockford base32 as GRIT-XXXXX-XXXXX-…:
  version · edition · up to major version · issued (days since 2026-01-01) · expires (days, 0 = never) · key id
"""
import datetime
import re
import struct
import time

from core import ed25519

PUBLIC_KEY_HEX = "32247c0383a679f443c32f7b6f775a90c5055c62c23dc73ec7cd04b6688427d2"  # GRIT's public key (the matching private key is kept by GRIT)
PUBLIC_KEY = bytes.fromhex(PUBLIC_KEY_HEX) if re.fullmatch(r"[0-9a-f]{64}", PUBLIC_KEY_HEX) else b""
TRIAL_DAYS = 14
EPOCH = datetime.date(2026, 1, 1)
EDITIONS = {1: "Standard", 2: "Beta", 3: "Pro"}
ALPHA = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"  # Crockford base32: no I, L, O or U
FMT = ">BBBHH4s"  # version, edition, max major, issued, expires, key id


def b32encode(data):
    n, bits, out = 0, 0, []
    for byte in data:
        n, bits = (n << 8) | byte, bits + 8
        while bits >= 5:
            bits -= 5
            out.append(ALPHA[(n >> bits) & 31])
    if bits:
        out.append(ALPHA[(n << (5 - bits)) & 31])
    return "".join(out)


def b32decode(text):
    text = text.upper().translate(str.maketrans("OIL", "011"))
    n, bits, out = 0, 0, bytearray()
    for ch in text:
        v = ALPHA.find(ch)
        if v < 0:
            raise ValueError("That isn't a GRIT product key.")
        n, bits = (n << 5) | v, bits + 5
        if bits >= 8:
            bits -= 8
            out.append((n >> bits) & 255)
    return bytes(out)


def format_key(raw):
    body = b32encode(raw)
    return "GRIT-" + "-".join(body[i:i + 5] for i in range(0, len(body), 5))


def make_key(secret, edition=1, max_major=1, days=0, key_id=None, today=None):
    """Make a key (needs GRIT's private key). days = how long it works from today, 0 = forever."""
    import os
    today = today or datetime.date.today()
    issued = (today - EPOCH).days
    expires = issued + int(days) if days else 0
    payload = struct.pack(FMT, 1, int(edition), int(max_major), issued, expires, key_id or os.urandom(4))
    return format_key(payload + ed25519.sign(secret, payload))


def parse_key(key, public=None):
    """The key's details if GRIT signed it, else ValueError with a plain reason."""
    body = re.sub(r"[^0-9A-Za-z]", "", key or "")
    if body.upper().startswith("GRIT"):
        body = body[4:]
    raw = b32decode(body)
    size = struct.calcsize(FMT)
    if len(raw) < size + 64:
        raise ValueError("That key looks too short. Copy the whole key, from GRIT- to the end.")
    payload, sig = raw[:size], raw[size:size + 64]
    if not ed25519.verify(public or PUBLIC_KEY, payload, sig):
        raise ValueError("That key isn't valid. Check you copied all of it.")
    ver, edition, max_major, issued, expires, kid = struct.unpack(FMT, payload)
    if ver != 1:
        raise ValueError("This key is for a newer version of GRIT AI Office. Please update the app.")
    day = lambda n: (EPOCH + datetime.timedelta(days=n)).isoformat()
    return {"edition": EDITIONS.get(edition, "Standard"), "edition_id": edition, "max_major": max_major,
            "issued": day(issued), "expires": day(expires) if expires else "", "key_id": kid.hex().upper()}


def _major():
    from core import maintain
    v = maintain.version()
    m = re.match(r"(\d+)", v)
    return int(m.group(1)) if m else 0


def trial_start():
    from core import db
    start = db.get_setting("_license.trial_start")
    if not start:
        start = datetime.date.today().isoformat()
        db.set_settings({"_license.trial_start": start})
    return start


def status():
    """state: active, trial, expired (trial over) or key_expired / wrong_version (a key that no longer covers this)."""
    from core import db
    today = datetime.date.today()
    key = db.get_setting("_license.key") or ""
    info = {"state": "trial", "trial_days": TRIAL_DAYS, "name": db.get_setting("_license.name") or "",
            "email": db.get_setting("_license.email") or ""}
    if key:
        try:
            k = parse_key(key)
            info.update(k, key_hint=key[:10] + "…" + key[-5:])
            if k["expires"] and today > datetime.date.fromisoformat(k["expires"]):
                info.update(state="key_expired", message="Your %s key ended on %s." % (k["edition"], k["expires"]))
            elif _major() > k["max_major"]:
                info.update(state="wrong_version",
                            message="Your key covers versions up to %d.x. This is version %d." % (k["max_major"], _major()))
            else:
                info["state"] = "active"
                if k["expires"]:
                    info["days_left"] = (datetime.date.fromisoformat(k["expires"]) - today).days
                return info
        except ValueError as e:
            info["message"] = str(e)
    start = datetime.date.fromisoformat(trial_start())
    left = TRIAL_DAYS - (today - start).days
    info["days_left"] = max(0, left)
    if left > 0:
        info["state"] = "trial"  # no key yet, or a key that no longer covers this: the free trial still runs
    elif info["state"] == "trial":
        info["state"] = "expired"
    return info


def can_work():
    return status()["state"] in ("active", "trial")


def blocked_message():
    s = status()
    return s.get("message") or "Your free trial has ended. Add your product key in Settings › Product key to keep working."


def activate(key, name="", email=""):
    from core import db
    k = parse_key(key)  # raises ValueError with the reason
    db.set_settings({"_license.key": key.strip(), "_license.name": (name or "").strip()[:80],
                     "_license.email": (email or "").strip()[:120], "_license.activated": time.strftime("%Y-%m-%d %H:%M")})
    db.audit("owner", "license.activate", k["key_id"], k["edition"])
    trial_start()
    return status()


def deactivate():
    from core import db
    db.set_settings({"_license.key": "", "_license.activated": ""})
    db.audit("owner", "license.remove")
    return status()
