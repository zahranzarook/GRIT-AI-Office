"""Keeping the office up to date, letting the owner's own AI agent change it, and reporting problems.

Two modes:
  standard  the official code, locked. Updates are offered when a new version is out.
  custom    a copy of the code in the data folder that the owner's AI agent (Claude Code, Codex, …) may change.
            Official updates are paused. "Return to Standard" keeps a backup of the custom copy and goes back.
The owner's data (agents, departments, brands, settings, videos) is never touched by either mode.
"""
import datetime
import glob
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback
import urllib.request
import zipfile

from core import runtime, store

IS_MAC, IS_WIN = sys.platform == "darwin", os.name == "nt"
OFFICIAL = os.environ.get("AI_OFFICE_OFFICIAL") or store.APP_DIR       # the installed (official) code
HOME = os.environ.get("AI_OFFICE_HOME") or os.path.dirname(os.path.abspath(store.DATA_DIR))
CUSTOM = os.path.join(HOME, "custom-code")
SNAPS = os.path.join(HOME, "code-snapshots")
BACKUPS = os.path.join(HOME, "custom-backups")
MODE_FILE = os.path.join(HOME, "mode.json")
LOGS = os.path.join(HOME, "logs")
LOG_FILE = os.path.join(LOGS, "office.log")
KEEP_SNAPS = 10


def use_home(home, official=None):
    """Point every folder at another home (used by the tests)."""
    global HOME, CUSTOM, SNAPS, BACKUPS, MODE_FILE, LOGS, LOG_FILE, OFFICIAL
    HOME, OFFICIAL = home, official or OFFICIAL
    CUSTOM, SNAPS, BACKUPS = (os.path.join(home, x) for x in ("custom-code", "code-snapshots", "custom-backups"))
    MODE_FILE, LOGS = os.path.join(home, "mode.json"), os.path.join(home, "logs")
    LOG_FILE = os.path.join(LOGS, "office.log")
SKIP = {"video-engine", "data", "outputs", "dist", ".git", ".github", ".venv", "__pycache__", "node_modules"}
_lock = threading.Lock()


# ── version + mode ──
def _vfile(root=None):
    try:
        with open(os.path.join(root or OFFICIAL, "packaging", "version.json"), encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def version():
    return _vfile().get("version") or "dev"


def vtuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", str(v or ""))[:4]) or (0,)


def mode_info():
    try:
        with open(MODE_FILE, encoding="utf-8") as f:
            m = json.load(f)
    except Exception:
        m = {}
    m.setdefault("mode", "standard")
    if m["mode"] == "custom" and not os.path.isfile(os.path.join(CUSTOM, "app.py")):
        m["mode"] = "standard"
    return m


def _save_mode(m):
    os.makedirs(HOME, exist_ok=True)
    tmp = MODE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(m, f, indent=1)
    os.replace(tmp, MODE_FILE)


def running_custom():
    return os.path.abspath(store.APP_DIR) == os.path.abspath(CUSTOM)


def started():
    """Called when the office starts: a custom copy that starts fine clears an old "didn't start" note."""
    if running_custom():
        m = mode_info()
        if m.pop("failed", None):
            _save_mode(m)


# ── log (what "Report a problem" can include) ──
def log(text):
    try:
        os.makedirs(LOGS, exist_ok=True)
        if os.path.exists(LOG_FILE) and os.path.getsize(LOG_FILE) > 1_000_000:
            os.replace(LOG_FILE, LOG_FILE + ".1")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write("%s  %s\n" % (datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), text.rstrip()))
    except Exception:
        pass


def log_error(where, exc=None):
    log("ERROR in %s: %s\n%s" % (where, exc, traceback.format_exc() if exc is not None else ""))


# ── custom mode: the owner's own copy of the code ──
def _copy_code(src, dst):
    def ignore(d, names):
        return [n for n in names if n in SKIP or n.endswith(".pyc")]
    shutil.copytree(src, dst, ignore=ignore)


GUIDE = """

## You are editing the owner's own copy (Custom mode)
- This folder is the owner's private copy of GRIT AI Office. They turned on Custom mode so you can change it.
- Their data (agents, departments, brands, settings, videos) is NOT here. Don't go looking for it, and never read
  or print API keys; they live in the computer's password store (Keychain / Credential Manager).
- The video engine is not in this folder (it lives in the data folder as `video-engine`). Ask before changing it.
- After a change, tell the owner to press **Restart the office** in Settings › Developer to see it.
- If it won't start, the office opens the official version instead and offers **Undo** (code snapshots).
- Keep it Python 3.9 compatible and run the tests: `python3 -m unittest discover -s tests` (if tests exist here).
"""


def _write_guides(root):
    base = ""
    p = os.path.join(root, "CLAUDE.md")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            base = f.read()
    text = (base or "# GRIT AI Office: notes for coding agents\n") + GUIDE
    for name in ("CLAUDE.md", "AGENTS.md", "GEMINI.md"):
        with open(os.path.join(root, name), "w", encoding="utf-8") as f:
            f.write(text)


STORE_CUSTOM = ("Developer mode isn't in the Microsoft Store version, because Windows keeps that app's code locked. "
                "With a Developer licence, use the GRIT AI Office download from your grittech.io account.")


def go_custom():
    """Make the owner's copy (or reuse it) and switch on Custom mode. Takes effect after a restart."""
    if runtime.ms_store():
        raise PermissionError(STORE_CUSTOM)
    with _lock:
        m = mode_info()
        if not os.path.isfile(os.path.join(CUSTOM, "app.py")):
            if os.path.exists(CUSTOM):
                _move_aside(CUSTOM, "unfinished")
            tmp = CUSTOM + ".new"
            if os.path.exists(tmp):
                shutil.rmtree(tmp)  # our own half-made copy from an earlier try
            _copy_code(OFFICIAL, tmp)
            if compiled(tmp):  # an installed office carries machine code only: fetch the readable code (Developer licence)
                try:
                    _add_source(tmp)
                except Exception:
                    shutil.rmtree(tmp, ignore_errors=True)
                    raise
            _write_guides(tmp)
            os.replace(tmp, CUSTOM)
            m["base_version"] = version()
        m.update(mode="custom", since=time.strftime("%Y-%m-%d %H:%M"))
        m.pop("failed", None)
        _save_mode(m)
        snapshot("Start of Custom mode")
        return status()


def compiled(root):
    """True when the office in root was built into machine code (the installers): app.py isn't there as text."""
    return not os.path.isfile(os.path.join(root, "app.py")) and bool(glob.glob(os.path.join(root, "app.*.so")) + glob.glob(os.path.join(root, "app.*.pyd")))


def _add_source(root):
    """Put the readable code of this version into the owner's copy: GRIT's server sends it for a Developer licence.
    Each module that arrives replaces its machine-code twin (Python would load the machine code first). The product-key
    modules aren't sent and stay as machine code."""
    from core import license
    fd, tmpzip = tempfile.mkstemp(suffix=".zip")
    os.close(fd)
    try:
        license.developer_source(tmpzip)
        try:
            z = zipfile.ZipFile(tmpzip)
        except zipfile.BadZipFile:
            raise ValueError("The code from GRIT's server didn't arrive whole. Please try again.")
        with z:
            names = [n for n in z.namelist() if not n.endswith("/")]
            if "app.py" not in names:
                raise ValueError("The code from GRIT's server is missing app.py. Please try again or contact support.")
            for n in names:
                if n.startswith("/") or "\\" in n or ".." in n.split("/") or ":" in n:
                    continue
                z.extract(n, root)
                if n.endswith(".py"):
                    base = os.path.join(root, n[:-3])
                    for twin in glob.glob(base + ".*.so") + glob.glob(base + ".*.pyd"):
                        os.remove(twin)
    finally:
        try:
            os.remove(tmpzip)
        except OSError:
            pass


def _move_aside(path, why):
    os.makedirs(BACKUPS, exist_ok=True)
    dst = os.path.join(BACKUPS, "%s %s" % (time.strftime("%Y-%m-%d %H%M%S"), why))
    shutil.move(path, dst)
    return dst


def go_standard():
    """Back to the official code. The custom copy is kept as a backup, never deleted.
    If the office is running from that copy right now, the move happens at the restart (the launcher does it)."""
    with _lock:
        kept = ""
        if os.path.isdir(CUSTOM) and not running_custom():
            kept = _move_aside(CUSTOM, "custom copy")
        _save_mode({"mode": "standard", "since": time.strftime("%Y-%m-%d %H:%M"), "last_backup": kept})
        stamp = os.path.join(HOME, "video-engine", ".app-version")
        if os.path.exists(stamp):
            os.remove(stamp)  # the launcher copies the official video engine files again (downloads stay)
        return dict(status(), backup=kept)


def snapshot(label="Before my agent's changes"):
    if not os.path.isdir(CUSTOM):
        raise RuntimeError("Custom mode is off.")
    os.makedirs(SNAPS, exist_ok=True)
    sid = time.strftime("%Y%m%d-%H%M%S")
    path = os.path.join(SNAPS, sid + ".zip")
    with zipfile.ZipFile(path + ".tmp", "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(".label", label[:80])
        for d, dirs, files in os.walk(CUSTOM):
            dirs[:] = [x for x in dirs if x not in SKIP]
            for n in files:
                if not n.endswith(".pyc"):
                    full = os.path.join(d, n)
                    z.write(full, os.path.relpath(full, CUSTOM))
    os.replace(path + ".tmp", path)
    old = sorted(f for f in os.listdir(SNAPS) if f.endswith(".zip"))[:-KEEP_SNAPS]
    for f in old:  # only our own automatic code snapshots, oldest first
        os.remove(os.path.join(SNAPS, f))
    return sid


def snapshots():
    out = []
    if os.path.isdir(SNAPS):
        for f in sorted((f for f in os.listdir(SNAPS) if f.endswith(".zip")), reverse=True):
            try:
                with zipfile.ZipFile(os.path.join(SNAPS, f)) as z:
                    label = z.read(".label").decode("utf-8", "replace")
            except Exception:
                label = ""
            sid = f[:-4]
            when = datetime.datetime.strptime(sid, "%Y%m%d-%H%M%S").strftime("%d %b %H:%M")
            out.append({"id": sid, "when": when, "label": label})
    return out


def restore(sid):
    """Put the custom copy back to a snapshot. The current state is snapshotted first, so this can be undone too."""
    if not re.fullmatch(r"\d{8}-\d{6}", sid or ""):
        raise ValueError("Unknown snapshot.")
    path = os.path.join(SNAPS, sid + ".zip")
    if not os.path.isfile(path):
        raise ValueError("That snapshot is gone.")
    with _lock:
        snapshot("Before going back to " + sid)
        tmp = CUSTOM + ".restore"
        if os.path.exists(tmp):
            shutil.rmtree(tmp)
        with zipfile.ZipFile(path) as z:
            for n in z.namelist():
                if n == ".label" or n.startswith("/") or ".." in n.split("/"):
                    continue
                z.extract(n, tmp)
        old = CUSTOM + ".old"
        if os.path.exists(old):
            shutil.rmtree(old)
        os.replace(CUSTOM, old)
        os.replace(tmp, CUSTOM)
        shutil.rmtree(old)  # the snapshot taken above holds it
    return status()


# ── coding agents on this computer ──
AGENTS = [  # id, name, kind, how to find it
    ("claude", "Claude Code", "cli", "claude"),
    ("codex", "Codex", "cli", "codex"),
    ("gemini", "Gemini CLI", "cli", "gemini"),
    ("antigravity", "Antigravity", "app", "Antigravity"),
    ("cursor", "Cursor", "app", "Cursor"),
    ("vscode", "VS Code", "app", "Visual Studio Code"),
]


def _which(cmd):
    extra = [os.path.expanduser(p) for p in ("~/.local/bin", "~/.npm-global/bin", "~/.claude/local", "~/.bun/bin",
                                             "/opt/homebrew/bin", "/usr/local/bin", "~/AppData/Roaming/npm")]
    return shutil.which(cmd) or shutil.which(cmd, path=os.pathsep.join(extra))


def _app_path(name):
    if IS_MAC:
        for root in ("/Applications", os.path.expanduser("~/Applications")):
            p = os.path.join(root, name + ".app")
            if os.path.isdir(p):
                return p
    elif IS_WIN:
        exe = {"Antigravity": "Antigravity", "Cursor": "Cursor", "Visual Studio Code": "Code"}[name]
        for root in (os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs"), os.environ.get("ProgramFiles", "")):
            for sub in (name, exe, "Microsoft VS Code" if exe == "Code" else exe):
                p = os.path.join(root, sub, exe + ".exe")
                if root and os.path.isfile(p):
                    return p
    return None


def agents():
    out = []
    for aid, name, kind, find in AGENTS:
        where = _which(find) if kind == "cli" else _app_path(find)
        out.append({"id": aid, "name": name, "kind": kind, "found": bool(where)})
    return out


def open_agent(aid):
    """Open the owner's agent on their custom copy: a terminal for command-line agents, the app for editors."""
    if mode_info()["mode"] != "custom":
        raise RuntimeError("Turn on Custom mode first.")
    spec = next((a for a in AGENTS if a[0] == aid), None)
    if not spec:
        raise ValueError("Unknown agent.")
    snapshot("Before " + spec[1])
    m = mode_info()
    m["agent"] = aid
    _save_mode(m)
    if spec[2] == "app":
        p = _app_path(spec[3])
        if not p:
            raise RuntimeError("%s isn't installed on this computer." % spec[1])
        if IS_MAC:
            subprocess.Popen(["open", "-a", p, CUSTOM])
        else:
            subprocess.Popen([p, CUSTOM])
        return {"ok": True, "how": "app"}
    cmd = spec[3]
    if IS_MAC:
        line = "cd %s && %s" % (_sh(CUSTOM), cmd)
        subprocess.Popen(["osascript", "-e", 'tell application "Terminal" to do script "%s"' % line.replace("\\", "\\\\").replace('"', '\\"'),
                          "-e", 'tell application "Terminal" to activate'])
    elif IS_WIN:
        subprocess.Popen('start "Your AI agent" cmd /k "cd /d "%s" && %s"' % (CUSTOM, cmd), shell=True)
    else:
        term = shutil.which("x-terminal-emulator") or shutil.which("gnome-terminal")
        if not term:
            raise RuntimeError("Open a terminal in %s and run %s" % (CUSTOM, cmd))
        subprocess.Popen([term, "--", "bash", "-c", "cd %s && %s; exec bash" % (_sh(CUSTOM), cmd)])
    return {"ok": True, "how": "terminal"}


def _sh(p):
    return "'" + p.replace("'", "'\\''") + "'"


# ── updates ──
UPDATE = {"checked": 0, "latest": None, "error": ""}


def update_url():
    return os.environ.get("AI_OFFICE_UPDATE_URL") or _vfile().get("update_url") or ""


def check_updates(force=False):
    if not force and time.time() - UPDATE["checked"] < 6 * 3600:
        return UPDATE
    url = update_url()
    UPDATE["checked"] = time.time()
    if runtime.ms_store():  # the Microsoft Store installs updates for its version
        UPDATE.update(latest=None, error="")
        return UPDATE
    if not url:
        UPDATE.update(latest=None, error="No update address set.")
        return UPDATE
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "GRIT-AI-Office/" + version()})
        with urllib.request.urlopen(req, timeout=12) as r:
            data = json.loads(r.read(200_000).decode("utf-8"))
        UPDATE.update(latest=data if isinstance(data, dict) and data.get("version") else None, error="")
    except Exception as e:
        UPDATE.update(error="Couldn't check for updates (%s)." % (str(e)[:80] or "offline"))
    return UPDATE


def download_link(latest):
    d = (latest or {}).get("downloads") or {}
    if IS_MAC:
        key = "mac_arm64" if platform.machine() in ("arm64", "aarch64") else "mac_x86_64"
    elif IS_WIN:
        key = "windows"
    else:
        key = ""
    return d.get(key) or (latest or {}).get("page") or ""


# ── installing an update inside the app: download, check, swap, restart ──
INSTALL = {"state": "", "done": 0, "total": 0, "error": ""}  # state: downloading · ready · restarting · error


def app_bundle():
    """The installed app this office runs from: the .app on a Mac, the install folder on Windows. "" when it runs from source."""
    if IS_MAC:
        p = os.path.abspath(OFFICIAL)
        while p and os.path.dirname(p) != p and not p.endswith(".app"):  # stops at the top of any drive
            p = os.path.dirname(p)
        return p if p.endswith(".app") and os.path.isdir(os.path.join(p, "Contents")) else ""
    if IS_WIN:
        root = os.path.dirname(os.path.abspath(OFFICIAL))  # {app}\app → {app}
        return root if os.path.isfile(os.path.join(root, "python", "pythonw.exe")) else ""
    return ""


def can_install():
    return bool(app_bundle()) and mode_info()["mode"] != "custom" and not runtime.ms_store()


def _expected_hash(latest):
    key = {"mac": "mac_arm64" if platform.machine() in ("arm64", "aarch64") else "mac_x86_64", "win": "windows"}["mac" if IS_MAC else "win"]
    return ((latest or {}).get("sha256") or {}).get(key, "")


def install_update():
    """Start downloading the new version in the background. The app swaps itself in and restarts when it's ready."""
    if INSTALL["state"] in ("downloading", "restarting"):
        return INSTALL
    latest = UPDATE.get("latest")
    link = download_link(latest) if latest and vtuple(latest["version"]) > vtuple(version()) else ""
    if not link or not link.startswith("https://") or not can_install():
        INSTALL.update(state="error", error="This copy can't update itself. Download the new version from grittech.io.")
        return INSTALL
    INSTALL.update(state="downloading", done=0, total=0, error="")
    threading.Thread(target=_install, args=(latest, link), daemon=True).start()
    return INSTALL


def _install(latest, link):
    import hashlib
    try:
        folder = os.path.join(HOME, "updates")
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, link.rsplit("/", 1)[-1] or ("update.dmg" if IS_MAC else "setup.exe"))
        h = hashlib.sha256()
        req = urllib.request.Request(link, headers={"User-Agent": "GRIT-AI-Office/" + version()})
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            INSTALL["total"] = int(r.headers.get("Content-Length") or 0)
            while True:
                chunk = r.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
                h.update(chunk)
                INSTALL["done"] += len(chunk)
        want = _expected_hash(latest)
        if want and h.hexdigest() != want.lower():
            raise RuntimeError("the download didn't match the published file, so it wasn't installed")
        if INSTALL["total"] and INSTALL["done"] < INSTALL["total"]:
            raise RuntimeError("the download stopped early")
        script = _prepare_mac(path, folder) if IS_MAC else _prepare_windows(path, folder)
        log("Update %s downloaded; restarting to install it" % latest.get("version"))
        INSTALL["state"] = "ready"
        threading.Timer(2.5, _swap_and_exit, args=(script,)).start()  # the window shows "Restarting…" first
    except Exception as e:
        log_error("update", e)
        INSTALL.update(state="error", error="Couldn't install the update: %s." % (str(e)[:160] or "unknown problem"))


def _prepare_mac(dmg, folder):
    """Copy the new app out of the disk image next to the current one now, so the swap after quitting is instant."""
    dest = app_bundle()
    new = dest + ".new"
    mnt = os.path.join(folder, "mnt")
    os.makedirs(mnt, exist_ok=True)
    subprocess.run(["hdiutil", "attach", "-nobrowse", "-readonly", "-noautoopen", "-mountpoint", mnt, dmg],
                   check=True, capture_output=True, timeout=180)
    try:
        apps = [x for x in os.listdir(mnt) if x.endswith(".app")]
        if not apps:
            raise RuntimeError("the download has no app inside")
        shutil.rmtree(new, ignore_errors=True)
        r = subprocess.run(["ditto", os.path.join(mnt, apps[0]), new], capture_output=True, timeout=600)
        if r.returncode:
            raise RuntimeError("couldn't copy the new version into %s (%s)" % (os.path.dirname(dest), (r.stderr or b"").decode("utf-8", "ignore")[:80].strip()))
    finally:
        subprocess.run(["hdiutil", "detach", mnt, "-quiet", "-force"], capture_output=True, timeout=60)
    subprocess.run(["xattr", "-dr", "com.apple.quarantine", new], capture_output=True, timeout=60)
    script = os.path.join(folder, "swap.sh")
    q = lambda x: "'" + x.replace("'", "'\\''") + "'"
    with open(script, "w") as f:
        f.write("#!/bin/sh\n# GRIT AI Office update: wait for the office to close, put the new version in place, start it again\n"
                "P=%d; n=0\n"
                "while kill -0 $P 2>/dev/null && [ \"$(ps -o stat= -p $P | cut -c1)\" != Z ] && [ $n -lt 200 ]; do sleep 0.3; n=$((n+1)); done\n"
                "DEST=%s; NEW=%s; OLD=\"$DEST.old\"\n"
                "rm -rf \"$OLD\"\n"
                "if mv \"$DEST\" \"$OLD\" && mv \"$NEW\" \"$DEST\"; then rm -rf \"$OLD\"; else [ -d \"$DEST\" ] || mv \"$OLD\" \"$DEST\"; fi\n"
                "exec \"$DEST/Contents/Resources/python/bin/python3\" \"$DEST/Contents/Resources/app/packaging/launcher.py\" --restart\n"
                % (os.getpid(), q(dest), q(new)))
    os.chmod(script, 0o755)
    return ["/bin/sh", script]


def _prepare_windows(setup, folder):
    root = app_bundle()
    script = os.path.join(folder, "swap.ps1")
    q = lambda x: "'" + x.replace("'", "''") + "'"
    with open(script, "w", encoding="utf-8") as f:
        f.write("# GRIT AI Office update: wait for the office to close, install the new version quietly, start it again\n"
                "Wait-Process -Id %d -ErrorAction SilentlyContinue\n"
                "Start-Sleep -Milliseconds 500\n"
                "Start-Process -FilePath %s -ArgumentList '/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/CLOSEAPPLICATIONS' -Wait\n"
                "Start-Process -FilePath %s -ArgumentList ('\"' + %s + '\"'),'--restart' -WorkingDirectory %s\n"
                % (os.getpid(), q(setup), q(os.path.join(root, "python", "pythonw.exe")),
                   q(os.path.join(root, "app", "packaging", "launcher.py")), q(os.path.join(root, "app"))))
    return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File", script]


def _swap_and_exit(cmd):
    INSTALL["state"] = "restarting"
    kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "cwd": HOME}
    if IS_WIN:
        kw["creationflags"] = 0x00000008 | 0x00000200 | 0x08000000  # detached, own group, no console window
    else:
        kw["start_new_session"] = True
    subprocess.Popen(cmd, **kw)
    threading.Timer(0.4, lambda: os._exit(0)).start()


def keep_checking():
    """The office stays open for days (scheduled teams), so look for a new version every few hours, not only at start."""
    shutil.rmtree(os.path.join(HOME, "updates"), ignore_errors=True)  # the last update's download, once it's installed
    while True:
        check_updates()
        time.sleep(3 * 3600 + 60)


def _developer_allowed():
    try:
        from core import license
        return license.developer_allowed()
    except Exception:
        return False


def status():
    m = mode_info()
    latest = UPDATE.get("latest")
    newer = bool(latest and vtuple(latest["version"]) > vtuple(version()))
    return {
        "version": version(), "mode": m["mode"], "since": m.get("since", ""), "agent": m.get("agent", ""),
        "running_custom": running_custom(), "failed": m.get("failed", ""), "base_version": m.get("base_version", ""),
        "custom_folder": CUSTOM if m["mode"] == "custom" else "", "snapshots": snapshots() if m["mode"] == "custom" else [],
        "agents": agents(), "update": {"available": newer, "version": (latest or {}).get("version", ""),
                                        "notes": (latest or {}).get("notes", ""), "link": download_link(latest) if newer else "",
                                        "error": UPDATE.get("error", ""), "checked": bool(UPDATE.get("checked")),
                                        "can_install": can_install(), "install": dict(INSTALL)},
        "support_email": _vfile().get("support_email") or "",
        "buy_url": _vfile().get("buy_url") or "https://grittech.io",
        "developer_allowed": _developer_allowed(),
        "ms_store": runtime.ms_store(),
    }


# ── restart (used after the agent changed the code, or after switching modes) ──
def restart():
    launcher = os.environ.get("AI_OFFICE_LAUNCHER")
    if launcher:
        args = [sys.executable, launcher, "--restart"]
    elif os.path.isfile(os.path.join(store.APP_DIR, "app.py")):
        args = [sys.executable, os.path.join(store.APP_DIR, "app.py"), "--no-window", "--wait-free"]
    else:  # built into machine code: start the app module itself
        args = [sys.executable, "-c", "import sys; sys.path.insert(0, %r); sys.argv = ['app', '--no-window', '--wait-free']; "
                "import app; app.main()" % store.APP_DIR]
    kw = {"cwd": OFFICIAL, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if IS_WIN:
        kw["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    subprocess.Popen(args, **kw)
    threading.Timer(0.4, lambda: os._exit(0)).start()


# ── report a problem ──
SECRET = re.compile(r"(AIza[0-9A-Za-z_\-]{20,}|gsk_[0-9A-Za-z]{20,}|sk-[0-9A-Za-z_\-]{20,}|ghp_[0-9A-Za-z]{20,}|"
                    r"(?i:(?:api[_-]?key|token|password|secret)\s*[=:]\s*)\S+|[0-9a-f]{32,}|[0-9A-Za-z+/]{40,}={0,2})")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")


def scrub(text):
    text = SECRET.sub("[hidden]", text or "")
    text = EMAIL.sub("[email]", text)
    home = os.path.expanduser("~")
    return text.replace(home, "~") if home and len(home) > 3 else text


def _tail(path, n):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.readlines()[-n:]
    except Exception:
        return []


def report_details():
    """The technical part of a problem report, already cleaned. Shown to the owner before anything is sent."""
    s = store.settings()
    m = mode_info()
    errs = [r for r in store.load("runs", [])[:40] if r.get("status") == "error"][:5]
    lines = ["GRIT AI Office %s (%s mode%s)" % (version(), m["mode"], ", running the official copy after a failed start" if m.get("failed") and not running_custom() else ""),
             "System: %s %s, %s, Python %s" % (platform.system(), platform.release(), platform.machine(), platform.python_version()),
             "Model: %s · Internet search: %s · Departments: %d · Agents: %d" % (s.get("model"), "on" if s.get("internet") else "off",
                                                                                len(store.departments()), len(store.bots()))]
    if errs:
        lines.append("\nRecent errors:")
        lines += ["- %s · %s: %s" % (r.get("time", ""), r.get("bot_name") or r.get("bot", ""), str(r.get("error") or r.get("summary") or "")[:300]) for r in errs]
    tail = _tail(LOG_FILE, 120)
    if tail:
        lines.append("\nLog (last lines):")
        lines += [x.rstrip("\n") for x in tail]
    return scrub("\n".join(lines))


def save_report(what, contact="", include=True):
    what = (what or "").strip()
    if len(what) < 5:
        raise ValueError("Tell us what happened first.")
    body = "WHAT HAPPENED\n%s\n\nREPLY TO\n%s\n" % (what, contact.strip() or "(not given)")
    if include:
        body += "\nTECHNICAL DETAILS\n" + report_details() + "\n"
    folder = os.path.join(os.path.expanduser("~"), "Desktop")
    folder = folder if os.path.isdir(folder) else os.path.expanduser("~")
    path = os.path.join(folder, "GRIT AI Office problem report %s.txt" % time.strftime("%Y-%m-%d %H%M"))
    with open(path, "w", encoding="utf-8") as f:
        f.write(body)
    to = _vfile().get("support_email") or ""
    short = "%s\n\n(The full report is saved on my computer as: %s. I've attached it.)\n\nVersion %s, %s, %s mode" % (
        what[:900], os.path.basename(path), version(), platform.system(), mode_info()["mode"])
    import urllib.parse
    mail = ("mailto:%s?subject=%s&body=%s" % (to, urllib.parse.quote("GRIT AI Office problem: " + what[:60]),
                                              urllib.parse.quote(short))) if to else ""
    log("Problem report saved: " + os.path.basename(path))
    return {"path": path, "mailto": mail, "to": to}
