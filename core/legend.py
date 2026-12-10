"""Gold documentary style: black stage, embossed gold, Trajan-style capitals, gold-framed photos,
medals for icons, compass lines and gold dust (src/videos/auto/styles/Legend.tsx). Strong, motivational storytelling.

Greenday picks, per voice-over line, the layout that tells the story best and fills it:
  title · portrait (the legend's photo + name) · photo · year · stat · quote · icons (gold medals) · timeline · versus ·
  place · cta (the brand's logo)"""
import json
import os
import re
import shutil

from . import beats, gemini, grit, llm

LAYOUTS = ("title", "portrait", "photo", "year", "stat", "quote", "icons", "timeline", "versus", "place", "cta")
EMBLEM = "legend/emblem.jpg"

PROMPT = """You are the motion designer of a channel's vertical Reels: powerful true stories.
The look is FIXED (black, embossed gold, cinematic): you only choose how each line is told. Goal: strong, motivational,
viral storytelling with fast motion — every line hits hard and pictures carry the story.

The voice-over is cut into PIECES of 2-3 seconds. Give EXACTLY ONE scene per piece ("c": the piece number), so the
picture changes every 2-3 seconds. Inside a scene, every item/point gets "word": the exact word from that piece when it
pops in — so something new appears every 2-3 words, matching what is said. Layouts:
- title: a punchy statement in huge gold capitals (the hook, turning points, the big lesson). lines (1-3 short lines) +
  accent (the word to glow) + optional label (2-3 words, e.g. "UNDERRATED LEGEND").
- portrait: the legend (or another named person) — image = their picture name; name (full name) and role (a few words).
- photo: a moment, place or object from the story — image = picture name; optional lines (1-2 short lines).
- year: a date that matters. value (the year as a number), label (e.g. "MONTGOMERY"), lines (what happened, 2-4 words).
- stat: a number that matters. value, prefix/suffix, unit (short), label.
- quote: ONLY if the line itself quotes the person word for word. quote + by.
- icons: 1-4 gold medals for ideas (courage, sacrifice, firsts, titles). items [{icon, label}]; lines = a short headline.
- timeline: 2-4 dates in order. points [{year, label}]; lines optional.
- versus: two sides (expectation vs reality, the legend vs the system). left/right {icon,label}, win.
- place: a city or country moment. place (name), image (picture name if one fits), items [{icon: "map-pin"}].
- cta: the final "Follow" line.
Rules: start with a title (the hook). End with cta. Use a picture whenever one fits the line (portrait for people,
photo for moments) — about half of the scenes should have a picture. Never the same layout twice in a row. On-screen text
is short and strong (max 16 characters per line), numbers as digits. Icons: a Lucide icon name (crown, swords, shield,
trophy, flame, star, book-open, scroll, landmark, medal, lightbulb, rocket, globe, scale, hand-fist, footprints, hourglass,
mountain, anchor, flag, sword) — they are drawn as gold medals.

Return JSON {"scenes": [{"c": <piece number>, "layout": "...", "label": "", "lines": [], "accent": [], "image": "",
"name": "", "role": "", "value": 0, "prefix": "", "suffix": "", "unit": "", "quote": "", "by": "", "items": [], "points": [],
"left": {}, "right": {}, "win": "", "place": ""}]}

PICTURES AVAILABLE (name: what it shows): %s

PIECES (number, length, words):
%s"""


def _ask(sents, pics):
    prompt = PROMPT % ("; ".join("%s: %s" % (k, v) for k, v in pics.items()) or "(none)",
                       beats.chunk_lines(sents))
    if gemini.has_key():
        try:
            raw = gemini.generate(prompt, 0.5, json_mode=True)
            return json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        except Exception:
            pass
    return llm.chat([{"role": "user", "content": prompt}], schema={"type": "object", "properties": {
        "scenes": {"type": "array", "items": {"type": "object"}}}, "required": ["scenes"]}, temperature=0.4, timeout=900)


def _short(text, n=16):
    out = []
    for w in re.findall(r"[\w'’%$.-]+", text or ""):
        if len(" ".join(out + [w])) > n:
            break
        out.append(w)
    return " ".join(out) or (text or "")[:n]


def _fallback(sents, pics):
    names = list(pics)
    out = []
    for i, s in enumerate(sents):
        say = s["say"]
        pic = next((n for n in names if n in say.lower()), None)
        if i == len(sents) - 1 and re.search(r"\bfollow\b", say, re.I):
            out.append({"s": i, "layout": "cta"})
        elif i == 0:
            out.append({"s": i, "layout": "title", "label": "Underrated legend", "lines": [_short(say), _short(" ".join(say.split()[3:]))]})
        elif pic:
            out.append({"s": i, "layout": "photo", "image": pic, "lines": [_short(say)]})
        else:
            out.append({"s": i, "layout": "title", "lines": [_short(say)]})
    return out


def plan(title, tj, imgs, project, env, step, target=None):
    """(accent, scenes) for the AutoEpisode composition, style 'legend'."""
    sents = tj.get("sentences") or []
    step("Planning the Gold documentary scenes")
    grit.ensure_assets(project, env, step)
    em = os.path.join(project, "public", EMBLEM)
    pics, src_of = {}, {}
    for im in imgs or []:
        name = os.path.splitext(os.path.basename(im["src"]))[0].lower()
        pics[name] = (im.get("about") or ", ".join(im.get("keywords") or []) or name)[:90]
        src_of[name] = im["src"]
        for kw in im.get("keywords") or []:
            src_of.setdefault(kw.lower(), im["src"])
    ch = beats.chunks(sents, target or beats.TARGET)  # a new picture every 2-3 seconds (a bit calmer in long videos)
    try:
        raw = beats.ask_all(_ask, ch, pics)
        items = raw.get("scenes") if isinstance(raw, dict) else None
        if not items:
            raise ValueError("empty plan")
        items, missing = beats.apply(items, ch, sents)
    except Exception as e:
        step("Scene plan fell back to the house layouts (%s)" % str(e)[:60])
        items, missing = [], ch
    if missing:  # pieces the planner skipped: the house layouts
        pseudo = [{"say": c["text"]} for c in missing]
        for c, it in zip(missing, _fallback(pseudo, pics)):
            it.update({"s": c["s"], "at": c["at"]})
            if c["c"] != len(ch) - 1 and it.get("layout") == "cta":
                it["layout"] = "title"
            items.append(it)

    def icon(x):
        x = x if isinstance(x, dict) else {"icon": str(x)}
        return {"icon": grit.place_icon(project, x.get("icon") or x.get("label") or "star", env, step),
                "label": str(x.get("label") or "")[:18], "word": str(x.get("word") or "")}

    def pic(name):
        n = str(name or "").lower().strip()
        return src_of.get(n) or next((v for k, v in src_of.items() if n and (n in k or k in n)), None)

    scenes, used, last = [], set(), None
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
        if (si, at.lower()) in used or (not at and any(k[0] == si and not k[1] for k in used)):
            continue
        used.add((si, at.lower()))
        lay = it.get("layout") if it.get("layout") in LAYOUTS else "title"
        g = {"layout": lay, "lines": [str(l)[:20] for l in (it.get("lines") or []) if str(l).strip()][:3],
             "accent": [str(a) for a in (it.get("accent") or [])][:1], "label": str(it.get("label") or "")[:22]}
        if lay in ("portrait", "photo", "place"):
            src = pic(it.get("image"))
            if src:
                g["image"] = src
            elif lay != "place":
                g = {"layout": "title", "lines": g["lines"] or [_short(it.get("name") or sents[si]["say"])], "accent": g["accent"]}
        if g["layout"] == "portrait":
            g.update({"name": str(it.get("name") or "")[:26], "role": str(it.get("role") or "")[:34]})
        if g["layout"] == "place":
            g.update({"place": str(it.get("place") or "")[:20], "items": [icon({"icon": "map-pin"})]})
        if g["layout"] in ("year", "stat"):
            try:
                g["value"] = float(it.get("value") or 0)
            except (TypeError, ValueError):
                g["value"] = 0
            if not g["value"]:
                g = {"layout": "title", "lines": g["lines"] or [_short(sents[si]["say"])], "accent": g["accent"]}
            else:
                g.update({"prefix": str(it.get("prefix") or "")[:2], "suffix": str(it.get("suffix") or "")[:3], "unit": str(it.get("unit") or "")[:18]})
        if g["layout"] == "quote":
            q = str(it.get("quote") or "").strip().strip('"“”')
            if not q or q.lower()[:20] not in sents[si]["say"].lower():  # never put invented words in someone's mouth
                g = {"layout": "title", "lines": g["lines"] or [_short(sents[si]["say"])], "accent": g["accent"]}
            else:
                g.update({"quote": q[:160], "by": str(it.get("by") or "")[:24]})
        if g["layout"] in ("icons",):
            g["items"] = [icon(x) for x in (it.get("items") or [])][:4] or [icon({"icon": "star"})]
        if g["layout"] == "timeline":
            pts = [{"year": str(p.get("year", ""))[:6], "label": str(p.get("label", ""))[:26], "word": str(p.get("word") or "")}
                   for p in (it.get("points") or [])
                   if isinstance(p, dict) and p.get("year")][:4]
            g = dict(g, points=pts) if len(pts) >= 2 else {"layout": "title", "lines": g["lines"] or [_short(sents[si]["say"])], "accent": g["accent"]}
        if g["layout"] == "versus":
            g.update({"left": icon(it.get("left") or {"icon": "x"}), "right": icon(it.get("right") or {"icon": "crown"}),
                      "win": it.get("win") if it.get("win") in ("left", "right") else "right"})
        if g["layout"] == "title" and not g["lines"]:
            g["lines"] = [_short(sents[si]["say"])]
        if g["layout"] == last and g["layout"] != "cta" and len(scenes) and not at:
            pass  # same layout twice: allowed only when the planner insists on it with different content
        sc = {"s": si, "beat": sents[si].get("beat", "story"), "kind": "legend", "legend": g}
        if at:
            sc["w"] = at
        if it.get("key"):
            sc["key"] = it["key"]
        scenes.append(sc)
        last = g["layout"]
    covered = {sc["s"] for sc in scenes}
    for i, st in enumerate(sents):
        if i not in covered:
            scenes.append({"s": i, "beat": st.get("beat", "story"), "kind": "legend", "legend": {"layout": "title", "lines": [_short(st["say"])]}})
    scenes.sort(key=lambda sc: (sc["s"], 1 if sc.get("w") else 0))
    if scenes and sents and re.search(r"\bfollow\b", sents[-1]["say"], re.I):
        last_scenes = [sc for sc in scenes if sc["s"] == len(sents) - 1]
        for sc in last_scenes[1:]:  # the whole follow line is one ending scene
            scenes.remove(sc)
        last_scenes[0]["legend"] = {"layout": "cta", "lines": []}
    for sc in scenes:
        if sc["legend"]["layout"] == "cta":
            sc["legend"]["emblem"] = EMBLEM if os.path.exists(em) else ""
    from . import rules
    rules.end_scene_fix(scenes, "legend", sents)  # the owner's ending setting
    for n, sc in enumerate(scenes, 1):
        sc["id"] = "s%d" % n
    return "#C2A469", scenes
