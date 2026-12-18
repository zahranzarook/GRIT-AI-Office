"""Where things live and how programs are found, on Mac and Windows (and Linux for development).

The installed app (packaging/launcher.py) sets these before the office starts:
  AI_OFFICE_DATA          the office's data folder (settings, database, logs) in the user's own app-data folder
  AI_OFFICE_VIDEO_ENGINE  a writable copy of the video engine (the app's own folder may be read-only)
  AI_OFFICE_RUNTIME       the app's bundled tools (Node.js) — added to PATH for every program the office runs
  PIP_TARGET              where extra Python packages go when a feature installs them on first use
Run from a plain folder (development, install.sh), none are set and everything sits next to the app."""
import glob
import os
import shutil
import subprocess
import sys

IS_MAC = sys.platform == "darwin"
IS_WIN = os.name == "nt"
APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


_STORE = {}
STORE_NOTE = "This isn't in the Microsoft Store version of GRIT AI Office."


def ms_store():
    """True in the Microsoft Store version (an MSIX package). Windows keeps that app's folder read-only and the Store
    installs its updates, so the office doesn't update itself, change its own code, install Python packages or run
    other programs' installers there. The Store build marks itself in packaging/version.json ("channel": "msstore");
    a copy running from Windows' packaged-apps folder counts too."""
    if "ms" not in _STORE:
        import json
        try:
            with open(os.path.join(APP_DIR, "packaging", "version.json"), encoding="utf-8") as f:
                channel = json.load(f).get("channel", "")
        except Exception:
            channel = ""
        _STORE["ms"] = channel == "msstore" or (IS_WIN and "\\windowsapps\\" in APP_DIR.lower())
    return _STORE["ms"]


def runtime_dirs():
    """Folders with the app's own tools (bundled Node.js), then the usual places people install them."""
    out = []
    rt = os.environ.get("AI_OFFICE_RUNTIME") or os.path.join(APP_DIR, "runtime")
    if IS_WIN:
        out += [os.path.join(rt, "node"), os.path.join(rt, "bin")]
        appdata = os.environ.get("APPDATA", "")
        out += [os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "nodejs")]
        if appdata:
            out.append(os.path.join(appdata, "npm"))
    else:
        out += [os.path.join(rt, "node", "bin"), os.path.join(rt, "bin"), "/opt/homebrew/bin", "/usr/local/bin"]
        out += sorted(glob.glob(os.path.expanduser("~/.nvm/versions/node/*/bin")), reverse=True)[:1]
        out += [os.path.expanduser("~/.volta/bin"), os.path.expanduser("~/.local/bin")]
    return out


def env(extra=()):
    """The environment for programs the office runs: its tools first on PATH (works on every OS)."""
    e = dict(os.environ)
    dirs = [d for d in list(extra) + runtime_dirs() if d and os.path.isdir(d)]
    e["PATH"] = os.pathsep.join(dirs + [e.get("PATH", "")])
    return e


def which(name, extra=()):
    return shutil.which(name, path=env(extra)["PATH"])


def patch_windows():
    """Windows only: let every program call find npm/npx (they are .cmd files) and run without a console window."""
    if not IS_WIN or getattr(subprocess.Popen, "_ai_office", False):
        return
    original = subprocess.Popen.__init__

    def init(self, args, *a, **kw):
        if isinstance(args, (list, tuple)) and args and not kw.get("shell"):
            first = str(args[0])
            if not os.path.isabs(first):
                path = (kw.get("env") or env()).get("PATH")
                found = shutil.which(first, path=path)
                if found:
                    args = [found] + list(args[1:])
        if not kw.get("creationflags"):
            kw["creationflags"] = 0x08000000  # CREATE_NO_WINDOW
        return original(self, args, *a, **kw)

    subprocess.Popen.__init__ = init
    subprocess.Popen._ai_office = True


def open_path(target, reveal=False):
    """Open a file or folder in the computer's own app (reveal = show it selected in Finder / Explorer)."""
    try:
        if IS_MAC:
            subprocess.run(["open", "-R", target] if reveal else ["open", target], check=True, capture_output=True, timeout=30)
        elif IS_WIN:
            if reveal:
                subprocess.Popen(["explorer", "/select,", os.path.normpath(target)])
            else:
                os.startfile(os.path.normpath(target))  # noqa  (Windows only)
        else:
            subprocess.run(["xdg-open", os.path.dirname(target) if reveal else target], check=True, capture_output=True, timeout=30)
        return True
    except Exception:
        return False
