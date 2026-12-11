"""Story looks: Stick Figure Story, Clay 3D, Whiteboard Explainer, Kinetic Type and Text Message Story.

Every look shows the same plan, one scene per spoken line: a short headline, an icon, what the stick figure does,
the mood, a number if the line has one, and who says it (text messages). The local model plans it; if it can't,
simple rules fill it in, so a video is always made. Nothing here needs pictures from the internet.
"""
import json
import os
import re

from . import llm

LOOKS = {"stick": "Stick Figure Story", "clay": "Clay 3D", "board": "Whiteboard Explainer", "kinetic": "Kinetic Type",
         "chat": "Text Message Story"}
ACCENT = {"stick": "#E8452C", "clay": "#FF8A5B", "board": "#2563EB", "kinetic": "#FFD23F", "chat": "#0A84FF"}
ACTS = ["stand", "walk", "run", "point", "think", "idea", "cheer", "sad", "shrug", "talk", "fall", "work", "wave", "jump"]
MOODS = ["happy", "excited", "calm", "serious", "sad", "surprised", "angry", "funny"]
ICONS = """heart star lightbulb brain rocket target trophy dollar-sign piggy-bank wallet credit-card chart-line trending-up
trending-down clock calendar alarm-clock house building-2 car plane ship globe map-pin mountain sun moon cloud-rain snowflake
flame droplet leaf tree-pine flower-2 dog cat bird fish bug user users baby graduation-cap book-open pencil briefcase laptop
smartphone camera music gamepad-2 gift shopping-cart coffee utensils pizza apple dumbbell heart-pulse pill stethoscope shield
lock key bell mail message-circle phone wifi zap battery-low sparkles crown gem scale gavel flag puzzle magnet hourglass eye
smile frown angry laugh handshake thumbs-up thumbs-down check x circle-help triangle-alert skull ghost megaphone newspaper
film palette wrench settings bot cpu banknote coins store factory bike train footprints party-popper cake hand-coins
chart-column search mic video headphones shirt bed trash-2 recycle sprout cloud-lightning umbrella earth atom
flask-conical microscope dna hammer anchor compass map medal award timer infinity rainbow sunrise waves""".split()

# a word in the line → an icon (the fallback when the model can't plan)
WORD_ICON = [
    (r"money|cash|dollar|salary|price|cost|pay|paid|income|rich|\$", "dollar-sign"), (r"sav(e|ing)|bank", "piggy-bank"),
    (r"invest|grow(th)?|profit|rise|up\b", "trending-up"), (r"loss|lose|drop|fall|crash|down\b", "trending-down"),
    (r"idea|think|realis|realiz|clever|smart", "lightbulb"), (r"brain|mind|memory|learn|study", "brain"),
    (r"love|heart|crush|date|wife|husband|girlfriend|boyfriend|partner", "heart"), (r"time|hour|minute|late|clock|wait", "clock"),
    (r"day|week|month|year|monday|weekend|calendar", "calendar"), (r"morning|wake|alarm|sleep", "alarm-clock"),
    (r"home|house|room|kitchen", "house"), (r"work|job|office|boss|career|business", "briefcase"), (r"car|drive|traffic", "car"),
    (r"travel|trip|flight|plane|holiday|vacation", "plane"), (r"world|global|country|earth", "earth"), (r"goal|aim|focus|target", "target"),
    (r"win|won|success|champion|best|first", "trophy"), (r"start|launch|fast|quick|boost", "rocket"), (r"phone|text|call|app", "smartphone"),
    (r"computer|laptop|code|software|online|internet", "laptop"), (r"ai\b|robot|bot|automat", "bot"), (r"food|eat|hungry|dinner|lunch", "utensils"),
    (r"pizza", "pizza"), (r"coffee|tea", "coffee"), (r"gym|fit|exercise|workout|muscle", "dumbbell"), (r"health|doctor|sick|ill|hospital", "stethoscope"),
    (r"dog|puppy", "dog"), (r"cat|kitten", "cat"), (r"bird", "bird"), (r"fish", "fish"), (r"kid|child|baby|son|daughter", "baby"),
    (r"friend|people|team|family|together|everyone", "users"), (r"school|class|exam|teacher|student|graduat", "graduation-cap"),
    (r"book|read|story", "book-open"), (r"write|note|plan", "pencil"), (r"music|song|sing", "music"), (r"game|play", "gamepad-2"),
    (r"gift|present|birthday", "gift"), (r"shop|buy|store|sale", "shopping-cart"), (r"safe|protect|secure", "shield"),
    (r"secret|password|lock", "lock"), (r"danger|warning|careful|mistake|problem|wrong", "triangle-alert"), (r"question|why|how|what|\?", "circle-help"),
    (r"happy|smile|joy|glad", "smile"), (r"sad|cry|upset|lonely", "frown"), (r"angry|mad|furious", "angry"), (r"funny|laugh|joke|lol", "laugh"),
    (r"yes|right|correct|done|agree", "check"), (r"no\b|never|stop|don't|wrong", "x"), (r"energy|power|electric|fast", "zap"),
    (r"magic|amazing|wow|special", "sparkles"), (r"king|queen|royal|boss|leader", "crown"), (r"fire|hot|burn", "flame"), (r"rain|storm", "cloud-rain"),
    (r"sun|summer|bright", "sun"), (r"night|moon|dark", "moon"), (r"tree|nature|forest|plant|green", "tree-pine"), (r"sea|ocean|beach|wave", "waves"),
    (r"news|report", "newspaper"), (r"video|film|movie", "film"), (r"camera|photo|picture", "camera"), (r"deal|agree|partner", "handshake"),
    (r"science|experiment", "flask-conical"), (r"search|find|look", "search"), (r"key|unlock|secret", "key"), (r"medal|award|prize", "medal"),
]
WORD_ACT = [(r"\?|wonder|think|why|how come|maybe", "think"), (r"idea|realis|realiz|figured|discover", "idea"),
            (r"win|won|yes!|finally|success|happy|celebrat|amazing", "cheer"), (r"sad|lost|lose|fail|cry|broke|tired", "sad"),
            (r"walk|go to|went|move|journey|travel", "walk"), (r"run|rush|hurry|fast|chase", "run"), (r"fell|fall|trip|crash|oops", "fall"),
            (r"work|build|code|write|make|study", "work"), (r"look|see|this|here|these", "point"), (r"say|said|told|tell|ask|answer", "talk"),
            (r"don't know|whatever|who knows", "shrug"), (r"hi\b|hello|welcome|bye", "wave"), (r"jump|excited|can't wait", "jump")]
STOP = set("""a an the and or but if so to of in on at for with from by is are was were be been being it its this that these those
i you he she we they me him her us them my your his our their as do does did not no yes just very really can could will would
should have has had what when where who why how than then there here about into over out up down all any some more most such
only own same too also get got go going went say said one like""".split())
SPEAKER = re.compile(r"^\s*([A-Za-z][A-Za-z .'-]{0,24}?)\s*:\s*(.+)$")

PROMPT = """You plan a short animated video, one scene per spoken line. For EVERY numbered line give:
- head: the 2 to 5 most important words of the line, to show big on screen (words from the line itself)
- icon: one icon that shows the line's idea, from this list: %s
- act: what a stick figure does while the line is said, from: %s
- mood: from: %s
- num: a number, price, percent or year from the line if it has one (as written, e.g. "$500", "3", "90%%"), else ""
Answer as JSON: {"lines": [{"n": 1, "head": "...", "icon": "...", "act": "...", "mood": "...", "num": ""}, ...]}

Lines:
%s"""
SCHEMA = {"type": "object", "properties": {"lines": {"type": "array", "items": {"type": "object", "properties": {
    "n": {"type": "integer"}, "head": {"type": "string"}, "icon": {"type": "string", "enum": ICONS},
    "act": {"type": "string", "enum": ACTS}, "mood": {"type": "string", "enum": MOODS}, "num": {"type": "string"}},
    "required": ["n", "head", "icon", "act", "mood", "num"]}}}, "required": ["lines"]}

# two clear neural voices for a texting story (the narrator's own voice is used when there's one speaker)
CHAT_VOICES = ["en-US-AvaMultilingualNeural", "en-US-AndrewMultilingualNeural", "en-GB-SoniaNeural", "en-US-BrianMultilingualNeural"]


def is_story(look):
    return look in LOOKS


def prepare(sents, look, narrator_voice=""):
    """Before the voice is recorded: 'NAME: line' labels are taken off what's spoken (kept as the speaker) and, for
    text messages, each person gets a voice of their own. Returns (info, sentences for the voice)."""
    out, people = [], []
    for s in sents:
        say, who = s.get("say", ""), ""
        m = SPEAKER.match(say)
        if m and len(m.group(1).split()) <= 3 and m.group(1).strip().upper() not in ("NOTE", "HTTP", "HTTPS", "TIP", "STEP"):
            who, say = m.group(1).strip(), m.group(2).strip()
            if who.upper() in ("NARRATOR", "VOICEOVER", "VO", "VOICE OVER"):
                who = ""
        if who and who not in people:
            people.append(who)
        out.append(dict(s, say=say, show=say, who=who))
    if look == "chat" and len(people) >= 2:
        voices = [narrator_voice] + [v for v in CHAT_VOICES if v != narrator_voice] if narrator_voice else CHAT_VOICES
        for x in out:
            if x["who"]:
                x["voice"] = voices[people.index(x["who"]) % len(voices)]
    me = people[0] if people else ""
    return {"look": look, "people": people, "me": me}, out


def _guess(text):
    low = text.lower()
    icon = next((ic for pat, ic in WORD_ICON if re.search(pat, low)), "sparkles")
    act = next((a for pat, a in WORD_ACT if re.search(pat, low)), "stand")
    # the headline: the run of 2-5 words with the most meaning, read as a phrase (no stop words at its ends)
    toks = re.findall(r"[A-Za-z0-9$%'’]+", text)
    best, score = toks[:4], -9.0
    for a in range(len(toks)):
        for n in range(2, 6):
            win = toks[a:a + n]
            while win and win[0].lower() in STOP:
                win = win[1:]
            while win and win[-1].lower() in STOP:
                win = win[:-1]
            if not win:
                continue
            content = [w for w in win if w.lower() not in STOP]
            sc = sum(min(len(w), 8) for w in content) / 4.0 - 0.6 * (len(win) - len(content)) - (1.5 if len(content) < 2 else 0)
            if sc > score:
                best, score = win, sc
    head = " ".join(best)[:40] or text[:30]
    num = re.search(r"[$£€]?\d[\d,.]*\s?(%|percent|k|m|bn|million|billion|years?|months?|days?|hours?)?", text)
    mood = "sad" if act == "sad" else "excited" if act in ("cheer", "jump") else "surprised" if "!" in text else "calm"
    return {"head": head, "icon": icon, "act": act, "mood": mood, "num": num.group(0).strip() if num else ""}


def _icon_svg(project, name):
    """The icon's drawing (Lucide, ISC licence) as inner SVG, each stroke ready to be drawn on."""
    try:
        with open(os.path.join(project, "node_modules", "lucide-static", "icons", name + ".svg"), encoding="utf-8") as f:
            svg = f.read()
        inner = re.search(r"<svg[^>]*>(.*)</svg>", svg, re.S).group(1)
        inner = re.sub(r"<!--.*?-->", "", inner, flags=re.S).strip()
        return re.sub(r"<(path|circle|rect|line|polyline|polygon|ellipse)\b", r'<\1 pathLength="1"', inner)
    except Exception:
        return ""


def _ask(prompt, schema):
    from . import gemini
    if gemini.has_key():
        try:
            raw = gemini.generate(prompt, 0.4, json_mode=True)
            return json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        except Exception:
            pass
    return llm.chat([{"role": "user", "content": prompt}], schema=schema, temperature=0.3, timeout=600)


def plan(tj, info, look, project, step=None):
    """One scene per spoken line. Never fails: the model's plan where it gives one, simple rules everywhere else."""
    step = step or (lambda s: None)
    sents = tj.get("sentences") or []
    step("Planning the %s scenes (%d lines)" % (LOOKS.get(look, look), len(sents)))
    got = {}
    try:
        listing = "\n".join("%d. %s" % (i + 1, st.get("say", "")) for i, st in enumerate(sents))
        ans = _ask(PROMPT % (", ".join(ICONS), ", ".join(ACTS), ", ".join(MOODS), listing), SCHEMA)
        for k, a in enumerate((ans or {}).get("lines") or []):
            if isinstance(a, dict):
                got[int(a.get("n") or k + 1)] = a
    except Exception as e:
        step("Couldn't ask for a plan (%s); using simple rules" % str(e)[:60])
    people = info.get("people") or []
    scenes, cache = [], {}
    for i, st in enumerate(sents):
        say = st.get("say", "")
        g, a = _guess(say), got.get(i + 1, {})
        head = str(a.get("head") or "").strip()
        said = set(re.findall(r"[a-z0-9']+", say.lower()))
        head = head if 0 < len(head) <= 48 and set(re.findall(r"[a-z0-9']+", head.lower())) & said else g["head"]
        icon = a.get("icon") if a.get("icon") in ICONS else g["icon"]
        if icon not in cache:
            cache[icon] = _icon_svg(project, icon)
        num = str(a.get("num") or "").strip()[:12]
        num = num if num and re.search(r"\d", num) and re.sub(r"[^\d]", "", num) in re.sub(r"[^\d]", "", say) else g["num"]
        who = st.get("who") or ""
        cta = i == len(sents) - 1 and bool(re.search(r"\b(follow|subscribe|share|comment)\b", say, re.I))
        scenes.append({"id": "st%d" % i, "s": i, "beat": "cta" if cta else ("hook" if i == 0 else "story"), "kind": "story",
                       "story": {"head": head, "icon": icon, "svg": cache[icon], "act": a.get("act") if a.get("act") in ACTS else g["act"],
                                 "mood": a.get("mood") if a.get("mood") in MOODS else g["mood"], "num": num, "who": who,
                                 "me": bool(who) and who == (info.get("me") or ""), "cta": cta}})
    if look == "chat" and len(people) < 2:  # a narrated script as texts: the narrator texts the viewer
        for sc in scenes:
            sc["story"]["me"] = False
    return ACCENT.get(look, "#FFD23F"), scenes


def info_for(look, title, info):
    return {"look": look, "title": title, "people": info.get("people") or [], "me": info.get("me") or ""}
