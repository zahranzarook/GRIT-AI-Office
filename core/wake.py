"""'Hey GRIT' wake word — server side.

The listening itself runs in the GRIT window (ui/app.js + ui/vendor/vosk.js, offline Vosk in WebAssembly), because
Chrome already has the Mac's microphone permission; a background Python process gets only silence from macOS.
This file just prepares the small English voice model once (~40 MB) as ui/vendor/wake-model.tar.gz, and focuses
the window + plays the chime when the page hears "Hey GRIT". Setting: wake_word.
"""
import os
import subprocess
import sys
import tarfile
import threading
import time
import urllib.request
import zipfile

from . import store

MODEL_NAME = "vosk-model-small-en-us-0.15"
MODEL_URL = "https://alphacephei.com/vosk/models/%s.zip" % MODEL_NAME
MODEL_DIR = os.path.join(store.DATA_DIR, MODEL_NAME)
ARCHIVE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ui", "vendor", "wake-model.tar.gz")
CHIME = "/System/Library/Sounds/Tink.aiff"
LOG = os.path.join(store.DATA_DIR, "wake.log")

STATE = {"status": "off", "error": ""}
focus_window = None          # set by app.py: brings the GRIT window to the front (or reopens it)
_started = False


def _log(msg):
    try:
        with open(LOG, "a") as f:
            f.write(time.strftime("%H:%M:%S ") + msg + "\n")
    except Exception:
        pass


def _set(status, error=""):
    if STATE.get("status") != status or STATE.get("error") != error:
        _log(status + (": " + error if error else ""))
    STATE.update(status=status, error=error)


def _prepare():
    try:
        if not os.path.isdir(MODEL_DIR):
            _set("downloading")
            zpath = MODEL_DIR + ".zip"
            urllib.request.urlretrieve(MODEL_URL, zpath)
            with zipfile.ZipFile(zpath) as z:
                z.extractall(store.DATA_DIR)
            os.remove(zpath)
        if not os.path.exists(ARCHIVE):
            _set("preparing")
            os.makedirs(os.path.dirname(ARCHIVE), exist_ok=True)
            tmp = ARCHIVE + ".part"
            with tarfile.open(tmp, "w:gz", compresslevel=1) as t:
                t.add(MODEL_DIR, arcname=MODEL_NAME)
            os.replace(tmp, ARCHIVE)
        _set("ready")
    except Exception as e:
        _set("error", "Couldn't get the voice model: %s" % str(e)[:160])


def heard():
    """The page heard 'Hey GRIT': chime + bring the window forward."""
    if os.path.exists(CHIME):
        subprocess.Popen(["afplay", CHIME], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if focus_window:
        try:
            focus_window()
        except Exception:
            pass
    _log("heard Hey GRIT")


def start():
    global _started
    if _started:
        return
    _started = True
    threading.Thread(target=_prepare, daemon=True, name="wake-model").start()
