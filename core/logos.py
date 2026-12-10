"""Brand logos for Greenday's edits, by name ("ChatGPT", "Claude", "YouTube" ...).

1. Simple Icons (CC0, ~3,400 brand icons as SVG with the brand colour), installed once into the video engine with npm,
   so it works offline.
2. Wikimedia Commons as the backup for brands Simple Icons doesn't carry (only freely licensed files: most logos there
   are marked public domain as simple text/shapes).
Logos are shown when the owner talks about the product (normal for tech explainers); never as if a brand endorsed him."""
import json
import os
import re
import shutil
import subprocess

ALIASES = {"chatgpt": "openai", "gpt": "openai", "openai": "openai", "gemini": "googlegemini", "google gemini": "googlegemini",
           "twitter": "x", "facebook": "facebook", "insta": "instagram", "yt": "youtube", "vscode": "visualstudiocode",
           "vs code": "visualstudiocode", "midjourney": "midjourney", "claude ai": "claude", "copilot": "githubcopilot",
           "meta ai": "meta", "whatsapp": "whatsapp", "llama": "meta"}


def _pkg(project):
    return os.path.join(project, "node_modules", "simple-icons")


def ensure(project, env, step=None):
    if os.path.exists(os.path.join(_pkg(project), "data", "simple-icons.json")):
        return True
    if step:
        step("Installing the brand logo library (once)")
    p = subprocess.run(["npm", "install", "--no-audit", "--no-fund", "simple-icons@16"], cwd=project, env=env,
                       capture_output=True, text=True, timeout=900)
    return p.returncode == 0 and os.path.exists(os.path.join(_pkg(project), "data", "simple-icons.json"))


_index = {}


def _load(project):
    if not _index:
        try:
            data = json.load(open(os.path.join(_pkg(project), "data", "simple-icons.json")))
        except Exception:
            data = []
        for it in data:
            slug = it.get("slug") or re.sub(r"[^a-z0-9]", "", it["title"].lower())
            entry = {"slug": slug, "title": it["title"], "hex": "#" + it.get("hex", "111111")}
            names = [it["title"], slug] + list((it.get("aliases") or {}).get("aka", []))
            for n in names:
                _index.setdefault(_norm(n), entry)
    return _index


def _norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def find(project, name):
    """{'slug', 'title', 'hex', 'svg': path} from Simple Icons, or None."""
    idx = _load(project)
    n = _norm(ALIASES.get((name or "").lower().strip(), name))
    hit = idx.get(n) or idx.get(_norm(name))
    if not hit:
        return None
    svg = os.path.join(_pkg(project), "icons", hit["slug"] + ".svg")
    return dict(hit, svg=svg) if os.path.exists(svg) else None


def commons_logo(name, dest):
    """A freely licensed logo from Wikimedia Commons (rendered to PNG). Returns (path, credit) or (None, '')."""
    from . import stock
    try:
        import urllib.parse
        q = urllib.parse.urlencode({"action": "query", "format": "json", "list": "search", "srnamespace": 6, "srlimit": 8,
                                    "srsearch": "%s logo" % name})
        hits = (stock._json("https://commons.wikimedia.org/w/api.php?" + q).get("query") or {}).get("search", [])
        titles = [h["title"] for h in hits if _norm(name) in _norm(h["title"])]
        if not titles:
            return None, ""
        q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": "|".join(titles[:6]), "prop": "imageinfo",
                                    "iiprop": "url|extmetadata|mime", "iiurlwidth": 600})
        pages = (stock._json("https://commons.wikimedia.org/w/api.php?" + q).get("query") or {}).get("pages", {})
        for page in pages.values():
            info = (page.get("imageinfo") or [None])[0]
            if not info:
                continue
            ok, lic = stock._free(info.get("extmetadata") or {})
            if not ok:
                continue
            data = stock._get(info.get("thumburl") or info["url"], timeout=30)
            open(dest, "wb").write(data)
            return dest, "%s logo via Wikimedia Commons (%s)" % (name, lic)
    except Exception:
        pass
    return None, ""


def place(project, name, public_dir, env=None, step=None):
    """Copy the logo into the video engine's public folder. Returns {'logo': rel path, 'hex', 'title', 'mask': bool}."""
    os.makedirs(public_dir, exist_ok=True)
    if env is not None:
        ensure(project, env, step)
    hit = find(project, name)
    rel_root = os.path.basename(os.path.dirname(public_dir.rstrip("/"))) + "/" + os.path.basename(public_dir.rstrip("/"))
    if hit:
        shutil.copy(hit["svg"], os.path.join(public_dir, hit["slug"] + ".svg"))
        return {"logo": rel_root + "/" + hit["slug"] + ".svg", "hex": hit["hex"], "title": hit["title"], "mask": True}
    path, credit = commons_logo(name, os.path.join(public_dir, _norm(name) + ".png"))
    if path:
        return {"logo": rel_root + "/" + os.path.basename(path), "hex": "#FFFFFF", "title": name, "mask": False, "credit": credit}
    return None
