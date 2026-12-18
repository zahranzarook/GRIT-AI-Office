"""Starts GRIT AI Office from the Microsoft Store package: python\\pythonw.exe -m grit_office_start.

make_msix.py copies this file into the package's python\\Lib\\site-packages. It runs app\\packaging\\launcher.py
next to the bundled Python, exactly as the Windows installer's shortcut does."""
import os
import runpy
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(sys.executable)))  # <package>\python\pythonw.exe → <package>
LAUNCHER = os.path.join(ROOT, "app", "packaging", "launcher.py")

if __name__ == "__main__":
    sys.argv = [LAUNCHER] + sys.argv[1:]
    runpy.run_path(LAUNCHER, run_name="__main__")
