"""Cinematic story style ('saga'): 2-3 minute cinematic stories (src/videos/auto/styles/Saga.tsx).

Story shape: a hook that hides who it is → the world → what they did → the use → the change → the REVEAL of the name →
the lesson → follow. Every voice-over sentence is one scene:
  image (full-screen picture, slow camera move) · statement (2-4 words in huge royal capitals) · number (a counter) ·
  year (a date that matters) · journey (a path drawn across the dark) · reveal (the legend's name and portrait) · cta
Chapter titles open their first scene. The name and the legend's own portrait never appear before the reveal.
"""
import json
import os
import re

from . import gemini, llm

TONES = ("gold", "crimson", "royal", "ember")
EMBLEM = "legend/emblem.jpg"

PROMPT = """You are the director of a channel's cinematic vertical story videos (black and gold,
royal and rebellious). The story hides WHO the legend is until the reveal. Below is the voice-over, one numbered sentence
per line, and the pictures available.

First give "legend": the legend's full name as it is spoken in the voice-over (or "" if none).
Then, for EVERY sentence, choose how it is shown:
- "image": a picture that fits this sentence (by its name from PICTURES). Use pictures for most sentences that describe a
  place, a moment, an object or people. A picture can be reused at most twice. NEVER use a picture of the legend
  themselves (their portrait) before the sentence that first says their name.
- "statement": the 2-4 most powerful words of the sentence, as "text" (e.g. "FORTY MILES", "NO ONE CAME", "SHE REFUSED").
- "number": a number that matters: "value" (digits only), "unit" (one or two words, e.g. "MILES", "MEN"), "label" (2-4 words).
- "year": a year that matters: "value" (the year), "label" (2-4 words: where or what).
- "journey": a trip or distance: "from" and "to" (short place names), "label" (e.g. "40 MILES IN THE DARK").
Also give every sentence a "tone": gold (pride, victory), crimson (danger, war, blood, injustice), royal (mystery, the
reveal, legacy) or ember (fire, struggle, night).
Rules: about half the sentences should be "image" when pictures exist; never the same type three times in a row; text is
short, true to the sentence, in capitals; never invent facts.

Return JSON {"legend": "...", "lines": [{"n": 1, "type": "image|statement|number|year|journey", "image": "", "text": "",
"value": "", "unit": "", "label": "", "from": "", "to": "", "tone": "gold"}]}

PICTURES (name: what it shows): %s

VOICE-OVER:
%s"""


def _ask(sents, pics):
    prompt = PROMPT % ("; ".join("%s: %s" % (k, v) for k, v in pics.items()) or "(none)",
                       "\n".join("%d. %s" % (i + 1, s["say"]) for i, s in enumerate(sents)))
    if gemini.has_key():
        try:
            raw = gemini.generate(prompt, 0.4, json_mode=True)
            return json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        except Exception:
            pass
    return llm.chat([{"role": "user", "content": prompt}], schema={"type": "object", "properties": {
        "legend": {"type": "string"}, "lines": {"type": "array", "items": {"type": "object"}}}, "required": ["lines"]},
        temperature=0.3, timeout=900)


STOP = set("a an the and or but so of to in on at for with by from was were is are be been it its his her their they he she "
           "this that these those as into than then there here who what when where why how not no yet all one".split())


def _words(text, n=3):
    """A short, strong phrase from a line, in capitals (when the plan gave none): its last or first short clause,
    else its longest words in order."""
    parts = [p.strip(" .!?;:'\"“”‘’—-") for p in re.split(r"[,;:.!?—]", text or "") if p.strip(" .!?;:'\"“”‘’—-")]
    for p in (parts[-1:] + parts[:1]):
        if 1 < len(p.split()) <= 4:
            return re.sub(r"^(and|but|so|or|then)\s+", "", p, flags=re.I).upper()[:28]
    ws = [w.strip(".,!?;:'\"“”‘’—-") for w in (text or "").split()]
    keep = [w for w in ws if w and w.lower() not in STOP]
    top = sorted(keep, key=len, reverse=True)[:n]
    return " ".join(w for w in keep if w in top)[:28].upper() or " ".join(ws[:n]).upper()


def _num(v):
    m = re.search(r"\d[\d,]*(?:\.\d+)?", str(v or ""))
    try:
        return float(m.group(0).replace(",", "")) if m else 0.0
    except ValueError:
        return 0.0


def plan(title, tj, imgs, project, step, chapters=None):
    """(accent, scenes) for the AutoEpisode composition, style 'saga'. chapters = [(sentence index, title, n)]."""
    sents = tj.get("sentences") or []
    step("Directing the cinematic story (%d lines)" % len(sents))
    pics, src_of, person_of = {}, {}, {}
    for im in imgs or []:
        name = os.path.splitext(os.path.basename(im["src"]))[0].lower()
        pics[name] = (im.get("about") or ", ".join(im.get("keywords") or []) or name)[:90]
        src_of[name] = im["src"]
        if im.get("person"):
            person_of[name] = im["person"]
        for kw in im.get("keywords") or []:
            src_of.setdefault(kw.lower(), im["src"])
    try:
        got = _ask(sents, pics) or {}
    except Exception as e:
        step("The story plan fell back to the house layouts (%s)" % str(e)[:60])
        got = {}
    rows = {int(r.get("n") or k + 1): r for k, r in enumerate(got.get("lines") or []) if isinstance(r, dict)}
    legend = str(got.get("legend") or "").strip()
    if not legend and person_of:
        legend = next(iter(person_of.values()))
    # the reveal: the first sentence that says the legend's name (full name or surname)
    keys = [k.lower() for k in ([legend] + legend.split()[-1:] if legend else []) if len(k) > 2]
    reveal = next((i for i, s in enumerate(sents) if keys and any(k in s["say"].lower() for k in keys)), None)
    if reveal is None:  # no name from the plan: the line that says "Her name was ..." is the reveal
        for i, s in enumerate(sents):
            m = re.search(r"\b(?:his|her|their|the) (?:full )?name (?:was|is)[\s.…,]*([A-Z][\w'’-]+(?:\s+[A-Z][\w'’-]+){0,3})", s["say"])
            if m:
                reveal, legend = i, legend or m.group(1)
                keys = [k.lower() for k in [legend] + legend.split()[-1:] if len(k) > 2]
                break

    def src(name):
        n = str(name or "").lower().strip()
        return src_of.get(n) or next((v for k, v in src_of.items() if n and (n in k or k in n)), None)

    portrait = None  # the legend's own picture: kept for the reveal
    for name, who in person_of.items():
        if legend and (who.lower() in legend.lower() or legend.lower() in who.lower() or
                       who.split()[-1].lower() in legend.lower()):
            portrait = src_of[name]
    if not portrait and legend:
        portrait = next((src_of[n] for n in pics if any(k in n for k in keys)), None)
    hidden = {portrait} if portrait else set()

    uses, scenes, last = {}, [], []
    n = len(sents)
    is_cta = lambda i: i == n - 1 and re.search(r"\b(follow|subscribe)\b", sents[i]["say"], re.I)
    for i, s in enumerate(sents):
        r = rows.get(i + 1, {})
        tone = r.get("tone") if r.get("tone") in TONES else ("royal" if reveal is not None and i >= reveal else "gold")
        if is_cta(i):
            g = {"type": "cta", "emblem": EMBLEM if os.path.exists(os.path.join(project, "public", EMBLEM)) else ""}
        elif i == reveal:
            g = {"type": "reveal", "name": legend.upper()[:30], "image": portrait or "", "label": "THE LEGEND"}
        else:
            t = r.get("type") if r.get("type") in ("image", "statement", "number", "year", "journey") else ""
            im = src(r.get("image")) if t == "image" or r.get("image") else None
            if im in hidden and (reveal is None or i < reveal):
                im = None  # never show the legend before the reveal
            if im and uses.get(im, 0) >= 2:
                im = None
            if not im and not t and not rows and pics:  # no plan at all: keep the story on pictures, each one moving differently
                cand = [v for v in dict.fromkeys(src_of.values()) if uses.get(v, 0) < 3 and not (v in hidden and (reveal is None or i < reveal))]
                cand.sort(key=lambda v: uses.get(v, 0))
                im = cand[0] if cand and last[-1:] != ["image"] or (cand and last[-2:] == ["statement", "statement"]) else None
            if not im and t in ("", "image"):  # a picture whose keyword is spoken in this line
                low = s["say"].lower()
                im = next((v for k, v in src_of.items() if re.search(r"\b%s\b" % re.escape(k), low)
                           and uses.get(v, 0) < 2 and not (v in hidden and (reveal is None or i < reveal))), None)
            if im and (t == "image" or last[-2:] != ["image", "image"]):
                g = {"type": "image", "image": im}
                uses[im] = uses.get(im, 0) + 1
            elif t == "number" and _num(r.get("value")):
                g = {"type": "number", "value": _num(r.get("value")), "unit": str(r.get("unit") or "").upper()[:14],
                     "label": str(r.get("label") or "").upper()[:26]}
            elif t == "year" and 500 <= _num(r.get("value")) <= 2100:
                g = {"type": "year", "value": int(_num(r.get("value"))), "label": str(r.get("label") or "").upper()[:26]}
            elif t == "journey" and r.get("from") and r.get("to"):
                g = {"type": "journey", "from": str(r["from"]).upper()[:16], "to": str(r["to"]).upper()[:16],
                     "label": str(r.get("label") or "").upper()[:28]}
            else:
                text = str(r.get("text") or "").upper().strip() or _words(s["say"])
                g = {"type": "statement", "text": text[:34]}
        g["tone"] = tone
        scenes.append({"s": i, "beat": s.get("beat", "story"), "kind": "saga", "saga": g})
        last.append(g["type"])
    for si, ctitle, cn in chapters or []:
        if 0 < si < n and scenes[si]["saga"]["type"] not in ("reveal", "cta"):
            scenes[si]["saga"]["chapter"] = {"n": cn, "title": str(ctitle).upper()[:30]}
    for k, sc in enumerate(scenes, 1):
        sc["id"] = "s%d" % k
    return "#C9A24A", scenes
