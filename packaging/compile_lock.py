"""Compile the product-key code into machine code for the installers, so it can't simply be edited in a text editor.

    python compile_lock.py <app folder> mac <arm64|x86_64> <target Python include folder>
    python compile_lock.py <app folder> windows
    python compile_lock.py <app folder> here          (this computer's Python: for testing)

Run with a Python 3.12 that has Cython (pip install cython setuptools). The .py files of the compiled modules are
removed from the app folder afterwards; the office imports the compiled ones instead. The source stays in the repo.
On a Mac this works for either chip (the C file is built with clang -arch), so the Apple-chip app can be made on an
Intel build machine.
"""
import glob
import os
import shutil
import subprocess
import sys
import sysconfig
import tempfile

MODULES = ["core/license.py", "core/ed25519.py"]


def cythonize(src, name, out_c):
    subprocess.run([sys.executable, "-m", "cython", "-3", "--module-name", name, "-o", out_c, src], check=True)


def build_mac(app, arch, include):
    for rel in MODULES:
        name = rel[:-3].replace("/", ".")
        work = tempfile.mkdtemp()
        c = os.path.join(work, os.path.basename(rel)[:-3] + ".c")
        cythonize(os.path.join(app, rel), name, c)
        so = os.path.join(app, rel[:-3] + ".cpython-312-darwin.so")
        subprocess.run(["clang", "-O2", "-arch", arch, "-mmacosx-version-min=11.0", "-bundle", "-undefined", "dynamic_lookup",
                        "-fPIC", "-I", include, "-o", so, c], check=True)
        shutil.rmtree(work, ignore_errors=True)


def build_with_setuptools(app):
    """Windows (and testing): this Python builds the extension with its own compiler settings."""
    from setuptools import Extension, setup
    for rel in MODULES:
        name = rel[:-3].replace("/", ".")
        work = tempfile.mkdtemp()
        c = os.path.join(work, os.path.basename(rel)[:-3] + ".c")
        cythonize(os.path.join(app, rel), name, c)
        setup(name=name, ext_modules=[Extension(name, [c])], script_args=["build_ext", "--build-temp", work, "--build-lib", work])
        built = glob.glob(os.path.join(work, *name.split(".")[:-1], name.split(".")[-1] + ".*" + (".pyd" if os.name == "nt" else ".so")))
        if not built:
            raise SystemExit("Compiling %s produced nothing" % rel)
        shutil.copy(built[0], os.path.join(app, os.path.dirname(rel), os.path.basename(built[0])))
        shutil.rmtree(work, ignore_errors=True)


def strip_sources(app):
    for rel in MODULES:
        base = os.path.join(app, rel[:-3])
        os.remove(base + ".py")
        for pyc in glob.glob(os.path.join(os.path.dirname(base), "__pycache__", os.path.basename(base) + ".*.pyc")):
            os.remove(pyc)


def main():
    app, kind = sys.argv[1], sys.argv[2]
    if kind == "mac":
        build_mac(app, sys.argv[3], sys.argv[4])
    elif kind in ("windows", "here"):
        build_with_setuptools(app)
    else:
        raise SystemExit(__doc__)
    strip_sources(app)
    print("Compiled:", ", ".join(MODULES), "(%s)" % sysconfig.get_config_var("EXT_SUFFIX"))


if __name__ == "__main__":
    main()
