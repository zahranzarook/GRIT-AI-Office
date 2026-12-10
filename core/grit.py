"""Dark tech: reels in a dark matte, embossed look with one accent colour.

The look is fixed (src/videos/auto/styles/Grit.tsx): dark matte surface, everything raised or pressed into it, one lime
accent, JetBrains Mono. Greenday only decides, per voice-over line, which layout explains it best and fills it:
  hook · icons · stat · steps · versus · flow (a process) · orbit (an ecosystem) · image (only when a photo is needed) · cta
Icons come from Lucide (ISC, ~2,400 line icons) and brand logos from Simple Icons — all drawn in the same lime/matte style."""
import json
import os
import re
import subprocess

from . import beats, gemini, llm, store

LAYOUTS = ("hook", "icons", "stat", "steps", "versus", "flow", "orbit", "image", "cta")
ICON_PKG = "lucide-static"


def ensure_assets(project, env, step):
    if not os.path.isdir(os.path.join(project, "node_modules", ICON_PKG, "icons")):
        step("Installing the icon library (once)")
        subprocess.run(["npm", "install", "--no-audit", "--no-fund", ICON_PKG + "@1"], cwd=project, env=env,
                       capture_output=True, text=True, timeout=900)
    from . import logos
    logos.ensure(project, env, step)


_tags = {}


def _icon_tags(project):
    if not _tags:
        try:
            _tags.update(json.load(open(os.path.join(project, "node_modules", ICON_PKG, "tags.json"))))
        except Exception:
            pass
    return _tags


def icon_file(project, name):
    """A Lucide icon by name or by meaning ('ai agent' → bot). Returns the svg path or None."""
    d = os.path.join(project, "node_modules", ICON_PKG, "icons")
    n = re.sub(r"[^a-z0-9-]+", "-", (name or "").lower()).strip("-")
    if n and os.path.exists(os.path.join(d, n + ".svg")):
        return os.path.join(d, n + ".svg")
    words = [w for w in re.findall(r"[a-z0-9]+", (name or "").lower()) if len(w) > 2]
    best, score = None, 0
    for icon, tags in _icon_tags(project).items():
        hay = set(re.findall(r"[a-z0-9]+", icon.replace("-", " "))) | {t.lower() for t in tags}
        sc = sum(2 if w in icon.split("-") else 1 for w in words if w in hay)
        if sc > score or (sc == score and sc and best and len(icon) < len(best)):
            best, score = icon, sc
    return os.path.join(d, best + ".svg") if best and os.path.exists(os.path.join(d, best + ".svg")) else None


def place_icon(project, spec, env, step):
    """'logo:ChatGPT' → brand logo; anything else → Lucide icon. Copied into public/grit/icons. Returns a static path."""
    out_dir = os.path.join(project, "public", "grit", "icons")
    os.makedirs(out_dir, exist_ok=True)
    spec = str(spec or "").strip()
    if spec.lower().startswith("logo:"):
        from . import logos
        hit = logos.place(project, spec[5:].strip(), out_dir, env, step)
        if hit:
            return hit["logo"].replace("icons/", "grit/icons/", 1) if not hit["logo"].startswith("grit/") else hit["logo"]
        spec = spec[5:]
    path = icon_file(project, spec) or icon_file(project, "sparkles")
    if not path:
        return None
    name = os.path.basename(path)
    dest = os.path.join(out_dir, name)
    if not os.path.exists(dest):
        import shutil
        shutil.copy(path, dest)
    return "grit/icons/" + name


PROMPT = """You are the motion designer of a channel's vertical Reels about technology and business. The look is FIXED: a dark
matte, embossed style with one accent colour; you only
choose how each line is explained. Style goal: a fast, smooth, buttery tech explainer that keeps people watching.

The voice-over is cut into PIECES of about 4 seconds. Give EXACTLY ONE scene per piece ("c": the piece number), so the
picture changes every 2-3 seconds. Inside a scene, every item/point gets "word": the exact word from that piece when it
pops in — so something new appears every 2-3 words, matching what is said. Layouts:
- hook: a punchy headline (the opening line and big statements). lines + accent, optional small label (e.g. "AI 101").
- icons: 1-4 things (features, tools, benefits). items [{icon, label}].
- stat: one number that matters. value (number), prefix/suffix ("$", "%%", "x", "k"), unit (short), pct (0-1 for the ring).
- steps: a how-to or sequence, 2-4 short items.
- versus: a comparison (old vs new, chatbot vs agent). left/right {icon,label}, win: "left"|"right".
- flow: a process or pipeline, 2-4 nodes (e.g. input → agent → tools → result). items [{icon,label}].
- orbit: one thing connected to many (an AI agent using apps). center {icon,label} + 3-6 items [{icon}].
- image: ONLY when a real photo is needed (a named place, person or device) and a picture is listed. image = its name.
- cta: the final "Follow" line. lines (2 short lines) + accent.
Rules: start with hook, end with cta. Never the same layout twice in a row. Prefer icons and geometry (flow, orbit,
versus, steps) over photos — an explainer like "What is agentic AI?" needs no photos. Every scene may have "lines":
1-2 short on-screen lines (max 18 characters each, plain words, not the full sentence) and "accent" (1 word from them).
On screen, numbers are digits. Icons: a Lucide icon name (e.g. bot, brain-circuit, workflow, zap, globe, mouse-pointer-click,
message-square-text, shopping-cart, chart-line, rocket, clock, shield-check, layers, database, smartphone, code) or
"logo:<Brand>" for a named product or company (logo:Claude, logo:ChatGPT, logo:Google, logo:WhatsApp, logo:Shopify ...).

Return JSON {"scenes": [{"c": <piece number>, "layout": "...", "label": "", "lines": [], "accent": [], "items": [],
"value": 0, "prefix": "", "suffix": "", "unit": "", "pct": 0.8, "left": {}, "right": {}, "win": "", "center": {}, "image": ""}]}

PICTURES AVAILABLE: %s

PIECES (number, length, words):
%s"""


def _ask(sents, pics):
    prompt = PROMPT % (", ".join(pics) or "(none)", beats.chunk_lines(sents))
    if gemini.has_key():
        try:
            raw = gemini.generate(prompt, 0.5, json_mode=True)
            return json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        except Exception:
            pass
    return llm.chat([{"role": "user", "content": prompt}], schema={"type": "object", "properties": {
        "scenes": {"type": "array", "items": {"type": "object"}}}, "required": ["scenes"]}, temperature=0.4, timeout=900)


def _cut(x, n):
    """Text kept whole: cut only at a word boundary, never in the middle of a word."""
    x = str(x if x is not None else "").strip()
    if len(x) <= n:
        return x
    k = x.rfind(" ", 0, n + 1)
    return x[:k] if k > n * 0.5 else x[:n]


def _short(text, n=18):
    words, out = re.findall(r"[\w'’%$.-]+", text or ""), []
    for w in words:
        if len(" ".join(out + [w])) > n:
            break
        out.append(w)
    return " ".join(out) or (text or "")[:n]


def _fallback(sents):
    out = []
    for i, s in enumerate(sents):
        if i == len(sents) - 1 and re.search(r"\bfollow\b", s["say"], re.I):
            out.append({"s": i, "layout": "cta"})
        elif i == 0:
            out.append({"s": i, "layout": "hook", "lines": [_short(s["say"], 16), _short(" ".join(s["say"].split()[3:]), 16)]})
        else:
            nouns = [w for w in re.findall(r"[A-Za-z]{5,}", s["say"])][:3]
            out.append({"s": i, "layout": "icons", "lines": [_short(s["say"])], "items": [{"icon": w, "label": w.title()} for w in nouns]})
    return out


def plan(title, tj, imgs, project, env, step, target=None):
    """(accent, scenes) for the AutoEpisode composition, style 'grit'."""
    sents = tj.get("sentences") or []
    step("Planning the Dark tech scenes")
    ensure_assets(project, env, step)
    pics = {}
    for im in imgs or []:
        for kw in [os.path.splitext(os.path.basename(im["src"]))[0].lower()] + list(im.get("keywords") or []):
            pics.setdefault(kw.lower(), im["src"])
    ch = beats.chunks(sents, target or beats.TARGET)  # a new picture every 2-3 seconds (a bit calmer in long videos)
    try:
        raw = beats.ask_all(_ask, ch, sorted(pics), not_cta="hook")
        items = raw.get("scenes") if isinstance(raw, dict) else None
        if not items:
            raise ValueError("empty plan")
        items, missing = beats.apply(items, ch, sents)
    except Exception as e:
        step("Scene plan fell back to the house layouts (%s)" % _cut(e, 60))
        items, missing = [], ch
    if missing:  # pieces the planner skipped: the house layouts
        pseudo = [{"say": c["text"]} for c in missing]
        for c, it in zip(missing, _fallback(pseudo)):
            it.update({"s": c["s"], "at": c["at"]})
            if c["c"] != len(ch) - 1 and it.get("layout") == "cta":
                it["layout"] = "hook"
            items.append(it)

    def item(x):
        x = x if isinstance(x, dict) else {"icon": str(x)}
        icon = place_icon(project, x.get("icon") or x.get("label") or "sparkles", env, step)
        return {"icon": icon, "label": _cut(x.get("label") or "", 22), "word": str(x.get("word") or "")}

    scenes, last_layout, used = [], None, set()
    order = lambda x: (int(x.get("s", 0) or 0), sents[int(x.get("s", 0) or 0)]["say"].find(x["at"]) if x.get("at") else -1)
    for it in sorted([x for x in items if isinstance(x, dict) and str(x.get("s", "")).isdigit()
                      and 0 <= int(x["s"]) < len(sents)], key=order):
        try:
            si = int(it.get("s", 0))
        except (TypeError, ValueError):
            continue
        if not 0 <= si < len(sents):
            continue
        at = str(it.get("at") or "").strip()
        if at and at.lower() not in sents[si]["say"].lower():
            at = ""
        key = (si, at.lower())
        if key in used or (not at and any(k[0] == si and not k[1] for k in used)):
            continue
        used.add(key)
        lay = it.get("layout") if it.get("layout") in LAYOUTS else "icons"
        if lay == lay and lay == last_layout and lay not in ("cta",):
            lay = "icons" if lay != "icons" else "hook"
        g = {"layout": lay, "lines": [_cut(l, 22) for l in (it.get("lines") or []) if str(l).strip()][:2],
             "accent": [str(a) for a in (it.get("accent") or [])][:1], "label": _cut(it.get("label") or "", 16)}
        if lay in ("icons", "steps", "flow", "orbit"):
            g["items"] = [item(x) for x in (it.get("items") or [])][:6 if lay == "orbit" else 4]
            if lay != "steps" and not g["items"]:
                g["items"] = [item({"icon": "sparkles", "label": ""})]
            if lay == "steps":  # step rows don't need icons
                for x in g["items"]:
                    x["icon"] = None
        if lay == "orbit":
            g["center"] = item(it.get("center") or {"icon": "bot", "label": "AI"})
        if lay == "versus":
            g["left"], g["right"] = item(it.get("left") or {"icon": "x"}), item(it.get("right") or {"icon": "check"})
            g["win"] = it.get("win") if it.get("win") in ("left", "right") else "right"
        if lay == "stat":
            try:
                g["value"] = float(it.get("value") or 0)
            except (TypeError, ValueError):
                g["value"] = 0
            g.update({"prefix": _cut(it.get("prefix") or "", 2), "suffix": _cut(it.get("suffix") or "", 3),
                      "unit": _cut(it.get("unit") or "", 18), "pct": float(it.get("pct") or 0.8) if str(it.get("pct") or "").replace(".", "", 1).isdigit() else 0.8})
            if not g["value"]:
                g = {"layout": "hook", "lines": g["lines"] or [_short(sents[si]["say"])], "accent": g["accent"]}
        if lay == "image":
            src = pics.get(str(it.get("image") or "").lower())
            if not src:
                g = {"layout": "icons", "lines": g["lines"], "accent": g["accent"],
                     "items": [item({"icon": it.get("image") or "image"})]}
            else:
                g["image"] = src
        if lay == "hook" and not g["lines"]:
            g["lines"] = [_short(sents[si]["say"], 16)]
        sc = {"s": si, "beat": sents[si].get("beat", "story"), "kind": "grit", "grit": g}
        if at:
            sc["w"] = at
        if it.get("key"):
            sc["key"] = it["key"]
        scenes.append(sc)
        last_layout = g["layout"]
    covered = {sc["s"] for sc in scenes}
    for i, st in enumerate(sents):  # every line gets at least one scene
        if i not in covered:
            scenes.append({"s": i, "beat": st.get("beat", "story"), "kind": "grit",
                           "grit": {"layout": "hook", "lines": [_short(st["say"])], "accent": []}})
    scenes.sort(key=lambda sc: (sc["s"], 1 if sc.get("w") else 0))
    if scenes and sents and re.search(r"\bfollow\b", sents[-1]["say"], re.I):
        last = [sc for sc in scenes if sc["s"] == len(sents) - 1]
        for sc in last[1:]:  # the whole follow line is one ending scene
            scenes.remove(sc)
        last[0]["grit"] = {"layout": "cta", "lines": last[0]["grit"].get("lines") if last[0]["grit"].get("layout") == "cta" else [],
                           "accent": last[0]["grit"].get("accent") or []}
    from . import rules
    rules.end_scene_fix(scenes, "grit", sents)  # the owner's ending setting
    for n, sc in enumerate(scenes, 1):
        sc["id"] = "s%d" % n
    return "#A6FF4D", scenes
