"""After compile_app.py: check the app folder holds no readable office code and every compiled module loads.

    <bundled python> check_compiled.py <app folder>

Run with the Python the installer ships (the compiled modules are built for it).
"""
import glob
import importlib
import os
import sys
import tempfile


def main():
    app = os.path.abspath(sys.argv[1])
    left = [p for p in [os.path.join(app, "app.py")] + glob.glob(os.path.join(app, "core", "*.py")) if os.path.basename(p) != "__init__.py" and os.path.isfile(p)]
    if left:
        raise SystemExit("Readable code left in the installer: " + ", ".join(os.path.relpath(p, app) for p in left))
    os.environ.setdefault("AI_OFFICE_DATA", tempfile.mkdtemp(prefix="aio-check-"))  # importing must not touch a real data folder
    sys.path.insert(0, app)
    names = ["app"] + sorted("core." + os.path.basename(p).split(".")[0]
                             for p in glob.glob(os.path.join(app, "core", "*.so")) + glob.glob(os.path.join(app, "core", "*.pyd")))
    for name in names:
        m = importlib.import_module(name)
        if not (m.__file__ or "").endswith((".so", ".pyd")):
            raise SystemExit("%s loaded from %s, not machine code" % (name, m.__file__))
    print("All %d compiled modules load (%s)" % (len(names), os.path.basename(importlib.import_module("app").__file__)))


if __name__ == "__main__":
    main()
