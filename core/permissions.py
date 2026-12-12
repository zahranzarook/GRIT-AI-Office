"""Folder access: which folders the team may open and save files in.

The owner picks one of two ways in Settings › Folders (and later in the setup wizard):
- "chosen" (default): the office's own folder plus any folders the owner chooses or creates.
- "all": any folder on this computer, so the team can create and edit files wherever the owner asks.

Every file action by an agent goes through allowed()/require() on the server; the UI is never the only check.
"""
import os
import subprocess
import sys

from . import db, store

IS_MAC = sys.platform == "darwin"
IS_WIN = sys.platform.startswith("win")
MODES = ("chosen", "all")


def mode():
    m = store.settings().get("folder_access") or "chosen"
    return m if m in MODES else "chosen"


def set_mode(m):
    if m not in MODES:
        raise ValueError("Unknown folder access option.")
    store.save_settings({"folder_access": m})
    db.audit("owner", "folders.mode", m)
    return m


def _real(p):
    return os.path.realpath(os.path.expanduser(str(p or "").strip()))


def workspace():
    """The office's own folder: always available to the team."""
    os.makedirs(store.STUDIO_DIR, exist_ok=True)
    return _real(store.STUDIO_DIR)


def folders():
    """[{id, path, access, builtin, exists}] — the office folder first, then the owner's folders."""
    out = [{"id": 0, "path": workspace(), "access": "readwrite", "builtin": True, "exists": True}]
    with db.lock():
        rows = db.conn().execute("SELECT id, path, access FROM authorized_folders ORDER BY added_at").fetchall()
    for r in rows:
        out.append({"id": r[0], "path": r[1], "access": r[2], "builtin": False, "exists": os.path.isdir(r[1])})
    return out


def _inside(path, folder):
    return path == folder or path.startswith(folder.rstrip(os.sep) + os.sep)


def allowed(path, write=False):
    """May the team use this path? (write=True: create or change files there)."""
    if not path:
        return False
    if mode() == "all":
        return True
    p = _real(path)
    for f in folders():
        if _inside(p, f["path"]) and (f["access"] == "readwrite" or not write):
            return True
    return False


def require(path, write=False):
    """Raise a friendly error when the path isn't one of the office's folders."""
    if not allowed(path, write):
        name = os.path.basename(_real(path).rstrip(os.sep)) or path
        raise PermissionError("“%s” isn't one of your office's folders yet. Add it in Settings › Folders "
                              "(or choose “All folders”), then try again." % name)
    return _real(path)


def add(path, access="readwrite"):
    if access not in ("read", "readwrite"):
        raise ValueError("Access must be read or readwrite.")
    p = _real(path)
    if not p or not os.path.isdir(p):
        raise ValueError("That folder doesn't exist.")
    if p in (os.sep, _real("~")) or (IS_WIN and len(p) <= 3):
        raise ValueError("Choose a specific folder, or pick “All folders” instead.")
    with db.transaction() as c:
        c.execute("INSERT INTO authorized_folders(path, access, added_at) VALUES (?, ?, ?) "
                  "ON CONFLICT(path) DO UPDATE SET access = excluded.access", (p, access, db.now()))
    db.audit("owner", "folders.add", p, access)
    return folders()


def remove(folder_id):
    with db.transaction() as c:
        row = c.execute("SELECT path FROM authorized_folders WHERE id = ?", (int(folder_id),)).fetchone()
        c.execute("DELETE FROM authorized_folders WHERE id = ?", (int(folder_id),))
    if row:
        db.audit("owner", "folders.remove", row[0])
    return folders()


def create(name, parent=""):
    """Make a new folder (in Documents unless a parent is given) and give the team access to it."""
    clean = "".join(ch for ch in str(name or "") if ch not in '\\/:*?"<>|').strip(" .")
    if not clean:
        raise ValueError("Give the folder a name.")
    base = _real(parent) if parent else _real(os.path.join("~", "Documents"))
    if not os.path.isdir(base):
        base = _real("~")
    path = os.path.join(base, clean)
    os.makedirs(path, exist_ok=True)
    return add(path), path


def choose(prompt="Choose a folder for your AI office team"):
    """Open the computer's own folder picker. Returns the chosen path, or "" if cancelled or unavailable."""
    try:
        if IS_MAC:
            # "activate" brings the picker in front of the office window (otherwise it can open hidden behind it)
            r = subprocess.run(["osascript", "-e", "activate", "-e", 'POSIX path of (choose folder with prompt "%s")' % prompt.replace('"', "'")], capture_output=True, text=True, timeout=600)
            return r.stdout.strip() if r.returncode == 0 else ""
        if IS_WIN:
            # a hidden top-most owner window keeps the picker in front of the office window
            ps = ("Add-Type -AssemblyName System.Windows.Forms; $d = New-Object System.Windows.Forms.FolderBrowserDialog; "
                  "$d.Description = '" + prompt.replace("'", "") + "'; "
                  "$o = New-Object System.Windows.Forms.Form -Property @{TopMost=$true; ShowInTaskbar=$false}; "
                  "if ($d.ShowDialog($o) -eq 'OK') { Write-Output $d.SelectedPath }")
            r = subprocess.run(["powershell", "-NoProfile", "-STA", "-Command", ps], capture_output=True, text=True,
                               timeout=600, creationflags=0x08000000)
            return r.stdout.strip()
        r = subprocess.run(["zenity", "--file-selection", "--directory", "--title=" + prompt],
                           capture_output=True, text=True, timeout=600)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def search_roots():
    """Where agents look for a folder the owner names in a request."""
    if mode() == "all":
        return [(store.STUDIO_DIR, 3), (os.path.join(os.path.expanduser("~"), "Desktop"), 2),
                (os.path.join(os.path.expanduser("~"), "Documents"), 2)]
    return [(f["path"], 3) for f in folders() if f["exists"]]
