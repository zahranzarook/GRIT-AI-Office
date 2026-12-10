"""Model manager: scan, recommend, download (only when the owner presses Download) and set the office's model.

Downloads go through Ollama's own API (/api/pull) so the weights come from Ollama's official library. Nothing is
downloaded silently: pull() is only called from the owner's button, after the size and free disk space are shown.
"""
import json
import re
import threading
import time
import urllib.request

from . import db, model_advisor, store, system_scan

NAME_OK = re.compile(r"^[a-z0-9][a-z0-9._\-/]*(:[a-z0-9._\-]+)?$")
PULLS = {}     # tag → {"status", "done_gb", "total_gb", "percent", "error", "started", "finished"}
_lock = threading.Lock()


def scan(fresh=False):
    """The last saved scan, or a new one (also saved)."""
    if not fresh:
        last = db.last_scan()
        if last:
            return last
    s = store.settings()
    result = system_scan.scan(s.get("ollama_url") or "http://127.0.0.1:11434", store.DATA_DIR)
    db.save_scan(result)
    return dict(result, saved_at=db.now())


def advice(fresh=False):
    sc = scan(fresh)
    s = store.settings()
    rec = model_advisor.recommend(sc, parallel=int(s.get("parallel_agents") or 1))
    return {"scan": sc, "advice": rec, "current": s.get("model"), "pulls": dict(PULLS)}


def _ollama():
    return (store.settings().get("ollama_url") or "http://127.0.0.1:11434").rstrip("/")


def pull(tag):
    """Start downloading a model in the background. Returns its progress record."""
    tag = (tag or "").strip().lower()
    if not NAME_OK.match(tag):
        raise ValueError("That isn't a valid model name.")
    with _lock:
        cur = PULLS.get(tag)
        if cur and cur["status"] in ("starting", "downloading", "verifying"):
            return cur
        rec = {"status": "starting", "done_gb": 0, "total_gb": None, "percent": 0, "error": "", "started": db.now(),
               "finished": None}
        PULLS[tag] = rec
    db.audit("owner", "model.download", tag)
    threading.Thread(target=_pull, args=(tag, rec), daemon=True).start()
    return rec


def _pull(tag, rec):
    req = urllib.request.Request(_ollama() + "/api/pull", data=json.dumps({"model": tag, "stream": True}).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=60 * 60 * 3) as r:
            for line in r:
                try:
                    ev = json.loads(line.decode("utf-8"))
                except ValueError:
                    continue
                if ev.get("error"):
                    raise RuntimeError(ev["error"])
                st = ev.get("status", "")
                if ev.get("total"):
                    rec["total_gb"] = round(ev["total"] / 1024 ** 3, 2)
                    rec["done_gb"] = round((ev.get("completed") or 0) / 1024 ** 3, 2)
                    rec["percent"] = int(100 * (ev.get("completed") or 0) / ev["total"])
                rec["status"] = "downloading" if "pulling" in st else ("verifying" if "verif" in st else rec["status"])
                if st == "success":
                    rec.update(status="done", percent=100, finished=db.now())
                    db.register_model(tag, "", {"downloaded": db.now()})
                    return
        if rec["status"] != "done":
            raise RuntimeError("Ollama stopped before the download finished.")
    except Exception as e:
        msg = str(e)
        if "Connection refused" in msg or "urlopen error" in msg:
            msg = "Can't reach Ollama. Open the Ollama app and try again."
        rec.update(status="failed", error=msg[:300], finished=db.now())


def use(tag):
    """Make an installed model the office's default."""
    tag = (tag or "").strip()
    installed = {m["name"] for m in system_scan.ollama_info(_ollama()).get("models", [])}
    if tag not in installed:
        raise ValueError("%s isn't downloaded yet." % tag)
    store.save_settings({"model": tag})
    db.register_model(tag, "default", {"set": db.now()})
    db.audit("owner", "model.default", tag)
    return store.settings()
