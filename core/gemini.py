"""Google Gemini (free tier) — used by Odadjian to expand and polish approved briefs.

Get a free key at https://aistudio.google.com/apikey. The key is kept in the macOS Keychain.
"""
import json
import os
import re
import time
import urllib.error
import urllib.request

from . import store, tools

SERVICE = "ai-office-gemini"
ACCOUNT = "api-key"
BASE = os.environ.get("GRIT_GEMINI_BASE", "https://generativelanguage.googleapis.com/v1beta")
_cache = {"key": None}
_KEY_FILE = os.path.join(store.DATA_DIR, ".gemini_key")  # only used when not on a Mac


def get_key():
    if _cache["key"] is None:
        key = tools.keychain_get(ACCOUNT, SERVICE) if tools.has_vault() else ""
        if not key and os.path.exists(_KEY_FILE):
            key = open(_KEY_FILE).read().strip()
        _cache["key"] = key or ""
    return _cache["key"]


def has_key():
    """True when the team has a cloud brain: a Gemini key, or a Groq key as the backup."""
    from . import groq
    return bool(get_key()) or groq.has_key()


def _request(path, key, body=None, timeout=180):
    req = urllib.request.Request(BASE + path, headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                                 data=json.dumps(body).encode("utf-8") if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "ignore")
        try:
            msg = json.loads(detail)["error"]["message"]
        except Exception:
            msg = detail[:200]
        if e.code == 429:
            raise RuntimeError("Gemini's free limit is used up for now. It resets soon; try again later.")
        if e.code in (400, 401, 403) and "key" in msg.lower():
            raise RuntimeError("Gemini didn't accept the API key. Check it in Settings.")
        raise RuntimeError("Gemini error %d: %s" % (e.code, msg))
    except urllib.error.URLError:
        raise RuntimeError("Can't reach Gemini. Check your internet connection.")


def _version(name):
    m = re.search(r"gemini-(\d+(?:\.\d+)?)", name)
    return float(m.group(1)) if m else 0.0


def pick_model(key, lite=False):
    """Find the newest free Flash text model this key can use (lite=True: the Flash-Lite one, used when Flash is busy)."""
    data = _request("/models?pageSize=200", key, timeout=30)
    names = [m["name"].split("/")[-1] for m in data.get("models", [])
             if "generateContent" in m.get("supportedGenerationMethods", [])]
    bad = ("image", "tts", "live", "audio", "embedding", "thinking", "exp", "learnlm", "robotics", "computer") + (() if lite else ("lite",))
    flash = [n for n in names if "flash" in n and not any(b in n for b in bad) and (not lite or "lite" in n)]
    stable = [n for n in flash if "preview" not in n] or flash
    if not stable:
        raise RuntimeError("No suitable Gemini model found for this key.")
    if not lite and "gemini-flash-latest" in stable:
        return "gemini-flash-latest"
    if lite and "gemini-flash-lite-latest" in stable:
        return "gemini-flash-lite-latest"
    return sorted(stable, key=lambda n: (_version(n), -len(n)), reverse=True)[0]


_lite = {"model": None}


def lite_model(key):
    """The free Flash-Lite model (Google's free tier allows far more requests a day on Lite than on Flash)."""
    if not _lite["model"]:
        try:
            _lite["model"] = pick_model(key, lite=True)
        except Exception:
            _lite["model"] = "gemini-flash-lite-latest"
    return _lite["model"]


def generate(prompt, temperature=0.7, key=None, json_mode=False, images=None, lite=False):
    """Gemini first; when Google's free limit is used up (or Gemini is down), Groq answers instead (text-only jobs).
    images: optional list of (mime_type, base64 data) sent with the prompt (Gemini looks at them).
    lite=True uses Flash-Lite (for the many smaller jobs); Flash falls back to Lite when its daily limit is used up."""
    from . import groq
    if key is None and not get_key() and groq.available() and not images:  # no Gemini key at all: Groq does it
        return groq.generate(prompt, temperature, json_mode)
    try:
        return _gemini(prompt, temperature, key, json_mode, images, lite)
    except RuntimeError as e:
        msg = str(e)
        google_out = any(t in msg for t in ("free limit is used up", "Can't reach Gemini", "503", "500", "overloaded",
                                             "high demand", "UNAVAILABLE", "returned nothing", "empty answer"))
        if key is None and google_out and not images and groq.available():
            _state["used_groq"] = time.time()
            return groq.generate(prompt, temperature, json_mode)
        raise


_state = {"used_groq": 0.0}


def _gemini(prompt, temperature=0.7, key=None, json_mode=False, images=None, lite=False):
    from . import rules
    prompt = rules.add_to_prompt(prompt)  # the owner's standing rules
    key = key or get_key()
    if not key:
        raise RuntimeError("No Gemini key yet. Add your free key in Settings.")
    s = store.settings()
    model = lite_model(key) if lite else (s.get("gemini_model") or "gemini-flash-latest")
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}] + [{"inlineData": {"mimeType": m, "data": d}}
                                                                          for m, d in (images or [])]}],
            "generationConfig": {"temperature": temperature, "maxOutputTokens": 16384}}
    if json_mode:  # Gemini guarantees valid JSON in this mode
        body["generationConfig"]["responseMimeType"] = "application/json"
    data, last = None, None
    for attempt in range(4):
        try:
            data = _request("/models/%s:generateContent" % model, key, body)
            break
        except RuntimeError as e:
            last, msg = e, str(e)
            if "free limit is used up" in msg and model != lite_model(key):  # Flash's daily limit: carry on with Lite
                model = lite_model(key)
            elif "404" in msg or "not found" in msg.lower():  # model retired or renamed: find the current one
                if lite or model == _lite["model"]:
                    _lite["model"] = None
                    model = lite_model(key)
                else:
                    model = pick_model(key)
                    store.save_settings({"gemini_model": model})
            elif any(c in msg for c in ("503", "500", "overloaded", "high demand", "UNAVAILABLE")):
                time.sleep([4, 12, 25, 0][attempt])  # Google busy: wait and retry
                if attempt == 2:  # still busy: try a lighter Flash model once
                    try:
                        model = pick_model(key, lite=True)
                    except Exception:
                        pass
            else:
                raise
    if data is None:
        raise last
    cands = data.get("candidates") or []
    if not cands:
        reason = (data.get("promptFeedback") or {}).get("blockReason", "no answer")
        raise RuntimeError("Gemini returned nothing (%s)." % reason)
    parts = (cands[0].get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
    if not text:
        raise RuntimeError("Gemini returned an empty answer.")
    return text


def set_key(key):
    key = (key or "").strip()
    if not key:
        if tools.has_vault():
            tools.keychain_delete(ACCOUNT, SERVICE)
        if os.path.exists(_KEY_FILE):
            os.remove(_KEY_FILE)
        _cache["key"] = ""
        return {"ok": True, "removed": True}
    generate("Reply with the single word: ready", 0, key=key)  # test before saving
    if not tools.has_vault():  # never kept in a plain file
        raise RuntimeError("This computer has no password store the office can use, so the key wasn't saved.")
    tools.keychain_set(ACCOUNT, key, SERVICE)
    if os.path.exists(_KEY_FILE):  # an earlier version's plain copy
        os.remove(_KEY_FILE)
    _cache["key"] = key
    return {"ok": True, "model": store.settings().get("gemini_model") or "gemini-flash-latest"}
