"""Groq (free tier) — the team's backup brain when Google's Gemini limit runs out.

Free key at https://console.groq.com/keys, kept in the macOS Keychain. Uses a big open model (gpt-oss-120b by default),
far stronger than the small Qwen on the Mac. Free limits are per model (about 1,000 requests and 200,000 tokens a day);
going over just returns "try later", never a charge."""
import json
import os
import re
import time
import urllib.error
import urllib.request

from . import store, tools

SERVICE = "ai-office-groq"
ACCOUNT = "api-key"
BASE = os.environ.get("GRIT_GROQ_BASE", "https://api.groq.com/openai/v1")
DEFAULT_MODEL = "openai/gpt-oss-120b"
BACKUP_MODELS = ["openai/gpt-oss-120b", "qwen/qwen3-32b", "llama-3.3-70b-versatile", "openai/gpt-oss-20b"]
_cache = {"key": None, "model": None, "out": 0.0}
_KEY_FILE = os.path.join(store.DATA_DIR, ".groq_key")  # only used when not on a Mac


def get_key():
    if _cache["key"] is None:
        key = tools.keychain_get(ACCOUNT, SERVICE) if tools.has_vault() else ""
        if not key and os.path.exists(_KEY_FILE):
            key = open(_KEY_FILE).read().strip()
        _cache["key"] = key or ""
    return _cache["key"]


def has_key():
    return bool(get_key())


def available():
    """A key is saved and the daily limit wasn't hit in the last hour."""
    return has_key() and time.time() - _cache["out"] > 3600


def _request(path, key, body=None, timeout=240):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode("utf-8") if body is not None else None,
                                 headers={"Authorization": "Bearer " + key, "Content-Type": "application/json",
                                          "User-Agent": "GRIT-Assistant"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "ignore")
        try:
            msg = json.loads(detail)["error"]["message"]
        except Exception:
            msg = detail[:200]
        wait = e.headers.get("retry-after") if e.headers else None
        raise RuntimeError("Groq error %d: %s%s" % (e.code, msg, (" [retry-after %s]" % wait) if wait else ""))
    except urllib.error.URLError:
        raise RuntimeError("Can't reach Groq. Check your internet connection.")


def _models(key):
    try:
        data = _request("/models", key, timeout=30)
        return [m["id"] for m in data.get("data", []) if m.get("active", True)]
    except Exception:
        return []


def _model(key):
    if not _cache["model"]:
        want = (store.settings().get("groq_model") or DEFAULT_MODEL).strip()
        have = _models(key)
        _cache["model"] = want if not have or want in have else next((m for m in BACKUP_MODELS if m in have), have[0])
    return _cache["model"]


def generate(prompt, temperature=0.6, json_mode=False, key=None):
    from . import rules
    prompt = rules.add_to_prompt(prompt)  # the owner's standing rules
    key = key or get_key()
    if not key:
        raise RuntimeError("No Groq key yet. Add your free key in Settings.")
    model = _model(key)
    body = {"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": temperature,
            "max_completion_tokens": 8192}
    if model.startswith("openai/gpt-oss"):
        body["reasoning_effort"] = "low"  # keeps answers fast and inside the free tokens-per-minute limit
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    last = None
    for attempt in range(4):
        try:
            data = _request("/chat/completions", key, body)
            text = ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
            text = re.sub(r"^\s*<think>.*?</think>\s*", "", text, flags=re.S).strip()
            if not text:
                raise RuntimeError("Groq returned an empty answer.")
            return text
        except RuntimeError as e:
            last, msg = e, str(e)
            if "429" in msg:
                m = re.search(r"retry-after ([\d.]+)", msg)
                wait = float(m.group(1)) if m else 20
                if wait > 120 or "per day" in msg.lower() or "TPD" in msg or "RPD" in msg:
                    _cache["out"] = time.time()  # daily limit: stop asking for an hour
                    raise RuntimeError("Groq's free daily limit is used up for now.")
                time.sleep(min(wait + 1, 65))  # per-minute limit: wait and retry
            elif json_mode and "response_format" in body and ("json" in msg.lower() or "response_format" in msg):
                body.pop("response_format", None)  # let it answer freely; callers clean up the JSON
            elif "404" in msg or "decommissioned" in msg.lower() or "does not exist" in msg.lower():
                _cache["model"] = None
                store.save_settings({"groq_model": ""})
                body["model"] = model = _model(key)
            elif any(c in msg for c in ("500", "502", "503")):
                time.sleep(5 * (attempt + 1))
            else:
                raise
    raise last


def chat(messages, temperature=0.5, effort="medium", timeout=120):
    """The big free model (gpt-oss-120b) on a full conversation: for the team's thinking jobs. One retry on a short wait."""
    from . import rules
    messages = rules.add_to_messages(messages)
    key = get_key()
    if not key or not available():
        raise RuntimeError("Groq not available")
    if sum(len(m.get("content") or "") for m in messages) / 4 > 6500:
        raise RuntimeError("too long for Groq's free per-minute limit")
    model = _model(key)
    body = {"model": model, "messages": messages, "temperature": temperature, "max_completion_tokens": 6000}
    if model.startswith("openai/gpt-oss"):
        body["reasoning_effort"] = effort
    for attempt in range(2):
        try:
            data = _request("/chat/completions", key, body, timeout=timeout)
            text = ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
            text = re.sub(r"^\s*<think>.*?</think>\s*", "", text, flags=re.S).strip()
            if text:
                return text
            raise RuntimeError("empty")
        except RuntimeError as e:
            msg = str(e)
            m = re.search(r"retry-after ([\d.]+)", msg)
            if attempt == 0 and "429" in msg and m and float(m.group(1)) <= 30:
                time.sleep(float(m.group(1)) + 1)
                continue
            if "429" in msg and ("per day" in msg.lower() or "TPD" in msg or "RPD" in msg):
                _cache["out"] = time.time()
            raise


FAST = ("openai/gpt-oss-20b", "llama-3.1-8b-instant", "llama-3.3-70b-versatile")


def quick_chat(messages, json_mode=False, timeout=25):
    """One fast answer for Jarvis' chat (a small, quick model; no retries, so the caller falls back at once)."""
    from . import rules
    messages = rules.add_to_messages(messages)
    key = get_key()
    if not key or not available():
        raise RuntimeError("Groq not available")
    have = _models(key) or []
    model = next((m for m in FAST if m in have), None) or _model(key)
    body = {"model": model, "messages": messages, "temperature": 0 if json_mode else 0.6, "max_completion_tokens": 1500}
    if model.startswith("openai/gpt-oss"):
        body["reasoning_effort"] = "low"
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    data = _request("/chat/completions", key, body, timeout=timeout)
    text = ((data.get("choices") or [{}])[0].get("message") or {}).get("content") or ""
    text = re.sub(r"^\s*<think>.*?</think>\s*", "", text, flags=re.S).strip()
    if not text:
        raise RuntimeError("empty")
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
    return {"ok": True, "model": _cache["model"]}


def translate_audio(path, key=None):
    """Whisper (large-v3) on Groq: speech in any language → English text with timings. [{start, end, text}]"""
    key = key or get_key()
    if not key:
        raise RuntimeError("No Groq key yet.")
    import uuid
    boundary = uuid.uuid4().hex
    parts = []
    for name, value in (("model", "whisper-large-v3"), ("response_format", "verbose_json"), ("temperature", "0")):
        parts.append(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (boundary, name, value)).encode())
    parts.append(("--%s\r\nContent-Disposition: form-data; name=\"file\"; filename=\"%s\"\r\nContent-Type: audio/mpeg\r\n\r\n"
                  % (boundary, os.path.basename(path))).encode() + open(path, "rb").read() + b"\r\n")
    parts.append(("--%s--\r\n" % boundary).encode())
    data, err = None, ""
    for ep in ("/audio/translations", "/audio/transcriptions"):  # English translation; else the words as spoken (translated later)
        req = urllib.request.Request(BASE + ep, data=b"".join(parts),
                                     headers={"Authorization": "Bearer " + key, "User-Agent": "GRIT-Assistant",
                                              "Content-Type": "multipart/form-data; boundary=" + boundary})
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = json.loads(r.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as e:
            err = "Groq Whisper error %d: %s" % (e.code, e.read().decode("utf-8", "ignore")[:200])
    if data is None:
        raise RuntimeError(err or "Groq Whisper failed")
    return [{"start": float(s.get("start", 0)), "end": float(s.get("end", 0)), "text": (s.get("text") or "").strip()}
            for s in data.get("segments") or []] or [{"start": 0.0, "end": 0.0, "text": data.get("text", "")}]
