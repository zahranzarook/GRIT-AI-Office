"""Greenday's style library: animation components from open-source Remotion repos (all MIT), downloaded once into the
video engine at src/videos/auto/lib, with a catalog Gemini picks from when it designs each scene.

Sources are pinned to a commit so a repo changing upstream never breaks a render. Only components whose whole import
tree stays inside the library (plus react, remotion and a few @remotion packages) are kept."""
import io
import json
import os
import re
import shutil
import subprocess
import tarfile
import tempfile
import time
import urllib.request

SOURCES = [
    {"name": "remocn", "repo": "remocn/remocn", "commit": "f6aee745ecebfbcb3f0448e43f59b596db784073", "license": "MIT",
     "url": "https://remocn.dev"},
    {"name": "curvable", "repo": "Curvable/motion", "commit": "48aa412b5f4a15d5a31fe02f6e7e43e654ca091a", "license": "MIT",
     "url": "https://curvable.ai/library"},
    {"name": "rve", "repo": "reactvideoeditor/remotion-templates", "commit": "6209b724798e48ff395f8df1a6fa2d26082372b5",
     "license": "MIT", "url": "https://www.reactvideoeditor.com/remotion-templates"},
]
VERSION = "1"
NPM = ["@remotion/google-fonts", "@remotion/paths", "@remotion/shapes", "@remotion/transitions", "@remotion/captions"]
EXTERNAL_OK = re.compile(r"^(react|remotion|@remotion/(google-fonts(/[\w-]+)?|paths|shapes|transitions(/[\w-]+)?|captions))$")
# remocn docs sections that suit short vertical reels (the rest are app chrome, shaders, templates, docs pages)
REMOCN_SECTIONS = {"typography", "numbers", "media", "social", "motion-graphics", "graphic-looks", "effects", "camera",
                   "icons", "ai", "product-scenes", "ui-blocks", "logo-stings", "captions"}
CODE_EXT = (".tsx", ".ts")


def lib_dir(project):
    return os.path.join(project, "src", "videos", "auto", "lib")


def catalog_path(project):
    return os.path.join(lib_dir(project), "catalog.json")


def installed(project):
    try:
        return json.load(open(catalog_path(project))).get("version") == VERSION
    except Exception:
        return False


def load_catalog(project):
    try:
        return json.load(open(catalog_path(project)))["items"]
    except Exception:
        return []


def doc(project, item_id):
    p = os.path.join(lib_dir(project), "docs", item_id.replace("/", "__") + ".md")
    return open(p).read() if os.path.exists(p) else ""


# ───────────── download ─────────────

def _fetch(src, work):
    """The repo at its pinned commit, unpacked into work/<name>; returns its root folder."""
    local = os.environ.get("GRIT_STYLELIB_SRC")  # tests: a folder of local clones named owner_repo
    if local and os.path.isdir(os.path.join(local, src["repo"].replace("/", "_"))):
        dest = os.path.join(work, src["name"])
        shutil.copytree(os.path.join(local, src["repo"].replace("/", "_")), dest, ignore=shutil.ignore_patterns(".git", "node_modules"))
        return dest
    url = "https://codeload.github.com/%s/tar.gz/%s" % (src["repo"], src["commit"])
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "GRIT-Assistant"})
        data = urllib.request.urlopen(req, timeout=300).read()
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
            safe = [m for m in tf.getmembers() if not (m.name.startswith("/") or ".." in m.name.split("/"))
                    and (m.isfile() or m.isdir())]
            tf.extractall(os.path.join(work, src["name"] + "_x"), members=safe)
        top = os.listdir(os.path.join(work, src["name"] + "_x"))
        return os.path.join(work, src["name"] + "_x", top[0])
    except Exception:  # no codeload: try git
        dest = os.path.join(work, src["name"])
        subprocess.run(["git", "clone", "-q", "https://github.com/%s" % src["repo"], dest], check=True, timeout=600)
        subprocess.run(["git", "-C", dest, "checkout", "-q", src["commit"]], check=True, timeout=120)
        return dest


# ───────────── import resolution ─────────────

def _file_for(base):
    """A module path (no extension) → the real file, or None."""
    for cand in (base, base + ".tsx", base + ".ts", os.path.join(base, "index.tsx"), os.path.join(base, "index.ts")):
        if os.path.isfile(cand) and cand.endswith(CODE_EXT):
            return cand
    return None


IMPORT_RE = re.compile(r"""((?:import|export)\s[^'";]*?from\s*|import\s*\(\s*|import\s+)(['"])([^'"]+)\2""")


def _specs(path):
    try:
        return [m.group(3) for m in IMPORT_RE.finditer(open(path, encoding="utf-8").read())]
    except Exception:
        return []


def _closure(entry, resolve):
    """Every file an entry needs. None if anything outside the allowed set is imported."""
    seen, todo = set(), [entry]
    while todo:
        f = todo.pop()
        if f in seen:
            continue
        seen.add(f)
        for spec in _specs(f):
            r = resolve(spec, f)
            if r is False:
                return None
            if r:
                todo.append(r)
    return seen


def _rewrite(path, resolve, target_of):
    """Point the file's alias imports at the vendored copies with relative paths."""
    src = open(path, encoding="utf-8").read()
    here = os.path.dirname(target_of(path))

    def fix(m):
        spec = m.group(3)
        r = resolve(spec, path)
        if not r or spec.startswith("."):
            return m.group(0)
        rel = os.path.relpath(target_of(r), here)
        rel = re.sub(r"(/index)?\.tsx?$", "", rel)
        if not rel.startswith("."):
            rel = "./" + rel
        return m.group(1) + m.group(2) + rel + m.group(2)
    return IMPORT_RE.sub(fix, src)


def _front(md):
    """YAML-ish frontmatter of a docs page: scalars and string lists."""
    m = re.match(r"---\n(.*?)\n---\n", md, re.S)
    out, key = {}, None
    for line in (m.group(1).splitlines() if m else []):
        kv = re.match(r"^(\w+):\s*(.*)$", line)
        if kv:
            key, val = kv.group(1), kv.group(2).strip()
            out[key] = val.strip('"') if val else []
        elif key and re.match(r"^\s+-\s+", line) and isinstance(out.get(key), list):
            out[key].append(re.sub(r"^\s+-\s+", "", line).strip().strip('"'))
    return out, (md[m.end():] if m else md)


def _clean_doc(body, limit=7000):
    body = re.sub(r"^<(ComponentPreview|InstallBlock)[^>]*/>\s*$", "", body, flags=re.M)
    body = re.sub(r"\n{3,}", "\n\n", body).strip()
    return body[:limit]


# ───────────── per library ─────────────

def _remocn(root, out):
    reg = os.path.join(root, "registry")
    dirs = {"remocn": os.path.join(reg, "remocn"), "icons": os.path.join(reg, "remocn-icons"), "ui": os.path.join(reg, "remocn-ui")}

    def resolve(spec, frm):
        if spec.startswith("."):
            return _file_for(os.path.normpath(os.path.join(os.path.dirname(frm), spec)))
        m = re.match(r"^@/(components|lib)/remocn/(.+)$", spec)
        if m:
            return _file_for(os.path.join(dirs["remocn"], m.group(2))) or False
        if spec == "@/lib/remocn-icons":
            return _file_for(os.path.join(dirs["icons"], "icons-core")) or False
        m = re.match(r"^@/(?:components|lib)/remocn-icons/(.+)$", spec)
        if m:
            return _file_for(os.path.join(dirs["icons"], m.group(1))) or False
        if spec == "@/lib/remocn-ui":
            return _file_for(os.path.join(dirs["ui"], "core")) or False
        m = re.match(r"^@/lib/remocn-ui/(.+)$", spec)
        if m:
            return _file_for(os.path.join(dirs["ui"], "core", m.group(1))) or False
        m = re.match(r"^@/(?:registry|components)/remocn-ui/(.+)$", spec)
        if m:
            return _file_for(os.path.join(dirs["ui"], m.group(1))) or False
        return None if EXTERNAL_OK.match(spec) else False

    def target_of(p):
        for k, d in dirs.items():
            if p.startswith(d + os.sep):
                return os.path.join(out, "remocn", k, os.path.relpath(p, d))
        return os.path.join(out, "remocn", "other", os.path.basename(p))

    pages = {}
    for dp, _, fs in os.walk(os.path.join(root, "content", "docs")):
        for f in fs:
            if f.endswith(".mdx"):
                fm, body = _front(open(os.path.join(dp, f), encoding="utf-8").read())
                if fm.get("component"):
                    pages[fm["component"]] = (os.path.relpath(dp, os.path.join(root, "content", "docs")).split(os.sep)[0], fm, body)
    items, keep = [], set()
    for comp, (section, fm, body) in sorted(pages.items()):
        if section not in REMOCN_SECTIONS:
            continue
        entry = _file_for(os.path.join(dirs["remocn"], comp))
        if not entry:
            continue
        files = _closure(entry, resolve)
        if not files:
            continue
        m = re.search(r"import\s*\{\s*(\w+)[^}]*\}\s*from\s*[\"']@/components/remocn/%s[\"']" % re.escape(comp), body)
        exp = m.group(1) if m else (re.search(r"^export\s+(?:const|function)\s+([A-Z]\w+)", open(entry).read(), re.M) or [None, None])[1]
        if not exp:
            continue
        keep |= files
        items.append({"id": "remocn/" + comp, "lib": "remocn", "section": section, "export": exp,
                      "import": re.sub(r"(/index)?\.tsx?$", "", os.path.relpath(target_of(entry), out).replace(os.sep, "/")),
                      "desc": fm.get("description", ""), "use": fm.get("useWhen") or [], "avoid": fm.get("avoidWhen") or [],
                      "vibe": fm.get("vibe", ""), "length": fm.get("length", ""),
                      "doc": _clean_doc(body.replace("@/components/remocn/", "../lib/remocn/remocn/"))})
    for f in keep:
        dest = target_of(f)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, "w", encoding="utf-8") as fh:
            fh.write(_rewrite(f, resolve, target_of))
    return items


def _curvable(root, out):
    src = os.path.join(root, "src")
    dest = os.path.join(out, "curvable")

    def resolve(spec, frm):
        if spec.startswith("."):
            return _file_for(os.path.normpath(os.path.join(os.path.dirname(frm), spec)))
        return None if EXTERNAL_OK.match(spec) else False

    readme = open(os.path.join(root, "README.md"), encoding="utf-8").read()
    blurbs = {re.sub(r"\W", "", n).lower(): d for n, d in re.findall(r"<b>([^<]+)</b><br>([^<]+)</td>", readme)}
    items = []
    for f in sorted(os.listdir(os.path.join(src, "components"))):
        if not f.endswith(".tsx"):
            continue
        path = os.path.join(src, "components", f)
        files = _closure(path, resolve)
        if not files:
            continue
        code = open(path, encoding="utf-8").read()
        exps = re.findall(r"^export\s+(?:const|function)\s+([A-Z]\w+)", code, re.M)
        comp = next((e for e in exps if not re.search(r"(Defaults|Meta|Schema|Props)$", e)), None)
        if not comp:
            continue
        key = re.sub(r"\W", "", comp).lower()
        desc = next((d for n, d in blurbs.items() if n.startswith(key) or key.startswith(n.split("(")[0])), "")
        props = re.search(r"export\s+(?:interface|type)\s+%sProps\b[^{]*\{(.*?)\n\}" % comp, code, re.S)
        items.append({"id": "curvable/" + f[:-4], "lib": "curvable", "section": "curvable", "export": comp,
                      "defaults": comp + "Defaults" if comp + "Defaults" in exps else "",
                      "import": "curvable/components/" + f[:-4], "desc": desc.strip(), "use": [], "avoid": [],
                      "doc": "Import: import { %s%s } from '<lib>/curvable/components/%s';\nSpread %sDefaults and override what you need."
                             "\n\nProps:\n%s" % (comp, (", %sDefaults" % comp) if comp + "Defaults" in exps else "", f[:-4], comp,
                                                 (props.group(1).strip() if props else "(see source)")[:3500])})
        for x in files:
            d = os.path.join(dest, os.path.relpath(x, src))
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy(x, d)
    return items


def _rve(root, out):
    """Prop-less example scenes: Gemini reads the source and adapts it, it doesn't import it."""
    tdir = os.path.join(root, "templates")
    readme = open(os.path.join(root, "README.md"), encoding="utf-8").read()
    rows = {f: (name.strip(), d.strip()) for name, f, d in re.findall(r"^\|\s*([^|]+?)\s*\|\s*`([\w-]+\.tsx)`\s*\|\s*([^|]+)\|", readme, re.M)}
    items = []
    for f, (name, d) in sorted(rows.items()):
        path = os.path.join(tdir, f)
        if not os.path.exists(path):
            continue
        code = open(path, encoding="utf-8").read()
        if any(not (s.startswith(".") or EXTERNAL_OK.match(s)) for s in _specs(path)) or re.search(r"from\s+['\"]\.", code):
            continue
        items.append({"id": "rve/" + f[:-4], "lib": "rve", "section": "example", "export": "", "import": "",
                      "desc": "%s: %s" % (name, d), "use": [], "avoid": [],
                      "doc": "EXAMPLE TO ADAPT (copy the technique into your scene; do not import this file):\n\n" + code[:6000]})
    return items


# ───────────── install ─────────────

def install(project, step=None, npm=None):
    step = step or (lambda s: None)
    out = lib_dir(project)
    work = tempfile.mkdtemp(prefix="grit-stylelib-")
    try:
        tmp_out = os.path.join(work, "lib")
        os.makedirs(os.path.join(tmp_out, "docs"))
        items, sources = [], []
        for src in SOURCES:
            step("Style library: downloading %s" % src["repo"])
            root = _fetch(src, work)
            got = {"remocn": _remocn, "curvable": _curvable, "rve": _rve}[src["name"]](root, tmp_out)
            lic = next((os.path.join(root, f) for f in os.listdir(root) if f.upper().startswith("LICENSE")), None)
            if lic:
                os.makedirs(os.path.join(tmp_out, src["name"]), exist_ok=True)
                shutil.copy(lic, os.path.join(tmp_out, src["name"], "LICENSE"))
            sources.append({k: src[k] for k in ("name", "repo", "commit", "license", "url")} | {"components": len(got)})
            items += got
        for it in items:
            with open(os.path.join(tmp_out, "docs", it["id"].replace("/", "__") + ".md"), "w", encoding="utf-8") as fh:
                fh.write(it.pop("doc"))
        json.dump({"version": VERSION, "built": time.strftime("%Y-%m-%d %H:%M"), "sources": sources, "items": items},
                  open(os.path.join(tmp_out, "catalog.json"), "w"), indent=1, ensure_ascii=False)
        if os.path.isdir(out):
            shutil.rmtree(out)
        shutil.move(tmp_out, out)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    if npm:
        npm(NPM)
    step("Style library ready: %d components" % len(items))
    return len(items)


def index_text(items, limit=None):
    """One line per component for the scene designer to choose from."""
    lines = []
    for it in items[:limit]:
        use = ("; use: " + it["use"][0]) if it.get("use") else ""
        lines.append("%s | %s%s" % (it["id"], (it.get("desc") or "")[:170], use[:150]))
    return "\n".join(lines)
