"""Compile the office's Python code into machine code for the installers, so it can't be read, copied or rebranded
from a text editor.

    python compile_app.py <app folder> mac <arm64|x86_64> <target Python include folder>
    python compile_app.py <app folder> windows
    python compile_app.py <app folder> here          (this computer's Python: for testing)

Run with a Python 3.12 that has Cython (pip install cython setuptools). Every module in MODULES (app.py and core/*.py)
is turned into C by Cython and built into a native library (.so on a Mac, .pyd on Windows); the .py files and their
.pyc copies are then removed from the app folder, so the installer carries no readable Python of the office. The
source stays in the repo. Developer licences get the readable source from GRIT's server when the owner turns on
Custom mode (core/maintain.go_custom), never from the installer.

Left as text on purpose: packaging/launcher.py (starts the office), packaging/pick_python.py, core/__init__.py (empty),
the web UI (ui/) and the video engine (video-engine/, run by Node and by subprocess scripts).

On a Mac this works for either chip (each C file is built with clang -arch), so the Apple-chip app can be made on an
Intel build machine.
"""
import concurrent.futures
import glob
import os
import shutil
import subprocess
import sys
import sysconfig
import tempfile

# Keep the docstrings out of the machine code too (they describe how things work).
CYTHON_FLAGS = ["-3", "--no-docstrings", "-X", "binding=True", "-X", "always_allow_keywords=True"]
WORKERS = max(2, min(8, os.cpu_count() or 2))


def modules(app):
    """app.py and every core/*.py except the empty package file."""
    found = ["app.py"] + sorted("core/" + os.path.basename(p) for p in glob.glob(os.path.join(app, "core", "*.py")))
    return [m for m in found if m != "core/__init__.py" and os.path.isfile(os.path.join(app, m))]


def module_name(rel):
    return rel[:-3].replace("/", ".")


def cythonize(src, name, out_c):
    subprocess.run([sys.executable, "-m", "cython"] + CYTHON_FLAGS + ["--module-name", name, "-o", out_c, src], check=True)


def build_mac(app, arch, include):
    suffix = ".cpython-312-darwin.so"
    work = tempfile.mkdtemp()

    def one(rel):
        c = os.path.join(work, module_name(rel) + ".c")
        cythonize(os.path.join(app, rel), module_name(rel), c)
        so = os.path.join(app, rel[:-3] + suffix)
        subprocess.run(["clang", "-O2", "-arch", arch, "-mmacosx-version-min=11.0", "-bundle", "-undefined", "dynamic_lookup",
                        "-fPIC", "-Wno-unreachable-code", "-Wno-unused-function", "-I", include, "-o", so, c], check=True)
        return rel

    try:
        _run_all(one, modules(app))
    finally:
        shutil.rmtree(work, ignore_errors=True)


def build_with_setuptools(app):
    """Windows (and testing): this Python builds the extensions with its own compiler settings."""
    from setuptools import Extension, setup
    work = tempfile.mkdtemp()
    rels = modules(app)
    try:
        def c_file(rel):
            c = os.path.join(work, module_name(rel) + ".c")
            cythonize(os.path.join(app, rel), module_name(rel), c)
            return c
        cfiles = dict(zip(rels, _run_all(c_file, rels, results=True)))
        exts = [Extension(module_name(rel), [cfiles[rel]]) for rel in rels]
        lib = os.path.join(work, "lib")
        setup(name="grit-ai-office", ext_modules=exts,
              script_args=["-q", "build_ext", "--build-temp", os.path.join(work, "tmp"), "--build-lib", lib, "--parallel", str(WORKERS)])
        ext = ".pyd" if os.name == "nt" else ".so"
        for rel in rels:
            name = module_name(rel)
            parts = name.split(".")
            built = glob.glob(os.path.join(lib, *parts[:-1], parts[-1] + ".*" + ext))
            if not built:
                raise SystemExit("Compiling %s produced nothing" % rel)
            shutil.copy(built[0], os.path.join(app, os.path.dirname(rel), os.path.basename(built[0])))
    finally:
        shutil.rmtree(work, ignore_errors=True)


def _run_all(fn, items, results=False):
    with concurrent.futures.ThreadPoolExecutor(WORKERS) as pool:
        out = list(pool.map(fn, items))
    return out if results else None


def strip_sources(app, rels):
    for rel in rels:
        base = os.path.join(app, rel[:-3])
        os.remove(base + ".py")
        for pyc in glob.glob(os.path.join(os.path.dirname(base), "__pycache__", os.path.basename(base) + ".*.pyc")):
            os.remove(pyc)


def check(app):
    """Nothing readable of the office's own code is left in the app folder."""
    left = [m for m in modules(app)]
    if left:
        raise SystemExit("Still readable after compiling: " + ", ".join(left))


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    app, kind = sys.argv[1], sys.argv[2]
    rels = modules(app)
    if kind == "mac":
        build_mac(app, sys.argv[3], sys.argv[4])
    elif kind in ("windows", "here"):
        build_with_setuptools(app)
    else:
        raise SystemExit(__doc__)
    strip_sources(app, rels)
    check(app)
    print("Compiled %d modules to machine code (%s)" % (len(rels), sysconfig.get_config_var("EXT_SUFFIX")))


if __name__ == "__main__":
    main()
