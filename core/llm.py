"""Talks to the local Ollama server (whichever model the owner chose in Settings)."""
import json
import re
import urllib.error
import urllib.request

from . import store

def is_sinhala(text):  # (kept for old callers: the product is English only)
    return False


def language_rule(text):
    return "Reply in English."


def _post(url, body, timeout):
    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"), headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def chat(messages, schema=None, temperature=0.6, timeout=600, keep_alive="1m"):
    """Send a chat to Ollama and return the reply text (or parsed JSON when schema is given)."""
    from core import license
    license.guard("model")
    from . import rules
    messages = rules.add_to_messages(messages)  # the owner's standing rules for whoever this call works for
    s = store.settings()
    body = {
        "model": s["model"],
        "messages": messages,
        "stream": False,
        "think": False,  # Qwen thinking mode off = much faster on an 8 GB Mac
        "keep_alive": keep_alive,  # 1m for the team (frees ~4 GB soon after); longer while the owner is chatting
        "options": {"temperature": temperature, "num_ctx": 8192},
    }
    if schema:
        body["format"] = schema
    url = s["ollama_url"].rstrip("/") + "/api/chat"
    try:
        data = _post(url, body, timeout)
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "ignore")
        if "think" in detail:  # older Ollama without the think flag
            body.pop("think", None)
            data = _post(url, body, timeout)
        else:
            raise RuntimeError("Ollama error: " + detail[:300])
    except urllib.error.URLError:
        raise RuntimeError("Can't reach Ollama. Open the Ollama app and try again.")
    text = (data.get("message") or {}).get("content", "")
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()
    if schema:
        try:
            return json.loads(text)
        except ValueError:
            m = re.search(r"\{.*\}", text, re.S)
            return json.loads(m.group(0)) if m else {}
    return text


def warm():
    """Load Qwen into memory ahead of a chat (the owner opened Jarvis or started typing), kept 10 minutes."""
    s = store.settings()
    try:
        _post(s["ollama_url"].rstrip("/") + "/api/generate", {"model": s["model"], "keep_alive": "10m",
                                                              "options": {"num_ctx": 8192}}, 120)
    except Exception:
        pass


def unload():
    """Free Qwen's RAM right away (before heavy work like a video render)."""
    s = store.settings()
    try:
        _post(s["ollama_url"].rstrip("/") + "/api/generate", {"model": s["model"], "keep_alive": 0}, 20)
    except Exception:
        pass


def health():
    s = store.settings()
    try:
        with urllib.request.urlopen(s["ollama_url"].rstrip("/") + "/api/tags", timeout=3) as r:
            tags = json.loads(r.read().decode("utf-8"))
        names = [m.get("name", "") for m in tags.get("models", [])]
        return {"ollama": True, "models": names, "model_ok": s["model"] in names}
    except Exception:
        return {"ollama": False, "models": [], "model_ok": False}


def model_label(tag=None):
    """The local model's name for messages, e.g. "Qwen 3.5 4B" or "Llama 3.2 3B" (from the catalogue), else the tag."""
    tag = tag or (store.settings().get("model") or "")
    try:
        import json
        import os
        cat = json.load(open(os.path.join(os.path.dirname(__file__), "model_catalog.json"), encoding="utf-8"))
        m = next((x for x in cat.get("models", []) if x.get("tag") == tag), None)
        if m and m.get("family"):
            return "%s %sB" % (m["family"], ("%g" % m["params_b"]) if m.get("params_b") is not None else "")
    except Exception:
        pass
    return tag.replace(":", " ") or "the local model"

