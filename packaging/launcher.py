"""GRIT AI Office — what the installed app runs (Mac .app and Windows shortcut).

1. Puts the office's data in the user's own app-data folder (the app's folder can be read-only).
2. Copies the video engine there the first time (and after an update), so videos can be made.
3. Puts the app's own Node.js on PATH and sends extra Python packages to the data folder.
4. Starts the office, then opens its window:
     Windows  → Microsoft Edge in app mode (always there on Windows 10/11; voice input works)
     Mac      → Chrome / Edge / Brave in app mode if installed, else a native window (pywebview), else Safari
   If the office is already running, it just opens the window again.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.dirname(HERE)  # the app's code: app.py, core/, ui/, video-engine/
RES = os.path.dirname(APP)   # the bundle's resources: python/, runtime/, app/
IS_MAC, IS_WIN = sys.platform == "darwin", os.name == "nt"
PORT = int(os.environ.get("AI_OFFICE_PORT", "8790"))
NAME = "GRIT AI Office"


def data_dir():
    if IS_MAC:
        return os.path.expanduser("~/Library/Application Support/" + NAME)
    if IS_WIN:
        return os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~"), NAME)
    return os.path.expanduser("~/.local/share/grit-ai-office")


def version():
    try:
        return json.load(open(os.path.join(APP, "packaging", "version.json")))["version"]
    except Exception:
        return "dev"


def prepare():
    data = data_dir()
    os.makedirs(data, exist_ok=True)
    os.environ.setdefault("AI_OFFICE_DATA", os.path.join(data, "data"))
    os.environ.setdefault("AI_OFFICE_PORT", str(PORT))
    runtime = os.path.join(RES, "runtime")
    if os.path.isdir(runtime):
        os.environ.setdefault("AI_OFFICE_RUNTIME", runtime)
    # extra Python packages (installed by features on first use) live in the data folder
    pylib = os.path.join(data, "pylib")
    os.makedirs(pylib, exist_ok=True)
    os.environ["PIP_TARGET"] = pylib
    os.environ["PIP_DISABLE_PIP_VERSION_CHECK"] = "1"
    os.environ["PYTHONPATH"] = os.pathsep.join([pylib, APP] + [p for p in os.environ.get("PYTHONPATH", "").split(os.pathsep) if p])
    sys.path[:0] = [pylib, APP]
    # the video engine: a writable copy in the data folder, refreshed when the app is updated
    src = os.path.join(APP, "video-engine")
    dst = os.path.join(data, "video-engine")
    stamp = os.path.join(dst, ".app-version")
    if os.path.isdir(src):
        current = open(stamp).read().strip() if os.path.exists(stamp) else ""
        if current != version():
            for item in os.listdir(src):  # update the engine's files, keep its downloaded parts (node_modules)
                if item in ("node_modules", "out"):
                    continue
                s, d = os.path.join(src, item), os.path.join(dst, item)
                if os.path.isdir(s):
                    shutil.copytree(s, d, dirs_exist_ok=True)
                else:
                    os.makedirs(dst, exist_ok=True)
                    shutil.copy2(s, d)
            os.makedirs(dst, exist_ok=True)
            open(stamp, "w").write(version())
        os.environ.setdefault("AI_OFFICE_VIDEO_ENGINE", dst)
    os.chdir(APP)


def running():
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=0.5):
            return True
    except OSError:
        return False


def browsers():
    if IS_WIN:
        pf = [os.environ.get(k, "") for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")]
        return [os.path.join(p, *rel) for p in pf if p for rel in (("Microsoft", "Edge", "Application", "msedge.exe"),
                                                                    ("Google", "Chrome", "Application", "chrome.exe"))]
    if IS_MAC:
        return [os.path.join(root, app) for root in ("/Applications", os.path.expanduser("~/Applications")) for app in (
            "Google Chrome.app/Contents/MacOS/Google Chrome", "Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
            "Brave Browser.app/Contents/MacOS/Brave Browser")]
    return [shutil.which(x) or "" for x in ("google-chrome", "chromium", "microsoft-edge")]


def open_window(url):
    """Returns the window process (app-mode browser) or None when it used another way."""
    profile = os.path.join(data_dir(), "window")
    for exe in browsers():
        if exe and os.path.isfile(exe):
            try:
                return subprocess.Popen([exe, "--app=" + url, "--user-data-dir=" + profile, "--window-size=460,820",
                                         "--no-first-run", "--no-default-browser-check", "--autoplay-policy=no-user-gesture-required"])
            except OSError:
                continue
    return None


def main():
    prepare()
    url = "http://127.0.0.1:%d/" % PORT
    if running():  # already open: show the window again
        if not open_window(url):
            webbrowser.open(url)
        return
    sys.argv = [sys.argv[0], "--no-window"]
    import app  # noqa: E402  (the office server)
    server = threading.Thread(target=app.main, daemon=True)
    server.start()
    for _ in range(100):
        if running():
            break
        time.sleep(0.2)
    win = open_window(url)
    if win is not None:
        # The office keeps running after the window closes (scheduled teams need it). Quit from Settings.
        server.join()
        return
    if IS_MAC:
        try:
            import webview  # pywebview: a native window when no Chromium browser is installed
            webview.create_window(NAME, url, width=460, height=820, min_size=(380, 600))
            webview.start()
            return  # closing the native window quits the office
        except Exception:
            pass
    webbrowser.open(url)
    server.join()


if __name__ == "__main__":
    main()
