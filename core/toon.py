"""Cartoon style ('toon'): short animated comedy acted by its own cartoon cast.

The writers deliver the VOICE-OVER as dialogue ("JAY: line"). Before the voice is recorded, each line gets its speaker,
that speaker's voice, a facial expression and whether it is a punchline (the voice then leaves room for the laugh).
After the voice, every line becomes one scene: who talks, the camera shot, and how the others react.
"""
import json
import re

from . import gemini, llm

# The cast: original characters (no real people, no copyrighted characters). Free Microsoft voices via edge-tts.
CAST = {
    "JAY": {"voice": "en-US-GuyNeural", "rate": 1.06, "pitch": "+0Hz"},           # stand-up comedian, sarcastic roaster
    "DEE": {"voice": "en-US-AvaNeural", "rate": 1.04, "pitch": "+0Hz"},           # podcast host, quick, eye-rolling; mum
    "MO": {"voice": "en-US-ChristopherNeural", "rate": 0.98, "pitch": "-4Hz"},    # big deadpan co-host; dad
    "ZOE": {"voice": "en-US-AnaNeural", "rate": 1.05, "pitch": "+0Hz"},           # smart-mouthed kid (skits only)
}
SETS = {"stage": "Stand-up stage", "podcast": "Podcast studio", "home": "Home skit"}
EMOS = ("neutral", "smug", "shocked", "annoyed", "happy", "deadpan")
SPEAKER = re.compile(r"^\s*\**\s*([A-Za-z]{2,10})\s*\**\s*:\s*")

PROMPT = """You are the animation director of a short cartoon comedy channel. The cast: JAY (stand-up
comedian, sarcastic), DEE (quick, eye-rolling host; the mum in home skits), MO (big deadpan guy; the dad), ZOE (smart-mouthed
kid). Below is one comedy piece, one numbered line of dialogue per line.

For EVERY line return how the speaker plays it:
- "emo": the speaker's face: one of neutral, smug, shocked, annoyed, happy, deadpan.
- "laugh": true ONLY for a line that lands a joke (a punchline or a big laugh line; usually 1-3 lines, always the last joke
  before the Follow line). The others laugh after it.
- "gesture": one of none, point, shrug, palms, facepalm, wave (wave only for the Follow line).

Return JSON: {"lines": [{"n": 1, "emo": "...", "laugh": false, "gesture": "..."}, ...]}

%s"""


def parse(sents, script_text=""):
    """Split 'NAME: line' into who + say; lines without a label keep the previous speaker. Returns (set, lines)."""
    known = list(CAST)
    out, who = [], None
    for s in sents:
        say = s["say"]
        m = SPEAKER.match(say)
        if m:
            name = m.group(1).upper()
            say = say[m.end():].strip()
            who = name if name in CAST else (who or "JAY")
        out.append(dict(s, say=say, who=who))
    first = next((x["who"] for x in out if x["who"]), "JAY")
    for x in out:  # lines before the first label belong to the first speaker
        x["who"] = x["who"] or first
    people = list(dict.fromkeys(x["who"] for x in out))
    fmt = (re.search(r"\b(stand[\s-]*up|podcast|home\s*skit|skit)\b", script_text or "", re.I) or [None, ""])[1].lower()
    if "ZOE" in people or "skit" in fmt:
        where = "home"
    elif len(people) == 1 or "stand" in fmt:
        where = "stage"
    else:
        where = "podcast"
    if where == "stage" and len(people) > 1:  # a heckler joins the comic: it plays as a podcast
        where = "podcast"
    if where == "podcast" and "ZOE" in people:
        where = "home"
    return where, [x for x in out if x["who"] in known]


def _ask(lines):
    prompt = PROMPT % "\n".join("%d. %s: %s" % (i + 1, x["who"], x["say"]) for i, x in enumerate(lines))
    if gemini.has_key():
        try:
            raw = gemini.generate(prompt, 0.4, json_mode=True)
            return json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        except Exception:
            pass
    return llm.chat([{"role": "user", "content": prompt}], schema={"type": "object", "properties": {
        "lines": {"type": "array", "items": {"type": "object"}}}, "required": ["lines"]}, temperature=0.3, timeout=600)


def cast_lines(sents, script_text, step):
    """(set, sentences ready for the voice): each with who, voice, rate, pitch, emo, gesture, laugh and the pause after it."""
    where, lines = parse(sents, script_text)
    step("Casting the comedy piece: %s with %s" % (SETS[where], ", ".join(dict.fromkeys(x["who"] for x in lines))))
    acts = []
    try:
        got = _ask(lines)
        acts = (got or {}).get("lines") or [] if isinstance(got, dict) else []
    except Exception as e:
        step("Couldn't ask for the acting notes (%s); using simple ones" % str(e)[:60])
    by_n = {int(a.get("n") or k + 1): a for k, a in enumerate(acts) if isinstance(a, dict)}
    n = len(lines)
    cta = n - 1 if n and re.search(r"\b(follow|join|subscribe)\b", lines[-1]["say"], re.I) else None
    out = []
    for i, x in enumerate(lines):
        a = by_n.get(i + 1, {})
        emo = a.get("emo") if a.get("emo") in EMOS else ("smug" if x["who"] == "JAY" else "neutral")
        gesture = a.get("gesture") if a.get("gesture") in ("none", "point", "shrug", "palms", "facepalm", "wave") else "palms"
        laugh = bool(a.get("laugh"))
        if i == cta:
            emo, gesture, laugh = "happy", "wave", False
        out.append(dict(x, emo=emo, gesture=gesture, laugh=laugh))
    if cta is not None and cta >= 1 and not any(o["laugh"] for o in out):  # always one laugh: the line before the Follow line
        out[cta - 1]["laugh"] = True
    beat = ["hook"] + ["story"] * max(0, n - 2) + (["cta"] if cta is not None else ["story"])
    for i, o in enumerate(out):
        c = CAST[o["who"]]
        nxt = out[i + 1]["who"] if i + 1 < n else None
        o.update(voice=c["voice"], rate=c["rate"], pitch=c["pitch"], beat=beat[i] if i < len(beat) else "story",
                 gap=0.0 if nxt is None else (1.05 if o["laugh"] else 0.2 if nxt != o["who"] else 0.32))
    return where, out


def plan(tj, lines, where):
    """One scene per spoken line: speaker, shot (wide / close), expression and gesture; the last line is the Follow card."""
    sents = tj.get("sentences") or []
    scenes, prev = [], None
    for i, st in enumerate(sents):
        x = lines[i] if i < len(lines) else {"who": "JAY", "emo": "neutral", "gesture": "palms", "laugh": False}
        cta = i == len(sents) - 1 and re.search(r"\b(follow|join|subscribe)\b", st.get("say", ""), re.I)
        if cta or i == 0 or where == "stage" and i % 3 == 0:
            shot = "wide"
        elif x.get("laugh"):
            shot = "close"
        else:  # cut between speakers: close on whoever talks, back to wide now and then
            shot = "close" if x["who"] != prev or i % 2 else "wide"
        scenes.append({"id": "t%d" % i, "s": i, "beat": "cta" if cta else ("hook" if i == 0 else "story"), "kind": "toon",
                       "toon": {"who": x["who"], "emo": x.get("emo", "neutral"), "gesture": x.get("gesture", "palms"),
                                "laugh": bool(x.get("laugh")), "shot": shot, "cta": bool(cta)}})
        prev = x["who"]
    return "#FFC83D", scenes
