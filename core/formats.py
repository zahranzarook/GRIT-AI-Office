"""Ready-made video formats for businesses and creators (product promo, sale, before & after, menu, top 5, podcast
clip, news flash…). Each is a fixed, animated design; the local model only fills in the words: one scene per spoken
line (its headline, a short line under it, a number, an icon and its part in the format) plus a few details for the
whole video (the product, the price, the date…). When the model can't plan, simple rules fill everything in, so a
video is always made. Rendered by video-engine/src/videos/auto/styles/Formats.tsx.
"""
import re
import wave

# id: (name, category, what it looks like, best for, music, accent, uses pictures)
FORMATS = {
    # ── for selling ──
    "promo": ("Product promo ad", "sell", "Your product floats in on a bold colour stage: its best points, the price and a 'Shop now' ending.",
              "Products, launches, online shops", "upbeat", "#FF5A36", True),
    "sale": ("Sale & offer", "sell", "Huge discount, moving stripes and a countdown to the end of the offer.",
             "Discounts, flash sales, seasonal offers", "upbeat", "#FF2E63", False),
    "beforeafter": ("Before & after", "sell", "A slider wipes from the 'before' to the 'after', with the result called out.",
                    "Salons, cleaning, renovation, fitness, clinics", "playful", "#2EC4B6", True),
    "menu": ("Menu & price list", "sell", "Dishes or services slide in on an elegant card, each with its price.",
             "Restaurants, cafés, salons, any price list", "chill", "#E9B44C", True),
    "property": ("Property tour", "sell", "Full-screen photos with beds, size and price chips and a map pin dropping on the area.",
                 "Real estate listings and rentals", "corporate", "#3A86FF", True),
    "review": ("Customer review", "sell", "Stars fill in one by one and the customer's own words appear, quote by quote.",
               "Real reviews and testimonials you paste in", "chill", "#FFB703", False),
    "event": ("Event & launch", "sell", "A calendar date flips in with the place, a countdown and how to book.",
              "Events, openings, launches, webinars", "upbeat", "#8338EC", False),
    "hiring": ("We're hiring", "sell", "'We're hiring' in big type, the role, its perks as chips and how to apply.",
               "Job posts and team growth", "corporate", "#06D6A0", False),
    # ── for creators ──
    "top5": ("Top 5 countdown", "create", "A giant rank number flips for each item, counting down to number one.",
             "'5 best…', '3 mistakes…', rankings", "tech", "#F72585", False),
    "howto": ("How-to steps", "create", "Numbered steps with an icon drawn for each and a progress bar.",
              "Tutorials, tips, recipes, guides", "corporate", "#4361EE", True),
    "versus": ("This vs that", "create", "A split screen: each point lands on its side, then the winner gets the crown.",
               "Comparisons, product battles, choices", "tech", "#FF006E", False),
    "myth": ("Myth vs fact", "create", "A red MYTH stamp, then a green FACT stamp with the truth.",
             "Busting misconceptions in any niche", "playful", "#2EC4B6", False),
    "podcast": ("Podcast clip", "create", "A sound wave moving with the voice, big captions and the show's name.",
                "Podcast and interview clips, voice notes", "lofi", "#7B61FF", False),
    "roundup": ("Weekly news roundup", "create", "This week's stories as quick headline cards with a ticker.",
                "News recaps, weekly updates, industry news", "news", "#E63946", True),
    # ── motion & tech ──
    "appshow": ("App showcase", "motion", "Your app's screens in a 3D phone that turns, taps and scrolls.",
                "Apps, websites, software, digital products", "tech", "#5B5BFF", True),
    "datastory": ("Data story", "motion", "Bars, lines and counters grow in time with the voice.",
                  "Facts, prices, growth, comparisons with numbers", "corporate", "#00B4D8", False),
    "diagram": ("Explainer diagram", "motion", "Boxes and arrows draw themselves, step by step, into a clear flow.",
                "Processes, systems, how things connect", "corporate", "#2A9D8F", False),
    "boldtype": ("Bold statement", "motion", "Giant outlined and solid type that splits, stretches and inverts on the beat.",
                 "Bold claims, slogans, brand statements", "upbeat", "#FFFFFF", False),
    "particles": ("Particle flow", "motion", "Glowing particles swirl and gather into each idea's icon.",
                  "Ideas, tech, inspiration, premium brands", "cinematic", "#7DF9FF", False),
    "liquid": ("Liquid shapes", "motion", "Smooth morphing colour shapes behind clean, modern text.",
               "Modern brands, beauty, lifestyle, design", "chill", "#FF7AB6", False),
    "terminal": ("Code & terminal", "motion", "A terminal window types each idea as a command, with its answer.",
                 "AI, coding, tech tips and tools", "tech", "#3DDC84", False),
    "beat": ("Beat visualiser", "motion", "Rings and bars pulse with the voice and music behind big words.",
             "Quotes, motivation, music, hype posts", "upbeat", "#FFD60A", False),
    "parallax": ("Photo parallax", "motion", "Photos with depth: slow camera moves, layered text and light sweeps.",
                 "Travel, places, products, stories with photos", "cinematic", "#FFB86B", True),
    "newsflash": ("News flash", "motion", "Breaking-news graphics: a red banner, lower thirds and a ticker.",
                  "Breaking news, announcements, updates", "news", "#E10600", True),
}
CATEGORIES = {"sell": "For selling", "create": "For creators", "story": "Stories & characters", "motion": "Motion & tech"}
MUSIC = ["upbeat", "corporate", "lofi", "cinematic", "playful", "tech", "chill", "news"]

# the part each line plays in its format (the model picks; rules fill in)
PARTS = {
    "promo": ["hook", "feature", "price", "cta"], "sale": ["hook", "discount", "item", "deadline", "cta"],
    "beforeafter": ["before", "after", "result", "cta"], "menu": ["intro", "item", "cta"],
    "property": ["intro", "feature", "price", "location", "cta"], "review": ["intro", "quote", "rating", "cta"],
    "event": ["what", "date", "place", "detail", "cta"], "hiring": ["hook", "role", "perk", "apply"],
    "top5": ["intro", "rank", "cta"], "howto": ["intro", "step", "tip", "cta"], "versus": ["intro", "a", "b", "verdict", "cta"],
    "myth": ["intro", "myth", "fact", "cta"], "podcast": ["line"], "roundup": ["intro", "story", "cta"],
    "appshow": ["hook", "screen", "feature", "cta"], "datastory": ["intro", "stat", "compare", "cta"],
    "diagram": ["intro", "node", "result", "cta"], "boldtype": ["line"], "particles": ["line"], "liquid": ["line"],
    "terminal": ["intro", "command", "result", "cta"], "beat": ["line"], "parallax": ["line"], "newsflash": ["headline", "detail", "quote", "cta"],
}
HOW = {  # what the planner should do for each format
    "promo": "The product is the hero. 'feature' lines are its selling points; put the price in num on the 'price' line.",
    "sale": "Find the discount (e.g. '30%') and the deadline. 'item' lines name what's on sale.",
    "beforeafter": "Lines describing the problem are 'before'; lines describing the result are 'after'.",
    "menu": "Every dish, product or service with its price is an 'item': head = its name, num = its price.",
    "property": "head = the feature in 2-4 words (e.g. '3 bedrooms', 'sea view'); num = beds, size or price when said.",
    "review": "Quote the customer's own words in head (short). Put the star rating (e.g. '5') in num on the 'rating' line.",
    "event": "Find the date, time and place. head = the event's name on 'what' lines.",
    "hiring": "head on 'role' lines = the job title; 'perk' lines = one benefit each.",
    "top5": "'rank' lines introduce one ranked item each: head = the item, num = its rank as said (5, 4, 3, 2, 1).",
    "howto": "'step' lines are numbered steps in order: head = the action in 2-5 words.",
    "versus": "Name the two sides (a and b). Each point is about side 'a' or 'b'; the conclusion is the 'verdict'.",
    "myth": "A belief people have is a 'myth'; the truth that follows is a 'fact'.",
    "podcast": "Every line is 'line'; head = its strongest 2-5 words.",
    "roundup": "Each news story is a 'story': head = the headline in 3-7 words, sub = one detail.",
    "appshow": "head = what the app does on that line, like a screen title; sub = a short UI label or detail.",
    "datastory": "Every number, price, percent or year goes in num; 'compare' lines compare two numbers.",
    "diagram": "Each step of the process is a 'node' (head = 1-3 words); the outcome is the 'result'.",
    "terminal": "head = the idea written like a short command (lowercase, e.g. 'find leads --city dubai'); sub = its answer.",
    "newsflash": "The first line is the 'headline'; head = a punchy headline; sub = a short detail.",
}
PROMPT = """You plan a short video in the "%s" format: %s %s
For EVERY numbered line give:
- head: the line's headline, 2 to 6 words taken from the line
- sub: a short line under it, 0 to 9 words, from the line (can be "")
- num: a number, price, percent, date or rating from the line, as written (e.g. "$49", "30%%", "5"), else ""
- icon: one icon from: %s
- part: from: %s
Also give, for the whole video, anything the script says (else ""): item (the product, show, role or event name),
price, old_price, discount, date, place, a and b (the two sides being compared), rating, person (the reviewer), cta
(the call to action in 2-4 words), and items: the list of {name, price} for a menu or price list.
Answer as JSON: {"lines": [{"n": 1, "head": "", "sub": "", "num": "", "icon": "", "part": ""}], "item": "", "price": "",
"old_price": "", "discount": "", "date": "", "place": "", "a": "", "b": "", "rating": "", "person": "", "cta": "", "items": []}

Lines:
%s"""


def is_format(look):
    return look in FORMATS


# each look's own colours (bg, ink, accent): matches video-engine styles/Formats.tsx
PALETTE = {
    "promo": ("#141018", "#FFFFFF", "#FF5A36"), "sale": ("#0F0F12", "#FFFFFF", "#FF2E63"), "beforeafter": ("#0E1116", "#FFFFFF", "#2EC4B6"),
    "menu": ("#15120E", "#F5EBDD", "#E9B44C"), "property": ("#0B1220", "#FFFFFF", "#3A86FF"), "review": ("#FFF8EE", "#1D1D1F", "#FFB703"),
    "event": ("#140B2E", "#FFFFFF", "#8338EC"), "hiring": ("#08201A", "#FFFFFF", "#06D6A0"), "top5": ("#0D0D12", "#FFFFFF", "#F72585"),
    "howto": ("#F4F6FB", "#10131A", "#4361EE"), "versus": ("#0D0D12", "#FFFFFF", "#FF006E"), "myth": ("#101014", "#FFFFFF", "#2EC4B6"),
    "podcast": ("#130B26", "#FFFFFF", "#7B61FF"), "roundup": ("#F2F1EE", "#111111", "#E63946"), "appshow": ("#0A0A18", "#FFFFFF", "#5B5BFF"),
    "datastory": ("#061922", "#EAF7FB", "#00B4D8"), "diagram": ("#0D1918", "#EAF5F3", "#2A9D8F"), "boldtype": ("#0A0A0A", "#FFFFFF", "#FFFFFF"),
    "particles": ("#02040A", "#FFFFFF", "#7DF9FF"), "liquid": ("#FFF0F6", "#1B1020", "#FF7AB6"), "terminal": ("#090C0A", "#D7FFE3", "#3DDC84"),
    "beat": ("#09090B", "#FFFFFF", "#FFD60A"), "parallax": ("#0B0B0C", "#FFFFFF", "#FFB86B"), "newsflash": ("#0A0F1E", "#FFFFFF", "#E10600"),
}


def styles():
    """(id, name, what it looks like, best for) for the style picker, in order."""
    return [(k, v[0], v[2], v[3]) for k, v in FORMATS.items()]


def wants_pictures(look):
    return bool(FORMATS.get(look, (0,) * 7)[6])


def schema(look):
    from . import story
    line = {"type": "object", "properties": {"n": {"type": "integer"}, "head": {"type": "string"}, "sub": {"type": "string"},
                                             "num": {"type": "string"}, "icon": {"type": "string", "enum": story.ICONS},
                                             "part": {"type": "string", "enum": PARTS[look]}},
            "required": ["n", "head", "sub", "num", "icon", "part"]}
    g = {k: {"type": "string"} for k in ("item", "price", "old_price", "discount", "date", "place", "a", "b", "rating", "person", "cta")}
    g["items"] = {"type": "array", "items": {"type": "object", "properties": {"name": {"type": "string"}, "price": {"type": "string"}},
                                             "required": ["name", "price"]}}
    g["lines"] = {"type": "array", "items": line}
    return {"type": "object", "properties": g, "required": ["lines"]}


# ─────────────────────────── the rules that fill in when the model can't ───────────────────────────
PRICE = re.compile(r"(?:[$£€]|aed|dhs?|usd|eur|gbp|rs\.?|inr|sar)\s?\d[\d,.]*|\d[\d,.]*\s?(?:aed|dhs?|dirhams?|dollars?|usd|euros?|pounds?|rupees?)", re.I)
PCT = re.compile(r"\d{1,3}\s?(?:%|percent)", re.I)
DATE = re.compile(r"\b(?:\d{1,2}(?:st|nd|rd|th)?\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*|"
                  r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{1,2}(?:st|nd|rd|th)?|"
                  r"(?:mon|tues|wednes|thurs|fri|satur|sun)day|tomorrow|tonight|this weekend)\b", re.I)
RANK = re.compile(r"\b(?:number|no\.?|#)\s*(\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten)\b|"
                  r"\b(first|second|third|fourth|fifth)\b", re.I)
WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
           "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5}
CTA = re.compile(r"\b(follow|subscribe|share|comment|shop|order|book|buy|visit|call|dm|message|apply|sign up|register|link in bio|tap|save this|try it|download|get yours|grab yours|join us)\b", re.I)


def _rule_part(look, i, n, say, prev):  # noqa: C901
    low = say.lower()
    parts = PARTS[look]
    last = i == n - 1
    if last and CTA.search(say) and "cta" in parts:
        return "cta"
    if look in ("podcast", "boldtype", "particles", "liquid", "beat", "parallax"):
        return "line"
    if look == "promo":
        return "hook" if i == 0 else "price" if PRICE.search(say) else "feature"
    if look == "sale":
        return ("hook" if i == 0 else "discount" if PCT.search(say) else "item" if PRICE.search(say)
                else "deadline" if DATE.search(say) or re.search(r"\b(ends?|until|last day|hurry)\b", low) else "item")
    if look == "beforeafter":
        if re.search(r"\b(after|now|result|transform|finally|new)\b", low):
            return "after"
        return "before" if i < max(1, n // 2) and prev != "after" else "after"
    if look == "menu":
        return "item" if PRICE.search(say) or re.search(r"\d", say) else ("intro" if i == 0 else "item")
    if look == "property":
        return "price" if PRICE.search(say) else "location" if re.search(r"\b(in|near|located|area|minutes from|walk)\b", low) else "intro" if i == 0 else "feature"
    if look == "review":
        return "rating" if re.search(r"\bstars?\b|\b\d(?:\.\d)?\s*/\s*5\b", low) else "intro" if i == 0 and not re.search(r"[\"“]", say) else "quote"
    if look == "event":
        return "date" if DATE.search(say) else "place" if re.search(r"\b(at|venue|location|join us in|held in)\b", low) else "what" if i == 0 else "detail"
    if look == "hiring":
        return "hook" if i == 0 else "apply" if re.search(r"\b(apply|send|cv|resume|email us)\b", low) else "role" if re.search(r"\b(looking for|role|position|hiring a|join as)\b", low) else "perk"
    if look == "top5":
        return "rank" if RANK.search(say) or i > 0 else "intro"
    if look == "howto":
        return "intro" if i == 0 else "tip" if re.search(r"\b(tip|bonus|pro tip|remember)\b", low) else "step"
    if look == "versus":
        if re.search(r"\b(winner|verdict|so which|overall|choose|go with|better choice)\b", low):
            return "verdict"
        return "intro" if i == 0 else ("a" if prev != "a" else "b")
    if look == "myth":
        if re.search(r"\b(truth|fact|actually|in reality|really|but)\b", low):
            return "fact"
        if re.search(r"\b(myth|people think|believe|they say|you've heard|common)\b", low):
            return "myth"
        return "intro" if i == 0 else ("fact" if prev == "myth" else "myth")
    if look == "roundup":
        return "intro" if i == 0 else "story"
    if look == "appshow":
        return "hook" if i == 0 else "screen" if i % 2 else "feature"
    if look == "datastory":
        return "stat" if re.search(r"\d", say) else "intro" if i == 0 else "compare"
    if look == "diagram":
        return "intro" if i == 0 else "result" if re.search(r"\b(so|result|that's how|end up|finally)\b", low) else "node"
    if look == "terminal":
        return "intro" if i == 0 else "result" if i == n - 1 else "command"
    if look == "newsflash":
        return "headline" if i == 0 else "quote" if re.search(r"[\"“]|\bsaid\b", say) else "detail"
    return parts[0]


def _globals_from_text(text):
    g = {}
    prices = [(m.group(0).strip(" .,;"), m.start()) for m in PRICE.finditer(text)]
    if prices:
        old = [p for p, at in prices if re.search(r"\b(was|were|before|instead of|regular(?:ly)?|usually|normally|from)\s*$",
                                                      text[max(0, at - 24):at], re.I)]
        now = [p for p, _ in prices if p not in old]
        g["price"] = (now or [prices[-1][0]])[0]
        if old:
            g["old_price"] = old[0]
    m = PCT.search(text)
    if m:
        g["discount"] = re.sub(r"\s?percent", "%", m.group(0), flags=re.I).replace(" ", "")
    m = DATE.search(text)
    if m:
        g["date"] = m.group(0)
    m = re.search(r"\b(\d(?:\.\d)?)\s*(?:stars?|/\s*5)\b", text, re.I)
    if m:
        g["rating"] = m.group(1)
    m = re.search(r"\b(.{2,30}?)\s+(?:vs\.?|versus|or)\s+(.{2,30}?)[?.!,]", text, re.I)
    if m:
        g["a"], g["b"] = m.group(1).split()[-3:], m.group(2).split()[:3]
        g["a"], g["b"] = " ".join(g["a"]).strip(" ,"), " ".join(g["b"]).strip(" ,")
    return g


def _short(s, n):
    s = re.sub(r"\s+", " ", str(s or "")).strip()
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0] + "…"


def plan(tj, look, project, step=None, images=None, title=""):
    """One scene per spoken line, plus the details for the whole video. Never fails."""
    from . import story
    step = step or (lambda s: None)
    sents = tj.get("sentences") or []
    name, _cat, _about, _best, _music, accent, pics = FORMATS[look]
    step("Planning the %s scenes (%d lines)" % (name, len(sents)))
    got, glob = {}, {}
    listing = "\n".join("%d. %s" % (i + 1, st.get("say", "")) for i, st in enumerate(sents))
    try:
        ans = story._ask(PROMPT % (name, FORMATS[look][2], HOW.get(look, ""), ", ".join(story.ICONS), ", ".join(PARTS[look]), listing),
                         schema(look)) or {}
        for k, a in enumerate(ans.get("lines") or []):
            if isinstance(a, dict):
                got[int(a.get("n") or k + 1)] = a
        glob = {k: v for k, v in ans.items() if k != "lines" and v}
    except Exception as e:
        step("Couldn't ask for a plan (%s); using simple rules" % str(e)[:60])
    text = " ".join(st.get("say", "") for st in sents)
    for k, v in _globals_from_text(text).items():
        glob.setdefault(k, v)
    glob = {k: (_short(v, 40) if isinstance(v, str) else v) for k, v in glob.items()}
    if isinstance(glob.get("items"), list):
        glob["items"] = [{"name": _short(x.get("name"), 32), "price": _short(x.get("price"), 12)}
                         for x in glob["items"] if isinstance(x, dict) and x.get("name")][:8]
    else:
        glob.pop("items", None)
    imgs = [im["src"] for im in (images or []) if im.get("src")] if pics else []
    scenes, cache, prev, rank_seen = [], {}, "", 0
    n = len(sents)
    for i, st in enumerate(sents):
        say = st.get("say", "")
        g, a = story._guess(say), got.get(i + 1, {})
        said = set(re.findall(r"[a-z0-9']+", say.lower()))
        head = str(a.get("head") or "").strip()
        head = head if 0 < len(head) <= 52 and set(re.findall(r"[a-z0-9']+", head.lower())) & said else g["head"]
        sub = _short(a.get("sub"), 64) if a.get("sub") else ""
        num = str(a.get("num") or "").strip()[:14]
        if num and not re.search(r"\d", num):
            num = ""
        num = num or g["num"]
        part = a.get("part") if a.get("part") in PARTS[look] else _rule_part(look, i, n, say, prev)
        if i == n - 1 and CTA.search(say):
            part = "cta" if "cta" in PARTS[look] else "apply" if look == "hiring" else part
        icon = a.get("icon") if a.get("icon") in story.ICONS else g["icon"]
        if icon not in cache:
            cache[icon] = story._icon_svg(project, icon)
        rank = 0
        if look == "top5" and part == "rank":
            m = RANK.search(say)
            tok = (m.group(1) or m.group(2) or "").lower() if m else ""
            rank = int(tok) if tok.isdigit() else WORDNUM.get(tok, 0)
            rank = rank or (int(num) if num.isdigit() and int(num) <= 10 else 0)
            rank_seen += 1
        if look in ("top5", "howto") and not a.get("head"):  # 'Number three: skipping the scale' → 'skipping the scale'
            bare = re.sub(r"(?i)^\W*(?:and\s+)?(?:number|no\.?|#|step)\s*(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten)\b[\s:,.-]*", "", say)
            if bare != say:
                head = story._guess(bare)["head"]
        if look == "sale" and part == "discount" and glob.get("discount") and not a.get("head"):
            head = "%s OFF" % glob["discount"]
        fmt = {"head": _short(head, 48), "sub": sub, "num": num, "icon": icon, "svg": cache[icon], "part": part, "rank": rank,
               "cta": part in ("cta", "apply")}
        if imgs and part not in ("cta",):
            fmt["img"] = imgs[len([s for s in scenes if s["fmt"].get("img")]) % len(imgs)]
        scenes.append({"id": "fm%d" % i, "s": i, "beat": "cta" if part == "cta" else ("hook" if i == 0 else "story"), "kind": "fmt",
                       "fmt": fmt})
        prev = part
    if look == "top5":  # count down: unnumbered ranks get the next number down from how many there are
        ranked = [s for s in scenes if s["fmt"]["part"] == "rank"]
        total = max([s["fmt"]["rank"] for s in ranked] + [len(ranked)])
        for k, s in enumerate(ranked):
            s["fmt"]["rank"] = s["fmt"]["rank"] or max(1, total - k)
    if look == "howto":
        k = 0
        for s in scenes:
            if s["fmt"]["part"] == "step":
                k += 1
                s["fmt"]["rank"] = k
    if look == "roundup":
        k = 0
        for s in scenes:
            if s["fmt"]["part"] == "story":
                k += 1
                s["fmt"]["rank"] = k
    glob["title"] = _short(title, 60)
    return accent, scenes, glob


def envelope(wav_path, fps=30):
    """The voice's loudness per video frame, 0-100 (drives the sound waves of Podcast clip and Beat visualiser)."""
    try:
        with wave.open(wav_path, "rb") as w:
            sr, ch, width, n = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.getnframes()
            raw = w.readframes(n)
        if width != 2:
            return []
        import array
        a = array.array("h", raw)
        step = max(1, int(sr / fps)) * ch
        out = []
        for i in range(0, len(a), step):
            chunk = a[i:i + step:max(1, ch * 4)]
            if not chunk:
                break
            out.append(sum(abs(x) for x in chunk) / len(chunk))
        peak = max(out) if out else 1
        return [int(min(100, 100 * v / (peak or 1) * 1.3)) for v in out]
    except Exception:
        return []


def default_settings(look):
    """The style's own settings, before the owner changes anything (colours come from the brand when it has them)."""
    music = FORMATS[look][4] if look in FORMATS else ""
    base = {"size": "m", "pace": "normal", "music": music or "off", "music_vol": 35, "captions": look == "podcast"}
    extra = {"sale": {"currency": "", "badge": "burst"}, "promo": {"currency": ""}, "menu": {"currency": "", "layout": "list"},
             "podcast": {"wave": "bars"}, "datastory": {"chart": "bars"}, "beforeafter": {"wipe": "slider"}}
    return dict(base, **extra.get(look, {}))


# what the per-style settings panel offers (only what makes sense for each look)
SETTINGS = {
    "_all": [("accent", "colour", "Accent colour"), ("bg", "colour", "Background"), ("ink", "colour", "Text colour"),
             ("size", ["s", "m", "l"], "Text size"), ("pace", ["calm", "normal", "punchy"], "Pace"),
             ("music", ["off"] + MUSIC, "Music"), ("music_vol", "range", "Music volume"), ("captions", "toggle", "Captions")],
    "sale": [("currency", "text", "Currency (e.g. AED, $)"), ("badge", ["burst", "tag", "circle"], "Discount badge")],
    "promo": [("currency", "text", "Currency (e.g. AED, $)")],
    "menu": [("currency", "text", "Currency (e.g. AED, $)"), ("layout", ["list", "cards"], "Layout")],
    "podcast": [("wave", ["bars", "line", "circle"], "Sound wave")],
    "datastory": [("chart", ["bars", "line", "counters"], "Chart")],
    "beforeafter": [("wipe", ["slider", "wipe", "split"], "Reveal")],
}


def settings_for(look):
    return SETTINGS["_all"] + SETTINGS.get(look, [])


def clean_settings(look, given):
    """The owner's saved choices for a look, checked against what the look offers."""
    out = default_settings(look) if look in FORMATS else {"music": "off", "music_vol": 35}
    for key, kind, _label in settings_for(look):
        v = (given or {}).get(key)
        if v is None or v == "":
            continue
        if kind == "colour" and re.fullmatch(r"#[0-9a-fA-F]{6}", str(v)):
            out[key] = str(v)
        elif kind == "range":
            try:
                out[key] = max(0, min(100, int(v)))
            except (TypeError, ValueError):
                pass
        elif kind == "toggle":
            out[key] = bool(v)
        elif kind == "text":
            out[key] = str(v)[:8]
        elif isinstance(kind, list) and v in kind:
            out[key] = v
    return out
