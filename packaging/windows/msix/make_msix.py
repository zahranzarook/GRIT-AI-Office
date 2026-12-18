"""Gets the Windows build's folder (dist\\stage) ready to be packed as the Microsoft Store package (.msix).

    python make_msix.py <stage folder> <version>

It writes <stage>\\AppxManifest.xml, the Store logos in <stage>\\assets, the start file in the bundled Python, and marks the
office as the Store version ("channel": "msstore" in app\\packaging\\version.json: no self-update, no Developer mode,
no add-on installs). Run it after the Windows installer (.exe) is built, because it changes the staged copy.

The package's identity comes from Partner Center (the app's Product identity page), through these settings:
    MSIX_NAME            Package/Identity/Name, e.g. 12345GRITTechnologies.GRITAIOffice
    MSIX_PUBLISHER       Package/Identity/Publisher, e.g. CN=1A2B3C4D-....
    MSIX_PUBLISHER_NAME  Package/Properties/PublisherDisplayName, e.g. GRIT Technologies FZE LLC
Without them it uses test values that the Store won't accept, and says so."""
import json
import os
import re
import shutil
import sys
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_IDENTITY = {"MSIX_NAME": "GRITTechnologies.GRITAIOffice.Test", "MSIX_PUBLISHER": "CN=GRIT Test",
                 "MSIX_PUBLISHER_NAME": "GRIT Technologies FZE LLC"}
LOGOS = {"StoreLogo.png": (50, 50), "Square44x44Logo.png": (44, 44), "Square150x150Logo.png": (150, 150),
         "Wide310x150Logo.png": (310, 150)}


def store_version(version):
    """The Store wants four numbers with the last one 0: 0.10.5 -> 0.10.5.0."""
    parts = [p for p in str(version).strip().split(".") if p != ""]
    if not 1 <= len(parts) <= 3 or not all(p.isdigit() and int(p) <= 65535 for p in parts):
        raise ValueError("version must look like 1.2.3, got %r" % version)
    parts = [str(int(p)) for p in parts] + ["0"] * (3 - len(parts))
    return ".".join(parts + ["0"])


def identity(env=None):
    """(name, publisher, publisher display name, uses test values)."""
    env = os.environ if env is None else env
    vals = {k: (env.get(k) or "").strip() for k in TEST_IDENTITY}
    test = not all(vals.values())
    if test:
        vals = dict(TEST_IDENTITY)
    name, pub, pub_name = vals["MSIX_NAME"], vals["MSIX_PUBLISHER"], vals["MSIX_PUBLISHER_NAME"]
    if not re.match(r"^[A-Za-z0-9.\-]{3,50}$", name):
        raise ValueError("MSIX_NAME must be 3-50 letters, digits, dots or dashes (copy it from Partner Center)")
    if not pub.startswith("CN="):
        raise ValueError("MSIX_PUBLISHER must start with CN= (copy it from Partner Center)")
    return name, pub, pub_name, test


def manifest(name, publisher, publisher_name, version):
    with open(os.path.join(HERE, "AppxManifest.xml"), encoding="utf-8") as f:
        text = f.read()
    values = {"NAME": name, "PUBLISHER": publisher, "PUBLISHER_NAME": publisher_name, "VERSION": store_version(version)}
    for key, value in values.items():
        text = text.replace("{{%s}}" % key, escape(value, {'"': "&quot;"}))
    if "{{" in text:
        raise ValueError("AppxManifest.xml has a value make_msix.py doesn't fill in")
    return text


def make_logos(icon, folder):
    from PIL import Image  # bundled with the office (packaging/requirements.txt)
    os.makedirs(folder, exist_ok=True)
    src = Image.open(icon).convert("RGBA")
    for file, (w, h) in LOGOS.items():
        side = min(w, h)
        logo = src.resize((side, side), Image.LANCZOS)
        canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        canvas.paste(logo, ((w - side) // 2, (h - side) // 2), logo)
        canvas.save(os.path.join(folder, file))


# Copies of folders that a package can't hold, because a file name in them is reserved by the package format
# (e.g. "[Content_Types].xml"). Nothing uses them: python-docx reads templates\default.docx, not its unpacked copy.
UNUSED = (os.path.join("python", "Lib", "site-packages", "docx", "templates", "default-docx-template"),)


def drop_unpackable(stage):
    """Remove the unused folders above, then stop if any other file name has [ or ] (MakeAppx refuses them)."""
    for rel in UNUSED:
        shutil.rmtree(os.path.join(stage, rel), ignore_errors=True)
    bad = []
    for folder, dirs, files in os.walk(stage):
        for name in dirs + files:
            if "[" in name or "]" in name:
                bad.append(os.path.relpath(os.path.join(folder, name), stage))
    if bad:
        raise ValueError("these names can't go in a Store package: " + ", ".join(sorted(bad)[:10]))


def mark_store(stage):
    path = os.path.join(stage, "app", "packaging", "version.json")
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    data["channel"] = "msstore"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)


def prepare(stage, version, env=None):
    name, pub, pub_name, test = identity(env)
    with open(os.path.join(stage, "AppxManifest.xml"), "w", encoding="utf-8") as f:
        f.write(manifest(name, pub, pub_name, version))
    site = os.path.join(stage, "python", "Lib", "site-packages")
    os.makedirs(site, exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "grit_office_start.py"), os.path.join(site, "grit_office_start.py"))
    mark_store(stage)
    drop_unpackable(stage)
    return test


def main(argv):
    if len(argv) != 3:
        print(__doc__)
        return 2
    stage, version = argv[1], argv[2]
    test = prepare(stage, version)
    icon = os.path.join(stage, "app", "packaging", "assets", "icon.png")
    make_logos(icon, os.path.join(stage, "assets"))
    if test:
        print("WARNING: MSIX_NAME / MSIX_PUBLISHER / MSIX_PUBLISHER_NAME aren't set, so this package uses test values. "
              "It installs only for testing, and the Store won't accept it.")
    print("Store package folder ready: " + stage)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
