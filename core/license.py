"""Product keys: a free trial key, then the office works with a GRIT product key.

Free trial: the office asks for the free trial key from the owner's GRIT account (grittech.io › My Downloads) on first
launch and activates it online once. GRIT's server allows one free trial per computer (it only ever sees an anonymous
hash of this computer's hardware id) and says when the 7 days began; after that the office needs no internet. The start
day is also kept in the computer's password store, and turning the clock back doesn't add days.

A key is a small record signed with GRIT's private key (Ed25519); the office checks the signature with the public key
below. The private key never ships with the app (GRIT's payment server and packaging/keys/grit_keys.py make keys).

One key = one computer. Activating asks GRIT's server (pay.grittech.io/licence/…) once: the first computer gets the
key, another computer is refused until the key is released. The server answers with a signed activation for this
computer that works offline for 30 days; the office renews it in the background every few days when it's online.

Key contents (11 bytes, then the 64-byte signature), written in Crockford base32 as GRIT-XXXXX-XXXXX-…:
  version · edition · up to major version · issued (days since 2026-01-01) · expires (days, 0 = never) · key id

Two paid licences, both one payment: Standard (the whole office) and Developer (the same, plus developer mode: the
owner's own AI agent may change the code). Edition 3 was called Pro before Developer existed; the same keys count as
Developer. Developer mode works only with a Developer key, never with Standard, Beta or Trial keys.
"""
import base64
import datetime
import hashlib
import json
import os
import platform
import re
import socket
import struct
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request

from core import ed25519

PUBLIC_KEY_HEX = "32247c0383a679f443c32f7b6f775a90c5055c62c23dc73ec7cd04b6688427d2"  # GRIT's public key (the matching private key is kept by GRIT)
PUBLIC_KEY = bytes.fromhex(PUBLIC_KEY_HEX) if re.fullmatch(r"[0-9a-f]{64}", PUBLIC_KEY_HEX) else b""
TRIAL_DAYS = 7
EPOCH = datetime.date(2026, 1, 1)
EDITIONS = {1: "Standard", 2: "Beta", 3: "Developer", 4: "Trial"}  # 3 was named "Pro" before
DEVELOPER_EDITIONS = ("Developer",)
FIND_KEY_URL = "https://grittech.io/account/?tab=downloads"  # the owner's free trial key (and paid keys) live here
TRIAL_URL = "https://grittech.io/products/grit-ai-office/#trial"
ALPHA = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"  # Crockford base32: no I, L, O or U
FMT = ">BBBHH4s"  # version, edition, max major, issued, expires, key id
API = "https://pay.grittech.io"
RENEW_AFTER_DAYS = 3  # renew the offline activation when it's older than this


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


_TRIAL_VAULT = ("trial", "GRIT AI Office trial")  # a copy outside the data folder: deleting it doesn't restart the trial


def _vault(value=None):
    """Read (or write) the trial's start date in the computer's password store; '' when there is none."""
    try:
        from core import tools
        if not tools.has_vault():
            return ""
        if value:
            tools.keychain_set(_TRIAL_VAULT[0], value, _TRIAL_VAULT[1])
            return value
        return tools.keychain_get(_TRIAL_VAULT[0], _TRIAL_VAULT[1]) or ""
    except Exception:
        return ""


def _valid(d):
    try:
        datetime.date.fromisoformat(d)
        return True
    except (TypeError, ValueError):
        return False


def trial_start():
    """The day the free trial began: the earliest of this office's record and the computer's own copy."""
    from core import db
    start = db.get_setting("_license.trial_start")
    if not _valid(start):
        start = ""
    if "vault" not in _trial_cache:
        _trial_cache["vault"] = _vault()
    kept = _trial_cache["vault"] if _valid(_trial_cache["vault"]) else ""
    first = min([d for d in (start, kept) if d] or [datetime.date.today().isoformat()])
    if first != start:
        db.set_settings({"_license.trial_start": first})
    if first != kept:
        _trial_cache["vault"] = _vault(first) or first
    return first


_trial_cache = {}


def _today():
    """Today, never earlier than the latest day the office has seen (turning the clock back doesn't add trial days)."""
    from core import db
    today = datetime.date.today()
    seen = db.get_setting("_license.last_seen") or ""
    if _valid(seen) and datetime.date.fromisoformat(seen) > today:
        return datetime.date.fromisoformat(seen)
    if seen != today.isoformat():
        db.set_settings({"_license.last_seen": today.isoformat()})
    return today


# ── this computer ──
def _hardware_id():
    try:
        if sys.platform == "darwin":
            out = subprocess.run(["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"], capture_output=True, text=True, timeout=5).stdout
            m = re.search(r'"IOPlatformUUID" = "([^"]+)"', out)
            if m:
                return m.group(1)
        elif os.name == "nt":
            import winreg
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Cryptography", 0,
                                winreg.KEY_READ | getattr(winreg, "KEY_WOW64_64KEY", 0)) as k:
                return winreg.QueryValueEx(k, "MachineGuid")[0]
        else:
            for p in ("/etc/machine-id", "/var/lib/dbus/machine-id"):
                if os.path.isfile(p):
                    with open(p) as f:
                        v = f.read().strip()
                    if v:
                        return v
    except Exception:
        pass
    return ""


_DEVICE = {}


def device_id():
    """A stable id for this computer (not readable back to the hardware). Copying the office to another computer
    doesn't copy it."""
    if "id" not in _DEVICE:
        raw = _hardware_id()
        if not raw:  # no hardware id: keep a random one for this user account
            from core import db
            raw = db.get_setting("_license.device_seed") or ""
            if not raw:
                raw = os.urandom(16).hex()
                db.set_settings({"_license.device_seed": raw})
        _DEVICE["id"] = hashlib.sha256(("grit-ai-office:" + raw).encode()).hexdigest()[:32]
    return _DEVICE["id"]


def device_name():
    name = ""
    if sys.platform == "darwin":
        try:
            name = subprocess.run(["scutil", "--get", "ComputerName"], capture_output=True, text=True, timeout=3).stdout.strip()
        except Exception:
            pass
    name = name or os.environ.get("COMPUTERNAME") or socket.gethostname()
    os_name = {"darwin": "macOS", "win32": "Windows"}.get(sys.platform, platform.system())
    return name[:80], ("%s %s" % (os_name, platform.mac_ver()[0] if sys.platform == "darwin" else platform.release())).strip()[:60]


# ── talking to GRIT's server ──
class Offline(Exception):
    pass


def _api_base():
    try:
        from core import maintain
        return os.environ.get("AI_OFFICE_LICENCE_API") or maintain._vfile().get("licence_api") or API
    except Exception:
        return API


def _post(path, body):
    """POST to the licence server. Returns (status, json). Raises Offline when the server can't be reached."""
    data = json.dumps(body).encode()
    req = urllib.request.Request(_api_base().rstrip("/") + path, data=data, method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "GRIT-AI-Office"})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.status, json.loads(r.read(100_000).decode() or "{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read(100_000).decode() or "{}")
        except Exception:
            return e.code, {"error": "GRIT's server answered with an error (%d)." % e.code}
    except Exception as e:
        raise Offline(str(e))


def _app_version():
    try:
        from core import maintain
        return maintain.version()
    except Exception:
        return ""


def _body(key):
    name, os_name = device_name()
    return {"key": key, "device": {"id": device_id(), "name": name, "os": os_name}, "app": _app_version()}


def read_activation(token, key_id, public=None):
    """The server's signed activation, if it's GRIT's, for this key and this computer. Else None."""
    try:
        b64 = lambda t: base64.urlsafe_b64decode(t + "=" * (-len(t) % 4))
        body, sig = token.split(".")
        raw = b64(body)
        if not ed25519.verify(public or PUBLIC_KEY, raw, b64(sig)):
            return None
        a = json.loads(raw.decode())
        if a.get("k") != key_id or a.get("d") != device_id():
            return None
        return a
    except Exception:
        return None


def _until(a):
    try:
        return datetime.datetime.strptime(a["u"][:19], "%Y-%m-%dT%H:%M:%S")
    except Exception:
        return datetime.datetime.min


def _issued(a):
    try:
        return datetime.datetime.strptime(a["i"][:19], "%Y-%m-%dT%H:%M:%S")
    except Exception:
        return datetime.datetime.min


def status():
    """state: active, trial, expired (trial over, no key), key_expired / wrong_version / not_active (a key that
    doesn't cover this computer right now), needs_check (activation older than 30 days: go online)."""
    from core import db
    today = _today()
    key = db.get_setting("_license.key") or ""
    info = {"state": "trial", "trial_days": TRIAL_DAYS, "name": db.get_setting("_license.name") or "",
            "email": db.get_setting("_license.email") or "", "device": device_name()[0]}
    if not key:  # first launch: the free trial starts with the trial key from the owner's GRIT account
        info.update(state="no_key", find_url=FIND_KEY_URL, trial_url=TRIAL_URL,
                    message="Paste your free trial key to start your 7-day trial. It's in your GRIT account › My Downloads.")
        return info
    if key:
        try:
            k = parse_key(key)
            info.update(k, key_hint=key[:10] + "…" + key[-5:], find_url=FIND_KEY_URL, trial_url=TRIAL_URL)
            act = read_activation(db.get_setting("_license.activation") or "", k["key_id"])
            if k["edition"] == "Trial":
                return _trial_status(info, act, today)
            if k["expires"] and today > datetime.date.fromisoformat(k["expires"]):
                info.update(state="key_expired", message="Your %s key ended on %s." % (k["edition"], k["expires"]))
            elif _major() > k["max_major"]:
                info.update(state="wrong_version",
                            message="Your key covers versions up to %d.x. This is version %d." % (k["max_major"], _major()))
            elif not act:
                info.update(state="not_active", message=db.get_setting("_license.problem") or
                            "Your product key isn't active on this computer yet. Connect to the internet and press Check my key.")
            elif _until(act) < datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None):
                info.update(state="needs_check", message="It's been a while since GRIT AI Office checked your key. Connect to the internet and press Check my key.")
            else:
                info["state"] = "active"
                info["checked"] = act.get("i", "")[:10]
                if k["expires"]:
                    info["days_left"] = (datetime.date.fromisoformat(k["expires"]) - today).days
                return info
        except ValueError as e:
            info["message"] = str(e)
    start = datetime.date.fromisoformat(trial_start())
    left = TRIAL_DAYS - (today - start).days
    info["days_left"] = max(0, left)
    if left > 0:
        info["state"] = "trial"  # no key yet, or a key that doesn't cover this computer now: the free trial still runs
    elif info["state"] == "trial":
        info["state"] = "expired"
    return info


def _trial_status(info, act, today):
    """A trial key: active for 7 days from the day GRIT's server first saw it on this computer (or the computer's own
    record of the start, whichever is earlier). No internet needed after the one activation."""
    from core import db
    if not act or act.get("e") != "Trial":
        info.update(state="not_active", message=db.get_setting("_license.problem") or
                    "Your free trial key isn't active on this computer yet. Connect to the internet and press Start my free trial.")
        return info
    local = datetime.date.fromisoformat(trial_start())
    server = datetime.date.fromisoformat(act["t"]) if _valid(act.get("t")) else local
    start = server if (local - server).days > 1 else local  # the server's day is in UTC: only trust it when clearly earlier
    days = int(act.get("n") or TRIAL_DAYS)
    left = days - (today - start).days
    info.update(trial_days=days, days_left=max(0, left), trial_start=start.isoformat(),
                trial_ends=(start + datetime.timedelta(days=days)).isoformat())
    info["state"] = "trial" if left > 0 else "expired"
    return info


def can_work():
    return status()["state"] in ("active", "trial")


_AT = {"t": 0.0, "ok": False}


def guard(what=""):
    """Stop here when the office may not work (no trial key, trial over, key not covering this computer).
    Called by the request router, the team runner, the AI model and the video editor, so one edit doesn't open it.
    The answer is kept for a minute so the many calls in one job stay fast."""
    now = time.time()
    if now - _AT["t"] > 60:
        _AT["ok"], _AT["t"] = can_work(), now
    if not _AT["ok"]:
        raise PermissionError(blocked_message())


def developer_allowed():
    """Developer mode (the owner's own AI agent can change the code) needs an active Developer key."""
    s = status()
    return s["state"] == "active" and s.get("edition") in DEVELOPER_EDITIONS


def blocked_message():
    s = status()
    if s["state"] == "expired":
        return "Your free trial has ended. Add your product key to keep using GRIT AI Office."
    return s.get("message") or "Your free trial has ended. Add your product key to keep using GRIT AI Office."


_OFFER = {"t": 0.0, "v": None}
_PLAN_IDS = {"Standard": "standard", "Developer": "developer"}


def offer():
    """The two licences on sale, from GRIT's site, for the key screens:
    {"selling": True, "price": 39.99, "options": [{"plan": "standard", "edition": "Standard", "price": 39.99}, …]}
    ("price" is Standard's, for older screens), or {} when neither is on sale or the site can't be reached.
    Asked only when a key screen opens; kept for an hour."""
    if _OFFER["v"] is not None and time.time() - _OFFER["t"] < 3600:
        return _OFFER["v"]
    v = {}
    try:
        req = urllib.request.Request(_api_base().rstrip("/") + "/licence/offer", headers={"User-Agent": "GRIT-AI-Office"})
        with urllib.request.urlopen(req, timeout=5) as r:
            o = json.loads(r.read(20_000).decode() or "{}")
        ok = lambda x: isinstance(x, dict) and x.get("selling") and isinstance(x.get("price"), (int, float)) and x["price"] > 0
        options = []
        for x in (o.get("options") or [])[:4]:
            edition = str(x.get("edition") or "") if isinstance(x, dict) else ""
            if ok(x) and edition in _PLAN_IDS:
                options.append({"plan": _PLAN_IDS[edition], "edition": edition, "price": x["price"]})
        if not options and ok(o):  # an older site: one licence (Standard)
            options = [{"plan": "standard", "edition": "Standard", "price": o["price"]}]
        if options:
            v = {"selling": True, "price": options[0]["price"], "options": options}
    except Exception:
        v = {}
    _OFFER.update(t=time.time(), v=v)
    return v


def _store_answer(key, r):
    from core import db
    db.set_settings({"_license.activation": r.get("activation", ""), "_license.problem": "",
                     "_license.checked": time.strftime("%Y-%m-%d %H:%M")})
    if r.get("name") and not db.get_setting("_license.name"):
        db.set_settings({"_license.name": r["name"][:80]})
    if r.get("email") and not db.get_setting("_license.email"):
        db.set_settings({"_license.email": r["email"][:120]})


def activate(key, name="", email=""):
    """Check the key, then claim it for this computer on GRIT's server."""
    from core import db
    k = parse_key(key)  # raises ValueError with the reason
    try:
        code, r = _post("/licence/activate", _body(key.strip()))
    except Offline:
        raise ValueError("Couldn't reach GRIT to activate your key. Check your internet connection and try again.")
    if code != 200 or not r.get("activation"):
        raise ValueError(r.get("error") or "GRIT's server couldn't activate this key. Please try again.")
    if not read_activation(r["activation"], k["key_id"]):
        raise ValueError("GRIT's server answered, but the activation didn't check out. Please try again.")
    db.set_settings({"_license.key": key.strip(), "_license.name": (name or "").strip()[:80],
                     "_license.email": (email or "").strip()[:120], "_license.activated": time.strftime("%Y-%m-%d %H:%M")})
    _store_answer(key, r)
    db.audit("owner", "license.activate", k["key_id"], k["edition"])
    trial_start()
    _AT["t"] = 0.0
    return status()


def refresh(force=False):
    """Renew this computer's activation (quietly, in the background). Returns status()."""
    from core import db
    key = db.get_setting("_license.key") or ""
    if not key:
        return status()
    try:
        k = parse_key(key)
    except ValueError:
        return status()
    act = read_activation(db.get_setting("_license.activation") or "", k["key_id"])
    if k["edition"] == "Trial" and act:  # a trial needs no check-ins: it runs offline until it ends
        return status()
    if act and not force and (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) - _issued(act)).days < RENEW_AFTER_DAYS:
        return status()
    try:
        code, r = _post("/licence/check", _body(key))
    except Offline:
        return status()  # offline: the activation keeps working until its date
    if code == 200 and r.get("activation") and read_activation(r["activation"], k["key_id"]):
        _store_answer(key, r)
    elif r.get("code") in ("revoked", "moved", "expired", "invalid", "in_use", "trial_over", "trial_used"):
        db.set_settings({"_license.activation": "", "_license.problem": r.get("error", "")[:300]})
        db.audit("system", "license.check", k["key_id"], r.get("code", ""))
    return status()


def release():
    """Free the key on GRIT's server so it can be activated on another computer, then remove it here."""
    from core import db
    key = db.get_setting("_license.key") or ""
    if key:
        try:
            code, r = _post("/licence/release", _body(key))
        except Offline:
            raise ValueError("Connect to the internet to release this computer, so your key can move.")
        if code != 200:
            raise ValueError(r.get("error") or "GRIT's server couldn't release the key. Please try again.")
    db.set_settings({"_license.key": "", "_license.activation": "", "_license.problem": "", "_license.activated": ""})
    db.audit("owner", "license.release")
    return status()


def deactivate():
    return release()


SOURCE_LIMIT = 50_000_000


def developer_source(dest):
    """Download the readable code of this version (for Custom mode on a Developer licence) to the zip file dest.
    GRIT's server sends it only for a Developer key that is active on this computer."""
    from core import db
    key = db.get_setting("_license.key") or ""
    if not developer_allowed():
        raise ValueError("Developer mode comes with the GRIT AI Office Developer licence.")
    req = urllib.request.Request(_api_base().rstrip("/") + "/licence/source", data=json.dumps(_body(key)).encode(), method="POST",
                                 headers={"Content-Type": "application/json", "User-Agent": "GRIT-AI-Office"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
            got = 0
            while True:
                chunk = r.read(1 << 16)
                if not chunk:
                    break
                got += len(chunk)
                if got > SOURCE_LIMIT:
                    raise ValueError("GRIT's server sent more than expected. Please try again.")
                f.write(chunk)
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read(100_000).decode() or "{}").get("error")
        except Exception:
            msg = ""
        raise ValueError(msg or "GRIT's server couldn't send your code (%d). Please try again." % e.code)
    except ValueError:
        raise
    except Exception:
        raise ValueError("Couldn't reach GRIT to download your code. Check your internet connection and try again.")
    return dest


_BG = {"started": False}


def start_background():
    """Renew the activation now and then while the office is open (it's a no-op without a key)."""
    if _BG["started"]:
        return
    _BG["started"] = True

    def loop():
        time.sleep(20)
        while True:
            try:
                refresh()
            except Exception:
                pass
            time.sleep(6 * 3600)
    threading.Thread(target=loop, daemon=True, name="licence").start()
