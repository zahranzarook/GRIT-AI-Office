"""First-run setup: what the setup screens need, and the two downloads they can start (only when the owner presses
the button): the free AI engine (Ollama, from ollama.com) and the video maker's parts (npm packages + Remotion's
browser). Everything else in setup is ordinary settings, folders, brands and departments.

Progress lives in JOBS[name] = {"status": idle|running|done|error, "step": text, "percent": 0-100, "error": text}."""
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile

from . import db, runtime, store, system_scan

OLLAMA_URLS = {"mac": "https://ollama.com/download/Ollama-darwin.zip",
               "win": "https://ollama.com/download/OllamaSetup.exe"}
OLLAMA_PAGE = "https://ollama.com/download/windows"
JOBS = {"engine": {"status": "idle", "step": "", "percent": 0, "error": ""},
        "video": {"status": "idle", "step": "", "percent": 0, "error": ""}}
_lock = threading.Lock()


def platform_name():
    return "mac" if runtime.IS_MAC else "win" if runtime.IS_WIN else "linux"


def status():
    s = store.settings()
    oll = system_scan.ollama_info(s.get("ollama_url") or "http://127.0.0.1:11434")
    from . import video
    engine = video.PROJECT
    return {
        "platform": platform_name(),
        "setup_done": bool(s.get("setup_done")),
        "ollama": {k: oll.get(k) for k in ("installed", "running", "version", "error")},
        "models": [m["name"] for m in oll.get("models") or []],
        "model": s.get("model"),
        "node": bool(runtime.which("node")),
        "video_ready": os.path.isdir(os.path.join(engine, "node_modules", "remotion")),
        "video_engine": os.path.isdir(os.path.join(engine, "src", "videos", "auto")),
        "jobs": {k: dict(v) for k, v in JOBS.items()},
    }


def _job(name, **kw):
    JOBS[name].update(kw)


def _start(name, fn):
    with _lock:
        if JOBS[name]["status"] == "running":
            return dict(JOBS[name])
        JOBS[name] = {"status": "running", "step": "Starting", "percent": 0, "error": ""}

    def run():
        try:
            fn()
            _job(name, status="done", percent=100)
        except Exception as e:
            _job(name, status="error", error=str(e)[:300])
    threading.Thread(target=run, daemon=True).start()
    return dict(JOBS[name])


def _download(url, dest, name, lo, hi):
    """Download with progress mapped into lo..hi percent of the job."""
    req = urllib.request.Request(url, headers={"User-Agent": "GRIT-AI-Office"})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        done = 0
        while True:
            chunk = r.read(1 << 20)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            if total:
                _job(name, percent=int(lo + (hi - lo) * done / total),
                     step="Downloading %d of %d MB" % (done >> 20, total >> 20))


# ───────────────────────── the AI engine (Ollama) ─────────────────────────

def install_engine():
    """Download the official Ollama app and start it (the owner pressed Install)."""
    db.audit("owner", "setup.install_engine", platform_name())
    return _start("engine", _install_engine)


def _wait_running(seconds=120):
    base = (store.settings().get("ollama_url") or "http://127.0.0.1:11434").rstrip("/")
    for _ in range(seconds // 2):
        try:
            with urllib.request.urlopen(base + "/api/version", timeout=3):
                return True
        except Exception:
            time.sleep(2)
    return False


def _install_engine():
    plat = platform_name()
    if system_scan.ollama_info().get("running"):
        _job("engine", step="The AI engine is already running")
        return
    if plat == "mac":
        apps = "/Applications" if os.access("/Applications", os.W_OK) else os.path.expanduser("~/Applications")
        target = os.path.join(apps, "Ollama.app")
        if not os.path.isdir(target):
            tmp = tempfile.mkdtemp(prefix="ollama-")
            z = os.path.join(tmp, "Ollama.zip")
            _job("engine", step="Downloading the AI engine")
            _download(OLLAMA_URLS["mac"], z, "engine", 2, 85)
            _job("engine", step="Installing", percent=88)
            os.makedirs(apps, exist_ok=True)
            subprocess.run(["ditto", "-x", "-k", z, apps], check=True, capture_output=True, timeout=600)  # keeps the app intact
            shutil.rmtree(tmp, ignore_errors=True)
        _job("engine", step="Starting the AI engine", percent=92)
        subprocess.run(["open", "-g", target], capture_output=True, timeout=60)
    elif plat == "win" and runtime.ms_store():
        # A Store app doesn't run other programs' installers: the owner installs Ollama from its own page.
        exe_app = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Ollama", "ollama app.exe")
        if not os.path.isfile(exe_app):
            import webbrowser
            webbrowser.open(OLLAMA_PAGE)
            raise RuntimeError("Install Ollama from the page that just opened in your browser (it's free), "
                               "then come back here and press Check again.")
        _job("engine", step="Starting the AI engine", percent=92)
        subprocess.Popen([exe_app])
    elif plat == "win":
        tmp = tempfile.mkdtemp(prefix="ollama-")
        exe = os.path.join(tmp, "OllamaSetup.exe")
        _job("engine", step="Downloading the AI engine")
        _download(OLLAMA_URLS["win"], exe, "engine", 2, 85)
        _job("engine", step="Installing (a minute)", percent=88)
        subprocess.run([exe, "/VERYSILENT", "/NORESTART", "/SUPPRESSMSGBOXES"], timeout=1800)
        shutil.rmtree(tmp, ignore_errors=True)
        _job("engine", step="Starting the AI engine", percent=92)
        exe_app = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Ollama", "ollama app.exe")
        if os.path.isfile(exe_app):
            subprocess.Popen([exe_app])
    else:
        raise RuntimeError("On Linux, install Ollama from ollama.com, then come back here.")
    if not _wait_running():
        raise RuntimeError("The AI engine was installed but didn't start. Open the Ollama app once, then press Check again.")
    _job("engine", step="The AI engine is running")


# ───────────────────────── the video maker's parts ─────────────────────────

def install_video():
    db.audit("owner", "setup.install_video", "")
    return _start("video", _install_video)


def _install_video():
    from . import video
    project = video.PROJECT
    if not os.path.isdir(os.path.join(project, "src", "videos", "auto")):
        raise RuntimeError("The video maker is missing from the app. Reinstall GRIT AI Office.")
    if not runtime.which("node") or not runtime.which("npm"):
        raise RuntimeError("Node.js is missing. It comes with the app; reinstall GRIT AI Office (or install Node.js LTS from nodejs.org).")
    env = video._env()
    steps = [(["npm", "install", "--no-audit", "--no-fund"], "Downloading the video maker's parts (about 900 MB, once)", 5, 80),
             (["npx", "remotion", "browser", "ensure"], "Getting the video renderer's browser", 82, 96)]
    for cmd, label, lo, hi in steps:
        _job("video", step=label, percent=lo)
        p = subprocess.Popen(cmd, cwd=project, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        tick = lo
        for line in p.stdout:
            tick = min(hi - 1, tick + 0.2)
            _job("video", percent=int(tick))
        if p.wait() != 0:
            raise RuntimeError("%s failed. Check the internet connection and try again." % label)
    video.ensure_ffmpeg()
    _job("video", step="The video maker is ready")


def finish(values):
    """The last screen: remember that setup is done (plus anything the screens collected)."""
    store.save_settings(dict(values or {}, setup_done=True))
    db.audit("owner", "setup.done", "")
    return status()
