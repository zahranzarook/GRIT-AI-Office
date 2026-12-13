"""Factory reset: erase everything the office keeps on this computer, like resetting a phone, and start as new.

What goes: the data folder (brands, bots, teams, chats, runs, automations, settings, logs, setup state, Developer
code, browser profiles), every saved password and key in Keychain / Credential Manager, what past videos left in the
video maker, and, when the owner ticks it, the files folder and the office's AI model.
What stays: GRIT AI Office itself, the product key when the owner keeps it, and the trial start date (a reset never
restarts the trial). The office closes, a small helper erases the folders once it's gone, then starts it again.
"""
import json
import os
import shutil
import subprocess
import sys
import threading
import urllib.request

from . import db, store

KEY_SETTINGS = ("_license.key", "_license.name", "_license.email", "_license.activation", "_license.activated",
                "_license.device_seed", "_license.trial_start", "_license.last_seen")
TRIAL_SETTINGS = ("_license.device_seed", "_license.trial_start", "_license.last_seen")
STOCK_SERVICE = "GRIT AI Office stock keys"
GENERATED = ("brand", "media", "studio", "talkhead", "voice")  # video-engine/public folders filled by past videos


def _installed():
    from . import maintain
    return bool(maintain.app_bundle())


def data_root():
    """The top folder to erase: the whole app-data folder when installed, only data/ when running from source."""
    from . import maintain
    home = os.path.abspath(maintain.HOME)
    if _installed() and _safe(home) and not os.path.isfile(os.path.join(home, "app.py")):
        return home
    return os.path.abspath(store.DATA_DIR)


def carry_file():
    return os.path.join(os.path.dirname(data_root()), ".grit-ai-office-carry.json")


def _safe(path):
    """Never erase a home folder, a drive, the app's own code or the usual personal folders."""
    p = os.path.realpath(path or "")
    home = os.path.realpath(os.path.expanduser("~"))
    blocked = {home, os.path.realpath(os.sep), os.path.join(home, "Desktop"), os.path.join(home, "Documents"),
               os.path.join(home, "Downloads"), os.path.join(home, "Library"), os.path.join(home, "Pictures"),
               os.path.join(home, "Movies"), os.path.join(home, "Music")}
    app = os.path.realpath(store.APP_DIR)
    return bool(p) and p not in blocked and os.path.dirname(p) != p and not (app + os.sep).startswith(p + os.sep) and p != app


def files_folders():
    s = store.settings()
    out = [store.STUDIO_DIR]
    team = s.get("team_folder") or ""
    if team and not os.path.realpath(team).startswith(os.path.realpath(store.STUDIO_DIR) + os.sep):
        out.append(team)
    return [p for p in out if p and os.path.isdir(p) and _safe(p)]


def _size(path):
    n, b = 0, 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            n += 1
            try:
                b += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return n, b


def _vault_entries():
    from . import gemini, groq, tools
    s = store.settings()
    out = [(a.get("user", ""), tools.KEYCHAIN_SERVICE) for a in s.get("email_accounts") or [] if a.get("user")]
    out += [(gemini.ACCOUNT, gemini.SERVICE), (groq.ACCOUNT, groq.SERVICE)]
    out += [(k, STOCK_SERVICE) for k in store.SECRET_SETTINGS]
    return out


def _model():
    name = store.settings().get("model") or ""
    try:
        with urllib.request.urlopen(_ollama() + "/api/tags", timeout=3) as r:
            for m in json.load(r).get("models") or []:
                if m.get("name") == name or m.get("model") == name:
                    return {"name": name, "gb": round((m.get("size") or 0) / 1e9, 1)}
    except Exception:
        pass
    return None


def _ollama():
    return "http://" + (os.environ.get("OLLAMA_HOST") or "127.0.0.1:11434").replace("http://", "").rstrip("/")


def plan():
    """What a factory reset would erase, for the warning."""
    files = []
    for p in files_folders():
        n, b = _size(p)
        files.append({"path": p, "files": n, "mb": round(b / 1048576)})
    s = store.settings()
    return {"data": data_root(), "brands": len(store.brands()), "accounts": len(s.get("email_accounts") or []),
            "files": files, "model": _model(), "has_key": bool(db.get_setting("_license.key")),
            "installed": _installed()}


def reset(keep_key=True, files=True, model=False):
    """Erase now what can go while the office runs, then close it; a helper erases the folders and starts it again."""
    from . import maintain, tools
    carry = {k: db.get_setting(k) for k in (KEY_SETTINGS if keep_key else TRIAL_SETTINGS)}
    if not keep_key and db.get_setting("_license.key"):
        try:
            from . import license
            license.release()  # frees the key on GRIT's server so it can be used again
        except Exception as e:
            maintain.log_error("factory reset: release key", e)
    for user, service in _vault_entries():
        try:
            tools.keychain_delete(user, service)
        except Exception:
            pass
    if sys.platform == "darwin":  # anything else the office saved under its own names
        for service in (tools.KEYCHAIN_SERVICE, STOCK_SERVICE, "ai-office-gemini", "ai-office-groq"):
            for _ in range(40):
                if subprocess.run(["security", "delete-generic-password", "-s", service], capture_output=True, timeout=15).returncode:
                    break
    if model:
        m = store.settings().get("model") or ""
        if m:
            try:
                req = urllib.request.Request(_ollama() + "/api/delete", data=json.dumps({"model": m}).encode(), method="DELETE",
                                             headers={"Content-Type": "application/json"})
                urllib.request.urlopen(req, timeout=30).close()
            except Exception as e:
                maintain.log_error("factory reset: delete model", e)
    targets = [data_root(), os.path.abspath(store.OUTPUT_DIR)]
    if files:
        targets += files_folders()
    _clear_video_engine()
    with open(carry_file(), "w", encoding="utf-8") as f:
        json.dump({k: v for k, v in carry.items() if v}, f)
    _helper(targets)


def _clear_video_engine():
    from . import video
    pub = os.path.join(video.PROJECT, "public")
    for d in GENERATED:
        folder = os.path.join(pub, d)
        if os.path.isdir(folder):
            for x in os.listdir(folder):
                if x == ".gitkeep":
                    continue
                p = os.path.join(folder, x)
                if os.path.isdir(p):
                    shutil.rmtree(p, ignore_errors=True)
                else:
                    _rm(p)
    auto = os.path.join(video.PROJECT, "src", "videos", "auto")
    for name in ("episode", "voice.timings"):
        sample = os.path.join(auto, name + ".sample.json")
        if os.path.isfile(sample):
            try:
                shutil.copyfile(sample, os.path.join(auto, name + ".json"))
            except OSError:
                pass


def _rm(p):
    try:
        os.remove(p)
    except OSError:
        pass


HELPER = r'''
import os, shutil, socket, subprocess, sys, time
port, targets, args, cwd = int(sys.argv[1]), sys.argv[2].split("\n"), sys.argv[3].split("\n"), sys.argv[4]
for _ in range(150):  # wait for the office to close
    try:
        socket.create_connection(("127.0.0.1", port), timeout=0.3).close(); time.sleep(0.2)
    except OSError:
        break
time.sleep(1)
for _ in range(10):  # a file still in use on Windows: try again for a few seconds
    for t in targets:
        if t and os.path.exists(t):
            shutil.rmtree(t, ignore_errors=True)
    if not any(t and os.path.exists(t) for t in targets):
        break
    time.sleep(1)
kw = {"cwd": cwd, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
if os.name == "nt":
    kw["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000
else:
    kw["start_new_session"] = True
subprocess.Popen(args, **kw)
'''


def _helper(targets):
    from . import maintain
    launcher = os.environ.get("AI_OFFICE_LAUNCHER")
    if launcher:
        args = [sys.executable, launcher, "--restart"]
    elif os.path.isfile(os.path.join(store.APP_DIR, "app.py")):
        args = [sys.executable, os.path.join(store.APP_DIR, "app.py"), "--no-window", "--wait-free"]
    else:
        args = [sys.executable, "-c", "import sys; sys.path.insert(0, %r); sys.argv = ['app', '--no-window', '--wait-free']; "
                "import app; app.main()" % store.APP_DIR]
    safe = [t for t in targets if _safe(t)]
    port = os.environ.get("AI_OFFICE_PORT") or "8790"
    kw = {"cwd": os.path.dirname(store.APP_DIR), "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000
    else:
        kw["start_new_session"] = True
    maintain.log("Factory reset: erasing and starting again")
    subprocess.Popen([sys.executable, "-c", HELPER, port, "\n".join(safe), "\n".join(args), maintain.OFFICIAL], **kw)
    threading.Timer(0.6, lambda: os._exit(0)).start()


def restore_carry():
    """First start after a factory reset: put back the product key (or just the trial dates) and nothing else."""
    path = carry_file()
    if not os.path.isfile(path):
        return
    try:
        with open(path, encoding="utf-8") as f:
            carry = json.load(f)
        db.set_settings({k: v for k, v in carry.items() if k in KEY_SETTINGS and v})
    except Exception:
        pass
    _rm(path)
