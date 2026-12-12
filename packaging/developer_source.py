"""Make the Developer licence's code zip for one version: the readable office code that Custom mode needs on top of
an installed (machine-code) office. GRIT's payments server sends it only to an active Developer key
(pay.grittech.io/licence/source); the release workflow attaches it to the private repo's release for that version.

    python3 developer_source.py <repo folder> <out.zip>

Holds app.py, core/*.py, tests/ and CLAUDE.md. Not the product-key modules (core/license.py, core/ed25519.py: they stay
machine code), not the packaging, keys, docs or video engine (the installed office already has its video engine).
"""
import glob
import os
import sys
import zipfile

KEEP_COMPILED = {"core/license.py", "core/ed25519.py"}


def files(root):
    out = ["app.py", "CLAUDE.md"]
    out += sorted("core/" + os.path.basename(p) for p in glob.glob(os.path.join(root, "core", "*.py")))
    out += sorted("tests/" + os.path.basename(p) for p in glob.glob(os.path.join(root, "tests", "*.py")))
    return [f for f in out if f not in KEEP_COMPILED and os.path.isfile(os.path.join(root, f))]


def main():
    root, out = sys.argv[1], sys.argv[2]
    names = files(root)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for rel in names:
            z.write(os.path.join(root, rel), rel)
    print("Developer code: %d files -> %s (%d KB)" % (len(names), out, os.path.getsize(out) // 1024))


if __name__ == "__main__":
    main()
