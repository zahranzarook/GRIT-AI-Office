"""Design references: the owner drops a picture named reference… (or ref…, style…, inspiration…, moodboard…) into a video
folder, or names one in his request ("use shot.png as reference"). Gemini studies it ONCE and writes down its design
language — palette, background, type, layout, the kind of elements, how things probably move — as a brief. The editors
take the idea, never copy it: the viral reel stage (colours, type, background), the designed Remotion scenes (art
direction + colours), and OPEN scripts. Cached in .greenday/reference.json until the picture changes."""
import base64
import json
import os
import re

from . import gemini

PICS = (".png", ".jpg", ".jpeg", ".webp")
VIDS = (".mp4", ".mov", ".m4v", ".webm", ".mkv")
NAMES = re.compile(r"^(reference|ref[\s_-]|style[\s_-]|inspiration|moodboard)", re.I)


def is_reference(name):
    return bool(NAMES.match(os.path.basename(name or "")))


def find(folder, request=""):
    """The reference pictures for this job: named reference…, or a picture in the folder he calls a reference."""
    if not folder or not os.path.isdir(folder):
        return []
    files = [f for f in sorted(os.listdir(folder)) if f.lower().endswith(PICS + VIDS) and not f.startswith(".")
             and not f.endswith(" - edited.mp4")]
    out = [os.path.join(folder, f) for f in files if is_reference(f)]
    low = (request or "").lower()
    if re.search(r"\breference|\binspiration|\bdesign (like|language)|\bsimilar (look|style|design)", low):
        for f in files:
            stem = os.path.splitext(f)[0].lower()
            if len(stem) > 3 and stem in low and os.path.join(folder, f) not in out:
                out.append(os.path.join(folder, f))
    return out[:3]


PROMPT = """Study this design reference for a video. the owner wants the same DESIGN LANGUAGE in his own video: the main idea,
not a copy (never copy its text, logos, characters or exact layout).
Return JSON:
{"summary": "3-5 sentences: the overall look and why it works (mood, contrast, hierarchy, density, what grabs attention)",
 "layout": "how the frame is organised: where headlines, cards/visuals, icons and people sit; spacing; alignment",
 "elements": "the kinds of elements used (cards, phone mockups, 3D icons, charts, arrows, stickers, photos, grids...) and their style (flat, glassy, clay, outlined, shadows, corner radius)",
 "type": "the typography: serif/sans/mono, weight, case, size contrast, highlights",
 "motion": "how this design would most likely move in a video (pops, slides, typing, counting, camera moves)",
 "dark": true|false (is the background dark),
 "bg": ["#hex centre", "#hex middle", "#hex edge"] (the background, as a soft radial gradient),
 "ink": "#hex main text colour", "sub": "#hex secondary text colour",
 "accents": [["#hex", "#hex"], ["#hex", "#hex"], ["#hex", "#hex"]] (three gradient pairs for highlights/icon tiles, from the reference's own colours),
 "font": "sans" | "rounded" | "serif" | "mono" | "condensed"}"""

VIDEO_NOTE = ("\nFor a reference VIDEO, \"motion\" matters most: from the frame sequence and the measured pacing, describe how "
              "scenes change (cut speed, transitions), how elements enter and leave, camera moves, how text animates, and "
              "how busy each moment is. Give concrete numbers where you can (e.g. a new visual every ~2 s).")


def _video_frames(path, step):
    """About 10 frames spread across a reference video (jpeg, 540 px wide) and a line on its pacing."""
    import re as _re, subprocess, tempfile
    from . import video as v
    ff, env = v._which("ffmpeg") or "ffmpeg", v._env()
    step("Watching your reference video")
    banner = subprocess.run([ff, "-hide_banner", "-i", path], env=env, capture_output=True, text=True).stderr
    m = _re.search(r"Duration: (\d+):(\d+):([\d.]+)", banner)
    dur = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0
    if not dur:  # header-less WebM: measure by reading it through
        t = _re.findall(r"time=(\d+):(\d+):([\d.]+)", subprocess.run([ff, "-i", path, "-c", "copy", "-f", "null", "-"], env=env,
                                                                     capture_output=True, text=True).stderr)
        dur = int(t[-1][0]) * 3600 + int(t[-1][1]) * 60 + float(t[-1][2]) if t else 10.0
    n = 10 if dur > 8 else 6
    out = []
    with tempfile.TemporaryDirectory() as d:
        for k in range(n):
            at = dur * (k + 0.5) / n
            jp = os.path.join(d, "f%d.jpg" % k)
            subprocess.run([ff, "-v", "error", "-y", "-ss", "%.2f" % at, "-i", path, "-frames:v", "1", "-vf", "scale=540:-2", "-q:v", "4", jp],
                           env=env, capture_output=True)
            if os.path.exists(jp):
                out.append(("image/jpeg", base64.b64encode(open(jp, "rb").read()).decode()))
    cuts = subprocess.run([ff, "-hide_banner", "-i", path, "-an", "-vf", "scale=320:-2,select='gt(scene,0.28)',showinfo", "-f", "null", "-"],
                          env=env, capture_output=True, text=True).stderr.count("pts_time:")
    info = "%.0f s long, about %d scene changes (a new shot every %.1f s on average)." % (dur, cuts, dur / max(1, cuts))
    return out, info


FONTS = {"sans": "SF Pro Display", "rounded": "SF Pro Rounded", "serif": "New York", "mono": "SF Mono",
         "condensed": "Avenir Next Condensed"}


def study(folder, request="", step=None):
    """The design brief for this folder's reference picture(s), or None."""
    pics = find(folder, request)
    if not pics:
        return None
    step = step or (lambda s: None)
    cache = os.path.join(folder, ".greenday", "reference.json")
    key = [[p, os.path.getmtime(p)] for p in pics]
    try:
        c = json.load(open(cache))
        if c.get("key") == key:
            return c["brief"]
    except Exception:
        pass
    if not gemini.has_key():
        step("Found a reference picture, but studying pictures needs Gemini (add the free key in Settings); skipping it")
        return None
    step("Studying your reference picture%s" % ("s" if len(pics) > 1 else ""))
    imgs, extra = [], ""
    for p in pics:
        if p.lower().endswith(VIDS):  # a reference video: frames across it, in order, plus its measured pacing
            frames, info = _video_frames(p, step)
            imgs += frames
            extra += "\n\nREFERENCE VIDEO %s: %s The images are its frames in time order." % (os.path.basename(p), info)
            continue
        ext = os.path.splitext(p)[1].lower().lstrip(".")
        imgs.append(("image/" + ("jpeg" if ext == "jpg" else ext), base64.b64encode(open(p, "rb").read()).decode()))
    if not imgs:
        return None
    try:
        raw = gemini.generate(PROMPT + extra + (VIDEO_NOTE if extra else ""), 0.3, json_mode=True, images=imgs)
        brief = json.loads(raw[raw.find("{"): raw.rfind("}") + 1])
    except Exception as e:
        step("Couldn't study the reference (%s); carrying on without it" % str(e)[:100])
        return None
    brief["files"] = [os.path.basename(p) for p in pics]
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    json.dump({"key": key, "brief": brief}, open(cache, "w"), indent=1)
    with open(os.path.join(folder, ".greenday", "reference brief.md"), "w") as f:
        f.write("# Design reference: %s\n\n" % ", ".join(brief["files"]) +
                "\n\n".join("**%s**: %s" % (k.title(), brief.get(k, "")) for k in ("summary", "layout", "elements", "type", "motion")))
    step("Reference studied: %s" % str(brief.get("summary", ""))[:140])
    return brief


def note(brief):
    """The brief as instructions for a planner or designer."""
    if not brief:
        return ""
    return ("\n\nDESIGN REFERENCE (the owner's reference picture; follow its design language and main idea, never copy it):\n"
            "- Look: %s\n- Layout: %s\n- Elements: %s\n- Type: %s\n- Motion: %s\n" % tuple(
                str(brief.get(k, "")) for k in ("summary", "layout", "elements", "type", "motion")))


def _hex(c, d):
    return c if isinstance(c, str) and re.match(r"^#[0-9A-Fa-f]{6}$", c) else d


def theme(brief):
    """Colours, background and font for a stage that has a theme (the viral reel)."""
    if not brief:
        return None
    bg = [_hex(x, d) for x, d in zip((brief.get("bg") or []) + [None] * 3, ("#FFFFFF", "#FAFAFB", "#F1F2F5"))][:3]
    grads = {}
    for name, pair in zip(("blue", "green", "orange", "purple", "pink"), brief.get("accents") or []):
        if isinstance(pair, list) and len(pair) == 2:
            grads[name] = [_hex(pair[0], "#3B82F6"), _hex(pair[1], "#6366F1")]
    return {"bg": bg, "ink": _hex(brief.get("ink"), "#F8FAFC" if brief.get("dark") else "#0F172A"),
            "sub": _hex(brief.get("sub"), "#94A3B8" if brief.get("dark") else "#475569"),
            "font": FONTS.get(str(brief.get("font", "sans")).lower(), "SF Pro Display"), "grads": grads, "dark": bool(brief.get("dark"))}


def look(brief, base):
    """A Remotion scene designer's look (bg, ink, sub, accent, font, mood) in the reference's language."""
    if not brief:
        return base
    t = theme(brief)
    lk = dict(base)
    lk["bg"], lk["ink"], lk["sub"] = t["bg"][1], t["ink"], t["sub"]
    first = next(iter(t["grads"].values()), None)
    if first:
        lk["accent"] = first[0]
    lk["font"] = t["font"]
    lk["mood"] = (str(lk.get("mood", "")) + note(brief)).strip()
    return lk
