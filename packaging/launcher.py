"""GRIT AI Office — what the installed app runs (Mac .app and Windows shortcut).

1. Puts the office's data in the user's own app-data folder (the app's folder can be read-only).
2. Copies the video engine there the first time (and after an update), so videos can be made.
3. Puts the app's own Node.js on PATH and sends extra Python packages to the data folder.
4. Starts the office, then opens its window:
     Windows  → Microsoft Edge in app mode (always there on Windows 10/11; voice input works)
     Mac      → Chrome / Edge / Brave in app mode if installed, else a native window (pywebview), else Safari
   If the office is already running, it just opens the window again. If the one running is a different version (an
   older office left running when a new version was installed), it is stopped and the installed version starts.
5. Custom mode (the owner's AI agent may change the code): runs the owner's copy instead. If that copy doesn't
   start, it opens the official version and says so, so a bad change can never lock the owner out.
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


def version(root=None):
    try:
        return json.load(open(os.path.join(root or APP, "packaging", "version.json")))["version"]
    except Exception:
        return "dev"


def prepare():
    data = data_dir()
    os.makedirs(data, exist_ok=True)
    os.environ.setdefault("AI_OFFICE_DATA", os.path.join(data, "data"))
    os.environ.setdefault("AI_OFFICE_HOME", data)
    os.environ["AI_OFFICE_OFFICIAL"] = APP
    os.environ["AI_OFFICE_LAUNCHER"] = os.path.abspath(__file__)
    if sys.stdout is None or not sys.stdout.isatty():  # no console (installed app): keep the output for problem reports
        logs = os.path.join(data, "logs")
        os.makedirs(logs, exist_ok=True)
        out = os.path.join(logs, "output.log")
        if os.path.exists(out) and os.path.getsize(out) > 1_000_000:
            os.replace(out, out + ".1")
        sys.stdout = sys.stderr = open(out, "a", buffering=1, encoding="utf-8")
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


def running_office():
    """(version, token) of the office already running on the port; version is "" for offices too old to say, and
    None when what's on the port isn't an office (or doesn't answer)."""
    import re
    import urllib.request
    try:
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open("http://127.0.0.1:%d/" % PORT, timeout=4) as r:
            v = r.headers.get("X-Grit-Version") or ""
            page = r.read(400_000).decode("utf-8", "ignore")
    except Exception:
        return None, ""
    m = re.search(r'GRIT_TOKEN = "([^"]+)"', page)
    return (v, m.group(1)) if m else (None, "")


def stop_office(token):
    """Ask the running office to quit (Settings › Quit does the same); on a Mac, end it if it doesn't. True when gone."""
    import urllib.request
    try:
        req = urllib.request.Request("http://127.0.0.1:%d/api/quit" % PORT, data=b"{}", method="POST",
                                     headers={"Content-Type": "application/json", "X-Grit-Token": token})
        urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req, timeout=4).read()
    except Exception:
        pass
    for _ in range(50):
        if not running():
            return True
        time.sleep(0.2)
    if not IS_WIN:
        try:
            pids = subprocess.run(["lsof", "-nP", "-t", "-iTCP:%d" % PORT, "-sTCP:LISTEN"], capture_output=True,
                                  text=True, timeout=10).stdout.split()
            for pid in pids:
                os.kill(int(pid), 15)
        except Exception:
            pass
        for _ in range(50):
            if not running():
                return True
            time.sleep(0.2)
    return not running()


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


def custom_code():
    """The owner's own copy when Custom mode is on, else None."""
    data = data_dir()
    try:
        mode = json.load(open(os.path.join(data, "mode.json"))).get("mode")
    except Exception:
        mode = "standard"
    code = os.path.join(data, "custom-code")
    return code if mode == "custom" and os.path.isfile(os.path.join(code, "app.py")) else None


def keep_old_custom():
    """Standard mode with a custom copy still there (the owner pressed Return to Standard): keep it as a backup."""
    data = data_dir()
    code = os.path.join(data, "custom-code")
    if os.path.isdir(code) and custom_code() is None and not running():
        backups = os.path.join(data, "custom-backups")
        os.makedirs(backups, exist_ok=True)
        try:
            shutil.move(code, os.path.join(backups, time.strftime("%Y-%m-%d %H%M%S") + " custom copy"))
        except OSError as e:
            print("Couldn't move the old custom copy:", e, flush=True)


def mark_failed(why):
    path = os.path.join(data_dir(), "mode.json")
    try:
        m = json.load(open(path))
        m["failed"] = time.strftime("%Y-%m-%d %H:%M") + " · " + why
        json.dump(m, open(path, "w"), indent=1)
    except Exception:
        pass


def start_custom(code):
    """Run the owner's copy as its own process. Returns it once it answers, or None if it didn't start."""
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([os.environ["PIP_TARGET"], code])
    p = subprocess.Popen([sys.executable, os.path.join(code, "app.py"), "--no-window"], cwd=code, env=env,
                         stdout=sys.stdout if sys.stdout and not sys.stdout.isatty() else None, stderr=subprocess.STDOUT)
    for _ in range(150):  # up to 30 s
        if running():
            return p
        if p.poll() is not None:
            break
        time.sleep(0.2)
    if p.poll() is None:
        p.kill()
    print("Custom copy didn't start; opening the official version.", flush=True)
    mark_failed("your custom copy didn't start")
    return None


def main():
    prepare()
    url = "http://127.0.0.1:%d/" % PORT
    restart = "--restart" in sys.argv
    if restart:  # the office asked to restart itself: wait for the old one to close
        for _ in range(75):
            if not running():
                break
            time.sleep(0.2)
    if running() and not restart:
        # An office left running from before an update would keep its old code while showing the new screens
        # (buttons that answer "404"). If it's a different version from the one installed, replace it.
        v, token = running_office()
        if v is not None and v != version(custom_code()):
            stop_office(token)
    if running():  # already open: show the window again
        if not open_window(url):
            webbrowser.open(url)
        return
    keep_old_custom()
    has_window = restart and any(os.path.isfile(x) for x in browsers() if x)  # the app-mode window reconnects by itself
    code = custom_code()
    child = start_custom(code) if code else None
    if child is not None:
        if not has_window:
            open_window(url) or webbrowser.open(url)
        child.wait()
        return
    sys.argv = [sys.argv[0], "--no-window"]
    import app  # noqa: E402  (the office server)
    server = threading.Thread(target=app.main, daemon=True)
    server.start()
    for _ in range(100):
        if running():
            break
        time.sleep(0.2)
    if has_window:
        server.join()
        return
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
