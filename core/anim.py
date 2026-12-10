"""Animated cartoon ('anim'): animates whatever the script is about. A funny couple, a cat and a dog, kids at school, a
boss in an office: the planner reads the script, casts the characters (people of any age and look, pets and animals),
then plans one scene per spoken line: the place, who is in it, who talks, their face, what they do, a prop and an effect.
Drawn by src/videos/auto/styles/Anim.tsx, so it renders offline with no pictures.

Dialogue lines ("MIA: line") are spoken by that character in their own voice; other lines are the narrator's."""
import json
import re

from . import gemini, llm

KINDS = ("person", "cat", "dog", "rabbit", "bear", "mouse", "fox", "pig", "panda", "lion", "monkey", "bird")
SETS = ("home", "kitchen", "bedroom", "office", "cafe", "street", "night", "park", "beach", "school", "shop", "space", "forest",
        "party", "plain")
EMOS = ("neutral", "happy", "laugh", "sad", "angry", "shocked", "love")
ACTIONS = ("idle", "talk", "walk", "run", "jump", "dance", "wave", "point", "shrug", "hug", "cry", "think", "facepalm", "eat",
           "phone", "sleep", "cheer", "angry")
PROPS = ("none", "phone", "coffee", "laptop", "heart", "money", "gift", "pizza", "cake", "ball", "book", "ring", "flower", "bulb",
         "clock", "trophy", "car", "bag", "food", "tv", "umbrella")
FXS = ("none", "hearts", "tears", "angry", "zzz", "question", "idea", "sparkle", "shock", "music")
COLORS = ("red", "orange", "yellow", "green", "teal", "blue", "navy", "purple", "pink", "brown", "grey", "black", "white", "ginger",
          "cream", "golden")
SPEAKER = re.compile(r"^\s*\**\s*([A-Za-z][A-Za-z .'-]{0,18}?)\s*\**\s*:\s+")
NARRATOR = ("NARRATOR", "VO", "VOICE", "VOICEOVER", "VOICE-OVER", "HOST")

# Free voices (edge-tts) by who is talking
VOICES = {"man": ["en-US-GuyNeural", "en-US-ChristopherNeural", "en-GB-RyanNeural", "en-US-EricNeural"],
          "woman": ["en-US-AvaNeural", "en-US-JennyNeural", "en-GB-SoniaNeural", "en-US-AriaNeural"],
          "kid": ["en-US-AnaNeural"], "animal": ["en-US-AnaNeural", "en-US-AvaNeural", "en-US-GuyNeural"]}

CAST_SCHEMA = {"type": "object", "properties": {"cast": {"type": "array", "items": {"type": "object", "properties": {
    "name": {"type": "string"}, "kind": {"type": "string", "enum": list(KINDS)},
    "gender": {"type": "string", "enum": ["man", "woman", "neutral"]}, "age": {"type": "string", "enum": ["adult", "kid", "elder"]},
    "skin": {"type": "string", "enum": ["light", "tan", "brown", "dark"]},
    "hair": {"type": "string", "enum": ["short", "long", "bun", "curly", "bald", "hijab", "ponytail", "spiky"]},
    "hairColor": {"type": "string", "enum": ["black", "brown", "blonde", "red", "grey", "white"]},
    "color": {"type": "string", "enum": list(COLORS)}, "glasses": {"type": "boolean"}, "beard": {"type": "boolean"}},
    "required": ["name", "kind"]}}}, "required": ["cast"]}
LINE_SCHEMA = {"type": "object", "properties": {"lines": {"type": "array", "items": {"type": "object", "properties": {
    "n": {"type": "integer"}, "set": {"type": "string", "enum": list(SETS)}, "who": {"type": "array", "items": {"type": "string"}},
    "talker": {"type": "string"}, "emo": {"type": "string", "enum": list(EMOS)}, "action": {"type": "string", "enum": list(ACTIONS)},
    "prop": {"type": "string", "enum": list(PROPS)}, "fx": {"type": "string", "enum": list(FXS)}}, "required": ["n", "set", "who"]}}},
    "required": ["lines"]}

CAST_PROMPT = """You cast a short animated cartoon. Read the script and list its characters: everyone and every animal that
appears or speaks (2-4 is best, at most 5). Use the names the script uses; for an unnamed character give a short name
("CAT", "WIFE", "BOSS"). kind = person or the animal (%s). For people pick gender, age (adult, kid, elder), skin, hair,
hairColor, clothes colour, glasses and beard so the cast looks varied and fits the story (a couple: a man and a woman,
unless the script says otherwise). For animals pick the fur colour. Never a real person and never a famous cartoon
character: original designs only.

Return JSON: {"cast": [{"name": "...", "kind": "...", ...}]}

SCRIPT:
%s"""

LINE_PROMPT = """You direct a short animated cartoon. The cast: %s.
Below is the voice-over, one numbered line per line ("NAME:" = that character speaks it, else the narrator).
For EVERY line choose:
- "set": where it happens (%s), keeping the same place until the story moves;
- "who": the cast names on screen (1-3), always including the speaker;
- "talker": the speaker's name, or "" for the narrator;
- "emo": the main character's face (%s);
- "action": what they do on this line (%s), acting out what the line says (walks in, hugs, sleeps, dances...);
- "prop": one object the line is about, or none (%s);
- "fx": an effect, or none (%s).

Return JSON: {"lines": [{"n": 1, "set": "...", "who": ["..."], "talker": "...", "emo": "...", "action": "...", "prop": "...", "fx": "..."}, ...]}

%s"""

WORDS = {  # what to guess from the script when the model gives nothing useful
    "kinds": {k: k for k in KINDS if k != "person"} | {"kitten": "cat", "puppy": "dog", "bunny": "rabbit", "parrot": "bird",
                                                         "owl": "bird", "chick": "bird", "hamster": "mouse", "piglet": "pig"},
    "sets": {"kitchen": "kitchen", "cook": "kitchen", "bed": "bedroom", "sleep": "bedroom", "office": "office", "boss": "office",
             "work": "office", "cafe": "cafe", "coffee": "cafe", "street": "street", "city": "street", "night": "night",
             "park": "park", "garden": "park", "beach": "beach", "sea": "beach", "school": "school", "class": "school",
             "teacher": "school", "shop": "shop", "store": "shop", "mall": "shop", "space": "space", "moon": "space",
             "forest": "forest", "jungle": "forest", "party": "party", "birthday": "party", "wedding": "party"},
}


def _ask(prompt, schema):
    if gemini.has_key():
        try:
            raw = gemini.generate(prompt, 0.4, json_mode=True)
            return json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        except Exception:
            pass
    return llm.chat([{"role": "user", "content": prompt}], schema=schema, temperature=0.3, timeout=600)


def _slug(name):
    return re.sub(r"[^a-z0-9]+", "-", (name or "x").lower()).strip("-") or "x"


def split(sents):
    """'NAME: line' → who + say. Unlabelled lines and NARRATOR lines are the narrator's (who = "")."""
    out = []
    for s in sents:
        say, who = s["say"], ""
        m = SPEAKER.match(say)
        if m and len(m.group(1).split()) <= 3:
            name = m.group(1).strip().upper()
            say = say[m.end():].strip()
            who = "" if name.replace(" ", "") in NARRATOR else name
        out.append(dict(s, say=say, who=who))
    return out


def _guess_cast(script, speakers):
    t = (script or "").lower()
    cast = [{"name": n, "kind": "person"} for n in speakers]
    for w, k in WORDS["kinds"].items():
        if re.search(r"\b%ss?\b" % w, t) and not any(c["kind"] == k for c in cast):
            cast.append({"name": w.upper(), "kind": k})
    if not any(c["kind"] == "person" for c in cast) and (re.search(r"\b(couple|husband|wife|boyfriend|girlfriend|date)\b", t) or not cast):
        cast = [{"name": "TOM", "kind": "person", "gender": "man"}, {"name": "MIA", "kind": "person", "gender": "woman"}] + cast
    if re.search(r"\b(kid|son|daughter|child|baby)\b", t) and not any(c.get("age") == "kid" for c in cast):
        cast.append({"name": "KID", "kind": "person", "age": "kid"})
    return cast[:5]


def _clean_cast(raw, speakers, script):
    seen, cast = set(), []
    for i, c in enumerate(raw or []):
        if not isinstance(c, dict) or not str(c.get("name") or "").strip():
            continue
        name = str(c["name"]).strip().upper()[:18]
        if name in seen or name in NARRATOR:
            continue
        seen.add(name)
        kind = c.get("kind") if c.get("kind") in KINDS else "person"
        a = {"id": _slug(name), "name": name.title(), "kind": kind}
        for k, allowed in (("gender", ("man", "woman", "neutral")), ("age", ("adult", "kid", "elder")),
                           ("skin", ("light", "tan", "brown", "dark")),
                           ("hair", ("short", "long", "bun", "curly", "bald", "hijab", "ponytail", "spiky")),
                           ("hairColor", ("black", "brown", "blonde", "red", "grey", "white")), ("color", COLORS)):
            if c.get(k) in allowed:
                a[k] = c[k]
        a["glasses"], a["beard"] = bool(c.get("glasses")), bool(c.get("beard")) and a.get("gender") != "woman"
        if kind == "person" and "skin" not in a:
            a["skin"] = ("light", "tan", "brown", "dark")[i % 4]
        cast.append(a)
    for n in speakers:  # everyone who speaks is in the cast
        if _slug(n) not in {a["id"] for a in cast}:
            cast.append({"id": _slug(n), "name": n.title(), "kind": "person", "skin": "tan"})
    return cast[:6]


def prepare(sents, script_text, step, narrator_voice=None):
    """Before the voice is recorded: (info, lines). info = {"cast": [...]}; each line keeps its say and gets who/voice."""
    lines = split(sents)
    speakers = list(dict.fromkeys(x["who"] for x in lines if x["who"]))
    step("Casting the cartoon")
    raw = []
    try:
        got = _ask(CAST_PROMPT % (", ".join(k for k in KINDS if k != "person"), script_text[:6000]), CAST_SCHEMA)
        raw = (got or {}).get("cast") or [] if isinstance(got, dict) else []
    except Exception as e:
        step("Couldn't ask for the cast (%s); reading it from the script" % str(e)[:60])
    cast = _clean_cast(raw, speakers, script_text)
    if len([a for a in cast if a["id"] not in {_slug(s) for s in speakers}]) == 0 and not raw:
        cast = _clean_cast(_guess_cast(script_text, speakers), speakers, script_text)
    step("Cast: %s" % ", ".join("%s (%s)" % (a["name"], a["kind"] if a["kind"] != "person" else a.get("age", "adult"))
                                for a in cast))
    by = {a["id"]: a for a in cast}
    used = {"man": 0, "woman": 0, "kid": 0, "animal": 0}
    voice_of = {}
    for a in cast:
        group = "animal" if a["kind"] != "person" else "kid" if a.get("age") == "kid" else ("woman" if a.get("gender") == "woman" else "man")
        pool = VOICES[group]
        v = pool[used[group] % len(pool)]
        used[group] += 1
        pitch = "+18Hz" if group == "animal" else "-6Hz" if a.get("age") == "elder" else "+0Hz"
        rate = 1.06 if group in ("animal", "kid") else 0.94 if a.get("age") == "elder" else 1.02
        voice_of[a["id"]] = {"voice": v, "pitch": pitch, "rate": rate}
    n = len(lines)
    for i, x in enumerate(lines):
        aid = _slug(x["who"]) if x["who"] else ""
        x["who"] = aid if aid in by else ""
        if x["who"]:
            x.update(voice_of[x["who"]])
        elif narrator_voice:
            x["voice"] = narrator_voice
        x["beat"] = x.get("beat") or ("hook" if i == 0 else "cta" if i == n - 1 and re.search(r"\b(follow|subscribe)\b", x["say"], re.I) else "story")
        x["gap"] = 0.25
    return {"cast": cast, "narrator": any(not x["who"] for x in lines)}, lines


def _guess_set(text, last):
    t = text.lower()
    for w, s in WORDS["sets"].items():
        if re.search(r"\b%s" % w, t):
            return s
    return last or "home"


def plan(tj, lines, info, step=None):
    """One scene per spoken line. Returns (accent, scenes)."""
    step = step or (lambda s: None)
    cast = info.get("cast") or []
    ids = {a["id"] for a in cast}
    names = {a["name"].upper(): a["id"] for a in cast}
    sents = tj.get("sentences") or []
    step("Directing the cartoon (%d lines)" % len(sents))
    acts = {}
    try:
        listing = "\n".join("%d. %s%s" % (i + 1, ((lines[i]["who"] or "").upper() + ": ") if i < len(lines) and lines[i]["who"] else "",
                                          st.get("say", "")) for i, st in enumerate(sents))
        got = _ask(LINE_PROMPT % (", ".join("%s (%s)" % (a["name"].upper(), a["kind"] if a["kind"] != "person" else
                                                          "%s %s" % (a.get("age", "adult"), a.get("gender", "")))
                                            for a in cast),
                                  ", ".join(SETS), ", ".join(EMOS), ", ".join(ACTIONS), ", ".join(PROPS), ", ".join(FXS), listing),
                   LINE_SCHEMA)
        for k, a in enumerate((got or {}).get("lines") or []):
            if isinstance(a, dict):
                acts[int(a.get("n") or k + 1)] = a
    except Exception as e:
        step("Couldn't ask for the directions (%s); simple staging" % str(e)[:60])
    scenes, last_set, last_who = [], "", []
    for i, st in enumerate(sents):
        a = acts.get(i + 1, {})
        line = lines[i] if i < len(lines) else {"who": ""}
        say = st.get("say", "")
        cta = i == len(sents) - 1 and bool(re.search(r"\b(follow|subscribe)\b", say, re.I))
        talker = line.get("who") or names.get(str(a.get("talker") or "").upper(), "")
        if talker not in ids:
            talker = ""
        who = [names.get(str(w).upper()) or (_slug(w) if _slug(w) in ids else None) for w in (a.get("who") or [])]
        who = [w for w in dict.fromkeys(who) if w][:3]
        if talker and talker not in who:
            who = ([talker] + who)[:3]
        if not who:  # the story's characters stay on screen; a narrator line shows whoever it mentions
            said = [x["id"] for x in cast if re.search(r"\b%s\b" % re.escape(x["name"].lower()), say.lower())
                    or (x["kind"] != "person" and re.search(r"\b%s" % x["kind"], say.lower()))]
            who = (said or last_who or [x["id"] for x in cast[:2]])[:3]
        set_ = a.get("set") if a.get("set") in SETS else _guess_set(say, last_set)
        emo = a.get("emo") if a.get("emo") in EMOS else ("happy" if cta else "neutral")
        action = a.get("action") if a.get("action") in ACTIONS else ("walk" if i == 0 else "talk" if talker else "idle")
        prop = a.get("prop") if a.get("prop") in PROPS and a.get("prop") != "none" else ""
        fx = a.get("fx") if a.get("fx") in FXS and a.get("fx") != "none" else ""
        shot = "wide" if i == 0 or cta or len(who) == 1 and i % 2 == 0 or not talker else ("close" if i % 3 else "wide")
        scenes.append({"id": "a%d" % i, "s": i, "beat": "cta" if cta else ("hook" if i == 0 else "story"), "kind": "anim",
                       "anim": {"set": set_, "who": who, "talker": talker, "emo": emo, "action": action, "prop": prop, "fx": fx,
                                "shot": shot, "cta": cta}})
        last_set, last_who = set_, who
    return "#FFC83D", scenes
