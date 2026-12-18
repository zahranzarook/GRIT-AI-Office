"""Everything the assistant and its bots can do: search, research, write, polish, email, Mac actions."""
import email
import email.header
import email.utils
import html
import imaplib
import os
import platform
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser

from . import llm, store

IS_MAC = platform.system() == "Darwin"
IS_WIN = platform.system() == "Windows"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"


# ───────────────────────── web search ─────────────────────────

def web_search(query, n=6):
    if not store.settings().get("internet", True):
        raise RuntimeError("Internet access is turned off in Settings.")
    try:  # preferred: the ddgs package (pip install ddgs)
        from ddgs import DDGS

        rows = DDGS().text(query, max_results=n)
        return [{"title": r.get("title", ""), "url": r.get("href", ""), "snippet": r.get("body", "")} for r in rows]
    except ImportError:
        pass
    except Exception:
        pass
    # fallback: DuckDuckGo's plain HTML page, no extra packages
    url = "https://html.duckduckgo.com/html/?" + urllib.parse.urlencode({"q": query})
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    page = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    results = []
    for m in re.finditer(
        r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>.*?class="result__snippet"[^>]*>(.*?)</a>', page, re.S
    ):
        href = html.unescape(m.group(1))
        q = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
        href = q.get("uddg", [href])[0]
        results.append({"title": _strip(m.group(2)), "url": href, "snippet": _strip(m.group(3))})
        if len(results) >= n:
            break
    return results


def _strip(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


class _Text(HTMLParser):
    SKIP = {"script", "style", "nav", "footer", "header", "noscript", "svg", "form", "aside"}

    def __init__(self):
        super().__init__()
        self.parts, self.depth = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.depth += 1

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.depth:
            self.depth -= 1

    def handle_data(self, data):
        if not self.depth and data.strip():
            self.parts.append(data.strip())


def fetch_text(url, limit=2500):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        raw = urllib.request.urlopen(req, timeout=15).read(800_000).decode("utf-8", "ignore")
        p = _Text()
        p.feed(raw)
        text = " ".join(x for x in p.parts if len(x) > 40)
        return text[:limit]
    except Exception:
        return ""


def research(topic, role="", step=None):
    step = step or (lambda s: None)
    step("Searching the web for “%s”" % topic)
    try:
        results = web_search(topic, 6)
    except RuntimeError:
        raise
    except Exception:
        raise RuntimeError("I couldn't reach the web. Check your internet connection and try again.")
    if not results:
        return "I couldn't find anything online for that topic.", []
    step("Reading the top %d sources" % min(3, len(results)))
    notes = []
    for i, r in enumerate(results):
        body = fetch_text(r["url"]) if i < 3 else ""
        notes.append("[%d] %s\n%s\n%s" % (i + 1, r["title"], r["url"], (body or r["snippet"])[:2500]))
    step("Summarising what I found")
    msgs = [
        {"role": "system", "content": (role or "You are a sharp research assistant.") + " "
         "Using ONLY the sources given, write a clear brief: 4-7 bullet key findings with [n] source numbers, "
         "then one line 'Content angles:' with 3 ideas. Be factual. " + llm.language_rule(topic)},
        {"role": "user", "content": "Topic: %s\n\nSources:\n%s" % (topic, "\n\n".join(notes))},
    ]
    brief = llm.chat(msgs, temperature=0.3)
    sources = "\n".join("[%d] %s — %s" % (i + 1, r["title"], r["url"]) for i, r in enumerate(results))
    return brief + "\n\nSources:\n" + sources, results


# ───────────────────────── writing ─────────────────────────

def brand_card(b):
    if not b:
        return "No specific brand."
    return "%s\nAbout: %s\nAudience: %s\nVoice: %s\nRules: %s" % (
        b["name"], b.get("about", ""), b.get("audience", ""), b.get("voice", ""), b.get("rules", ""))


def write_content(task, brand_id="", material="", role="", step=None):
    step = step or (lambda s: None)
    b = store.brand(brand_id) if brand_id else None
    step("Writing for %s" % (b["name"] if b else "you"))
    msgs = [
        {"role": "system", "content": (role or "You are a top social media and marketing copywriter.")
         + " Write ready-to-post content in the brand's voice. Use clear headings for each part (Hook, Slides/Script, Caption, Hashtags, CTA as relevant). "
         "No preamble, no explanations. " + llm.language_rule(task)
         + "\n\nBRAND:\n" + brand_card(b)},
        {"role": "user", "content": task + (("\n\nMaterial to use:\n" + material[:6000]) if material else "")},
    ]
    return llm.chat(msgs, temperature=0.8)


# ───────────────────────── video scripts (every brand) ─────────────────────────

VIDEO_WORDS = r"\b(video|short|shorts|reel|reels|tiktok|voice-?over|narrat\w*|youtube short)\b"


def is_video_task(task, brand_id=""):
    return bool(re.search(VIDEO_WORDS, task or "", re.I)) or store.style_key(brand_id) == "legendopedia"


def script_rules(b):
    name = b["name"] if b else "the channel"
    return (
        "Write a vertical short-video script in EXACTLY these Markdown sections, in this order:\n"
        "## TITLE\nA short title (max 7 words).\n"
        "## VOICE-OVER\nOnly the words the narrator says. Rules:\n"
        "- 120-170 words. Complete, natural spoken sentences of 6-20 words. No fragments like 'The spark of the boycott.'\n"
        "- Sentence 1 is the hook: name the subject and the surprising fact in one line.\n"
        "- Then tell ONE story in order: setup → what happened → the cost or conflict → the turn → why it matters now.\n"
        "- Use ONLY facts that appear in the research. Get dates, ages, numbers and order of events exactly right. "
        "Never claim 'first', 'only' or 'started it all' unless a source says so. If unsure, leave it out.\n"
        "- Spell numbers and years the way they are spoken (nineteen fifty-five, fifteen).\n"
        "- Nothing about visuals, music, text on screen or camera. No hashtags, no emoji.\n"
        "- The last sentence is the call to action: 'Follow %s for ...' in the brand's voice.\n"
        "## ON-SCREEN IDEAS\n3-6 short bullets: what to show while each part is spoken.\n"
        "## IMAGE PROMPTS\n5-8 lines, each 'keyword: prompt'. keyword = ONE word that is spoken in the voice-over "
        "(the image appears when that word is heard). prompt = a detailed image-generator prompt: the scene, place, era, "
        "objects, light and mood, framed for the size the brief asks (vertical 9:16 by default), realistic, no text, no logos. Never ask for a real person's face; "
        "for a real person write 'FIND: <name> archival photo' instead of a prompt.\n"
        "## FACT SOURCES\nEach key fact in the voice-over with its source number [n].\n"
        "## CAPTION\n2-3 lines.\n## HASHTAGS\n5-8 hashtags.\n" % name)


def write_script(task, brand_id="", material="", role="", step=None):
    step = step or (lambda s: None)
    b = store.brand(brand_id) if brand_id else None
    step("Writing the video script for %s" % (b["name"] if b else "you"))
    direction = store.style_direction(b) if b else ""
    rules_text = (("THE OWNER'S VIDEO DIRECTION. Follow it exactly: it replaces every usual rule (length, structure, tone, "
                   "hook, ending). Still write it as a script of spoken lines:\n" + direction) if direction else script_rules(b))
    msgs = [
        {"role": "system", "content": (role or "You are a top short-form video scriptwriter.") + " "
         + rules_text + "\nNo preamble, no explanations. Reply in English.\n\nBRAND:\n" + brand_card(b)},
        {"role": "user", "content": task + (("\n\nRESEARCH (use only these facts):\n" + material[:6500]) if material else
                                            "\n\n(No research available: keep to well-known, certain facts.)")},
    ]
    return llm.chat(msgs, temperature=0.6)


SIZE_WORDS = [("16:9", r"\b(16\s*[:x×/]\s*9|horizontal|landscape|widescreen|wide[- ]?screen|youtube video|long[- ]?form|full[- ]length)\b"),
              ("9:16", r"\b(9\s*[:x×/]\s*16|vertical|portrait|reels?|shorts?|tiktok)\b"),
              ("1:1", r"\b(1\s*[:x×/]\s*1|square)\b"),
              ("4:5", r"\b4\s*[:x×/]\s*5\b")]


def size_asked(text):
    """The picture size the person named ('16:9', '9:16', '1:1', '4:5'), or None when they named none."""
    t = (text or "").lower()
    for aspect, pat in SIZE_WORDS:
        if re.search(pat, t):
            return aspect
    return None


def video_format(text):
    """What size and length the person asked for: {"aspect": "16:9"|"9:16", "minutes": float|None, "long": bool}.
    Horizontal when they say horizontal/landscape/16:9/widescreen/long-form/YouTube video; minutes from '10 minutes', '8-10 min',
    '90 seconds', 'half an hour'. A horizontal video with no length given is 8 minutes."""
    t = (text or "").lower()
    wide = bool(re.search(r"\b(horizontal|landscape|widescreen|wide[- ]?screen|16\s*[:x×/]\s*9|1920\s*[x×]\s*1080|long[- ]?form|"
                          r"youtube video|full[- ]length)\b", t))
    vertical = bool(re.search(r"\b(vertical|portrait|9\s*[:x×/]\s*16|reel|short|shorts|tiktok)\b", t)) and not wide
    minutes = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*(?:-|–|to)\s*(\d+(?:\.\d+)?)\s*(?:min|mins|minutes?)\b", t)
    if m:
        minutes = (float(m.group(1)) + float(m.group(2))) / 2
    elif re.search(r"\bhalf an hour\b", t):
        minutes = 30.0
    elif re.search(r"\b(an|one) hour\b", t):
        minutes = 60.0
    else:
        m = re.search(r"(\d+(?:\.\d+)?)\s*(?:min|mins|minutes?|m)\b(?!\w)", t)
        if m:
            minutes = float(m.group(1))
        else:
            m = re.search(r"(\d+)\s*(?:sec|secs|seconds?|s)\b", t)
            if m:
                minutes = int(m.group(1)) / 60.0
    if minutes is not None:
        minutes = max(0.25, min(minutes, 30.0))  # Greenday's longest: 30 minutes
    if wide and minutes is None:
        minutes = 8.0
    aspect = size_asked(text) or ("16:9" if wide else "9:16")
    return {"aspect": aspect, "minutes": minutes, "long": bool(minutes and minutes > 1.6) or wide}


def fmt_words(fmt):
    """Voice-over word range for a requested length (about 150 spoken words a minute), or None for a normal reel."""
    if not fmt or not fmt.get("minutes"):
        return None
    w = fmt["minutes"] * 150
    return int(w * 0.85), int(w * 1.12)


def chapters_of(brief):
    """[(title, first words)] from a long video's ## CHAPTERS section ('Chapter title | first words')."""
    m = re.search(r"^#+\s*CHAPTERS[^\n]*\n(.*?)(?=^#+\s|\Z)", brief or "", re.S | re.M | re.I)
    out = []
    for line in (m.group(1).splitlines() if m else []):
        line = re.sub(r"^\s*(?:[-*•]|\d+[.)])\s*", "", line).strip().strip("*")
        if "|" in line:
            t, w = line.split("|", 1)
            t = re.sub(r"^(?:chapter\s*\d+\s*[:.\-–]\s*)", "", t.strip().strip("*'\""), flags=re.I)
            if t and w.strip():
                out.append((t[:60], w.strip().strip("'\"*")[:80]))
    return out


def fmt_label(fmt):
    if not fmt or (fmt.get("aspect") != "16:9" and not fmt.get("minutes")):
        return "vertical 9:16 reel"
    m = fmt.get("minutes")
    length = ("%d-second" % round(m * 60)) if m and m <= 1.5 else ("%g-minute" % round(m, 1)) if m else ""
    return ("%s %s" % (length, "horizontal 16:9 YouTube video" if fmt.get("aspect") == "16:9" else "vertical 9:16 video")).strip()


POINT_RULES = (
    "You are the researcher. Do NOT write the script: the senior writer turns your points into the reel. Give the raw "
    "material in EXACTLY these Markdown sections:\n"
    "## TOPIC\nOne line: the single subject of this reel.\n"
    "## ANGLE\nOne line: why someone would stop scrolling for it today, and who it is for.\n"
    "## KEY POINTS\n4-10 bullets in story order (as many as the topic needs to be told properly). Each bullet is ONE concrete fact, example or step (a name, a number, a date, "
    "what happened) with its source number [n]. Plain words, no slogans, no marketing talk.\n"
    "## HOOK IDEA\nOne line: the surprising fact or question the reel should open with.\n"
    "## TAKEAWAY\nOne line: the one thing the viewer should remember or do.\n"
    "## PEOPLE & PICTURES\nReal people named in the points (full names), and 3-5 things worth showing.\n"
    "## SOURCES\nNumbered list: [n] title - url.\n"
    "Use ONLY facts from the research; if a fact isn't there, leave it out. ONE topic only - never two ideas in one reel.")


def team_chat(msgs, temperature=0.5, step=None, effort="medium"):
    """The team's thinking jobs (Malakian's points, Tankian's check): the big free Groq model first (much better than
    the 4B on the Mac), Qwen on the Mac when Groq is out, offline or the text is too long."""
    if store.settings().get("groq_team", True):
        try:
            from . import groq
            if groq.has_key():
                return groq.chat(msgs, temperature, effort)
        except Exception as e:
            if step:
                step("Groq unavailable (%s); %s takes over" % (str(e)[:50], llm.model_label()))
    return llm.chat(msgs, temperature=temperature)


def point_rules(fmt=None):
    if not fmt or not fmt.get("long"):
        return POINT_RULES
    m = fmt.get("minutes") or 8
    chapters = max(3, min(10, int(round(m / 1.4))))
    points = max(8, min(45, int(round(m * 3.2))))
    return (POINT_RULES.replace("the reel.", "the video.").replace("this reel", "this video").replace("one reel", "one video")
            .replace("## KEY POINTS\n4-10 bullets in story order (as many as the topic needs to be told properly).",
                     "## KEY POINTS\nThis is a %s, so give enough material: %d-%d chapters, each a '### Chapter title' line "
                     "followed by its bullets, about %d bullets in all, in story order." % (fmt_label(fmt), chapters - 1, chapters + 1, points))
            .replace("and 3-5 things worth showing.", "and %d-%d things worth showing." % (int(m * 2), int(m * 3.5))))


def write_points(task, brand_id="", material="", role="", step=None, fmt=None):
    """Malakian on a reel: the topic and its key points with sources (Gemini writes the actual script)."""
    step = step or (lambda s: None)
    b = store.brand(brand_id) if brand_id else None
    step("Picking the topic and key points for %s%s" % (b["name"] if b else "you",
                                                       (" (%s)" % fmt_label(fmt)) if fmt and fmt.get("long") else ""))
    long = bool(fmt and fmt.get("long"))
    msgs = [
        {"role": "system", "content": (role or "You are a sharp content researcher.") + " " + point_rules(fmt)
         + "\nNo preamble. Reply in English.\n\nBRAND:\n" + brand_card(b)},
        {"role": "user", "content": task + (("\n\nRESEARCH:\n" + material[:14000 if long else 6500]) if material else
                                            "\n\n(No research available: keep to well-known, certain facts.)")},
    ]
    return team_chat(msgs, 0.5, step)


BRAND_SHAPES = {
    "buildai": ("Length follows the topic: as long as the story needs to be told properly, anywhere from about 45 seconds (110 words) to 3 minutes (450 words); never squeeze, never pad. Shape: a one-line hook that says the news or the problem plainly (no hype) → "
                "what it is and who made it → how it works, concretely and step by step → why it matters to builders → one "
                "practical takeaway or what to try → 'Follow {brand} for more.' "
                "Sound like a developer explaining something cool to a friend: 'Here's what's new', 'Here's how it works', "
                "'You can actually build this'. Simple international English, short sentences. Name real tools, commands and "
                "files only when the RESEARCH confirms them; say 'preview' or 'not confirmed yet' when that's the case."),
    "grittech": ("Length follows the topic: as long as the story needs to be told properly, anywhere from about 45 seconds (110 words) to 3 minutes (450 words); never squeeze, never pad. Shape: the problem in the viewer's own words → one concrete, everyday example "
                 "a small-business owner anywhere recognises (no country or city unless the task names one) → the simple fix or the one thing to do → why it pays off → call to action "
                 "for {brand}. Speak like a friendly expert to a busy shop or company owner. Never use jargon (no "
                 "'workflows', 'leverage', 'scalable', 'autonomous agents', 'CRM', 'typography'); if a term is unavoidable, "
                 "explain it in the same sentence in plain words."),
    "dcc": ("Length follows the joke: usually 45 seconds to 2 minutes (110-300 words), longer when a bit or skit keeps landing; never stretch a joke, never cut one short. A short animated comedy piece acted by the cartoon cast. Write "
            "the VOICE-OVER as dialogue: one line per spoken line, each starting with the speaker's name in capitals and a "
            "colon. The cast (only these, never anyone else): JAY = stand-up comedian, sarcastic roaster, the main voice; "
            "DEE = podcast host, quick and eye-rolling, the wife/mum in home skits; MO = big deadpan podcast co-host, the "
            "husband/dad in home skits; ZOE = smart-mouthed kid, home skits only. Pick ONE format: STAND-UP (JAY alone on "
            "stage, a tight bit), PODCAST (DEE and MO, or JAY and DEE, riffing at the mics) or HOME SKIT (two or three of MO, "
            "DEE and ZOE at home). Shape: the setup with the real trend or the relatable situation in one line → the twist → "
            "two or three escalating jokes → one clean punchline → '<NAME>: Follow {brand} for more.' Sarcastic "
            "roasting in everyday words, like: 'JAY: Shaq says his house is too big. Great. Now I can drive Uber inside his "
            "house and make a living.' Lines of 4-16 words, fast back-and-forth, the punchline lands last. No stage directions, "
            "sound effects, emojis or brackets in the lines. Roast only what public figures really said or did; never invent "
            "quotes from real people."),
    "chat": ("Length follows the story: usually 30 seconds to 2 minutes (60-250 words). A story told as a TEXT-MESSAGE "
             "conversation between two people (friends, a couple, a boss and an employee, a parent and a kid...). Write the "
             "VOICE-OVER as messages that each start with the sender's first name in capitals and a colon (e.g. 'SARA:', 'MIKE:'), "
             "short like real texts (2-16 words), with a hook in the first message, rising drama or comedy, and a twist in the "
             "last few messages. No narrator, no emojis, no stage directions. Original people only, never real ones."),
    "anim": ("Length follows the story: usually 30 seconds to 2 minutes (80-300 words). A short animated cartoon about exactly "
             "what the idea is (a couple, a family, kids, a pet, animals, people at work...). Write the VOICE-OVER as lines that "
             "each start with a speaker in capitals and a colon: the characters' names (e.g. 'MIA:', 'TOM:', 'CAT:') for "
             "dialogue, 'NARRATOR:' for narration. 2-4 characters, lines of 4-18 words, and the action told through what they "
             "say and do (walking in, hugging, falling asleep, the cat knocking things over). Shape: a hook in the first line "
             "→ the situation → a twist or escalation → a payoff → 'NARRATOR: Follow {brand} for more.' Original characters "
             "only: no real people, no famous cartoon characters."),
    "legendopedia": ("An epic told by a deep-voiced narrator, usually 2-3 minutes (300-450 words): as long as the story needs, never rushed. Shape, "
                     "always in this order: 1) THE HOOK (2-3 lines): open inside the most dramatic moment or the most shocking "
                     "fact, WITHOUT the name ('In seventeen seventy-seven, a sixteen-year-old girl rode forty miles through "
                     "enemy country, alone, in the dark.'), so the viewer needs to know who; 2) THE WORLD: when and where, what "
                     "was at stake, what everyone believed; 3) WHAT THEY DID: the struggle as a story told scene by scene, with "
                     "obstacles, danger, sensory detail and what it cost them; 4) THE USE: what their act or work did for "
                     "people; 5) THE CHANGE: how the world is different because of them, then and today; 6) THE REVEAL: only "
                     "now say their full name, as a payoff line ('Her name... was Sybil Ludington.'), then one line on why "
                     "history overlooked them; 7) one line of lesson, then the follow line. Until the reveal, call them only he, "
                     "she or a description ('a teenage girl', 'one young doctor'): never their name. Clear, simple spoken "
                     "English, short sentences, suspense lines between parts ('But there was a problem.', 'Nobody expected what "
                     "happened next.'). Viral, emotional and completely true."),
}


SPEAKER = re.compile(r"^\s*(JAY|DEE|MO|ZOE)\s*:\s*", re.I)


def voiceover_problems(text, fmt=None, bid=None):
    """Plain checks on a finished script's VOICE-OVER: missing, too short/long, fragments, directions, missing call to action."""
    from . import video
    vo = video.voiceover_section(text)
    if not vo:
        return ["There is no VOICE-OVER section with at least three spoken sentences."]
    dialogue = store.style_key(bid) in ("dcc", "anim")  # cartoon lines (NAME: line), short and punchy
    label = re.compile(r"^\s*[A-Z][A-Z .'-]{0,18}:\s*")
    words = sum(len(label.sub("", x["say"]).split()) for x in vo)
    probs = []
    if store.style_key(bid) == "anim":
        if sum(1 for x in vo if label.match(x["say"])) < max(2, len(vo) // 2):
            probs.append("Write the lines as 'NAME: line' (the characters' names, or NARRATOR:).")
        if words < 50:
            probs.append("The cartoon is too short (%d words; aim for at least 80)." % words)
        if words > 480:
            probs.append("The cartoon is too long (%d words; keep it under 3 minutes)." % words)
    if store.style_key(bid) == "dcc":
        if not SPEAKER.match(vo[0]["say"]) or sum(1 for x in vo if SPEAKER.match(x["say"])) < 2:
            probs.append("The lines must be dialogue for the cast: start each line with JAY:, DEE:, MO: or ZOE:.")
        if words < 80:
            probs.append("The comedy piece is too short (%d words; aim for at least 110)." % words)
        if words > 480:
            probs.append("The comedy piece is too long (%d words; keep it under 3 minutes)." % words)
    lo, hi = fmt_words(fmt) or (110, 450)  # no length asked: 45 seconds to 3 minutes, whatever the topic needs
    if dialogue:
        pass
    elif words < (90 if not fmt_words(fmt) else lo * 0.8):
        probs.append("The voice-over is too short (%d words; aim for %d-%d)." % (words, lo, hi))
    if not dialogue and words > (480 if not fmt_words(fmt) else hi * 1.2):
        probs.append("The voice-over is too long (%d words; aim for %d-%d)." % (words, lo, hi))
    verb = re.compile(r"\b(is|was|were|are|am|be|been|had|has|have|did|do|does|can|could|will|would|said|says|know|knew|went|came|took|"
                      r"made|stood|sat|ran|won|lost|became|began|left|kept|saw|told|got|gave|found|\w+ed)\b", re.I)
    frags = [] if dialogue else [x["say"] for x in vo if len(x["say"].split()) <= 5 and not verb.search(x["say"])
             and not re.search(r"\b(follow|subscribe|join)\b", x["say"], re.I)]
    if len(frags) > 2 or (frags and len(frags) * 4 > len(vo)):
        probs.append("Fragments that don't read as full sentences: " + " | ".join(frags[:4]))
    if re.search(r"\b(19|20)\d\d\b|\b\d+\b", " ".join(x["say"] for x in vo)):
        probs.append("Numbers are written as digits; spell them as spoken.")
    from . import rules
    rb = bid if bid else rules.scope()[0]
    if rules.ending_off(rb):
        if vo and re.search(r"\b(follow|subscribe|join)\b", vo[-1]["say"], re.I):
            probs.append("The ending is switched off: remove the closing call to action ('%s')." % vo[-1]["say"][:60])
    elif rules.ending_custom(rb):
        want = rules.ending_custom(rb)["text"]
        key = " ".join(re.findall(r"[a-z]+", want.lower())[:3])
        if key and key not in " ".join(re.findall(r"[a-z]+", " ".join(x["say"] for x in vo[-2:]).lower())):
            probs.append("The last sentence must be exactly: '%s'" % want)
    elif not re.search(r"\b(follow|subscribe|join)\b", " ".join(x["say"] for x in vo[-2:]), re.I):
        probs.append("The last sentence isn't a 'Follow ...' call to action.")
    return probs


def video_polish_prompt(text, b, research):
    return (
        "You are the senior editor of %s's short videos. Below is an approved script draft and the research it came from.\n"
        "Rewrite it into the final script. Keep EXACTLY these sections: TITLE, VOICE-OVER, ON-SCREEN IDEAS, IMAGE PROMPTS, "
        "FACT SOURCES, CAPTION, HASHTAGS.\n\n"
        "VOICE-OVER must read beautifully aloud: a strong hook in sentence one, one clear story with a beginning, middle and "
        "payoff, smooth transitions, complete sentences only (no fragments), 120-170 words, numbers spelled as spoken, nothing "
        "about visuals, and a final 'Follow %s for ...' line.\n"
        "FACTS: check every claim against the research. Fix anything wrong (dates, ages, order of events, 'first', 'started'). "
        "Remove anything the research doesn't support. Do not add new facts from memory unless you are certain; if you do, "
        "mark them in FACT SOURCES as (general knowledge).\n"
        "IMAGE PROMPTS: 5-8 lines 'keyword: prompt', keyword = one word spoken in the voice-over; detailed realistic scene "
        "prompts, framed for the size the brief asks (vertical 9:16 by default), no text, no real people's faces ('FIND: <name> archival photo' for real people).\n"
        "Return only the final script in Markdown.\n\nBRAND:\n%s\n\nRESEARCH:\n%s\n\nDRAFT:\n%s"
        % (b["name"] if b else "the channel", b["name"] if b else "the channel", brand_card(b), (research or "(none)")[:7000], text.strip()))


WRITING_RULES = (
    "HOW TO WRITE THE VOICE-OVER (this is the most important part):\n"
    "- It is heard once, at normal speed, by someone scrolling who knows nothing about the topic. Every sentence must make "
    "sense the first time it is heard.\n"
    "- ONE idea for the whole reel, told as a clear line from start to finish. Each sentence follows from the one before; "
    "use spoken links (so, but, here's the thing, that's why, now). Never jump to a second topic.\n"
    "- Plain everyday words a twelve-year-old understands. Short sentences: 6-16 words, one thought each. No lists of "
    "three abstract nouns, no buzzwords, no slogans.\n"
    "- Concrete beats abstract: a real example, a number, a name, a moment.\n"
    "- Sentence one is the hook: the surprising fact or question, in under 14 words.\n"
    "- Numbers and years spelled as spoken (twenty twenty-six, five minutes). Nothing about visuals, music or text on screen.\n"
    "- The last sentence is the call to action: 'Follow %s for ...'.\n"
    "- Before you answer, read the voice-over aloud in your head as a first-time listener. Rewrite any sentence you'd "
    "have to hear twice.")


def _writing_rules(b, name):
    """The voice-over rules, with each brand's own ending (a group to join) and its dialogue format (DCC's cartoon cast)."""
    r = WRITING_RULES % name
    bid = store.style_key(b)
    if bid == "anim":
        r = r.replace("- It is heard once,", "- It is a cartoon's lines (NAME: line, or NARRATOR: line). It is heard once,")
    elif bid == "chat":
        r = r.replace("- It is heard once,", "- It is a text-message chat between two people (NAME: message). It is heard once,")
    elif bid == "dcc":
        r = (r.replace("ONE idea for the whole reel, told as a clear line from start to finish.",
                       "ONE joke idea for the whole piece, built from setup to punchline.")
              .replace("Sentence one is the hook: the surprising fact or question, in under 14 words.",
                       "Line one is the hook: the trend or situation the joke is about, in under 14 words.")
              .replace("- It is heard once,", "- It is dialogue for the cartoon cast (NAME: line). It is heard once,"))
    elif bid == "legendopedia":
        r = (r.replace("Sentence one is the hook: the surprising fact or question, in under 14 words.",
                       "Sentence one is the hook: the most dramatic moment or shocking fact, WITHOUT the legend's name.")
             + "\n- The legend's name is NOT spoken until the reveal near the end (sixth part). Before it: he, she, or a "
               "description. The reveal line says the full name.")
    return r


def reel_files_prompt(text, b, research, style, fmt=None):
    name = b["name"] if b else "the channel"
    shape = BRAND_SHAPES.get(store.style_key(b), "120-170 words. A hook, one story told in order, a payoff, a follow line.").replace("{brand}", name)
    words = fmt_words(fmt)
    long = bool(fmt and fmt.get("long"))
    wide = bool(fmt and fmt.get("aspect") == "16:9")
    m = (fmt or {}).get("minutes") or 1
    tone = re.sub(r"^[\d\s-]+words \([^)]*\)\.\s*", "", shape)
    if long:
        chapters = max(3, min(10, int(round(m / 1.4))))
        shape = ("%d-%d words in the VOICE-OVER (a %s at a calm speaking pace; this length matters). Shape: a cold open "
                 "(the most gripping moment or question, 15-30 seconds) → one or two lines on what this video will show → "
                 "%d-%d chapters, each opening with its own mini-hook and ending with a line that pulls into the next → a "
                 "conclusion that lands the lesson → a last line 'Subscribe to %s for ...' or 'Follow %s for ...'. Keep ONE "
                 "topic for the whole video, told chapter by chapter. The brand's tone (stretched over the chapters): %s"
                 % (words[0], words[1], fmt_label(fmt), chapters - 1, chapters + 1, name, name, tone))
    elif words:
        shape = "%d-%d words (a %s). %s" % (words[0], words[1], fmt_label(fmt), tone)
    kind = "videos" if long else "Reels"
    head = ("You are the senior writer and producer of %s's %s. The researcher gave you the topic and key points below. "
            "Write the %s yourself from those points: the full voice-over and everything the team needs. Check every fact "
            "against the RESEARCH, drop what isn't supported, and never invent quotes.\n\n" % (name, kind, "video" if long else "reel")
            + "LENGTH & SHAPE: " + shape + "\n\n" + _writing_rules(b, name) + "\n\n")
    if long:
        head += ("THIS IS A LONG VIDEO, NOT A REEL: the viewer chose to watch, so give real depth (context, stakes, details, "
                 "turning points), but every sentence must still be clear on one listen. Spoken chapter transitions are good "
                 "('So how did it start?', 'But that was only the beginning.').\n\n")
    n_pics = (0 if store.style_key(b) in ("buildai", "dcc", "anim", "chat") else max(4, min(14, int(m * 1.2))) if store.style_key(b) == "grittech"
              else max(12, min(45, int(m * 6))) if store.style_key(b) == "legendopedia"
              else max(8, min(45, int(m * 3.5)))) if long else 0
    out = head + (
        "Return JSON with exactly these keys:\n"
        "\"title\": the reel's title, max 7 words.\n"
        "\"brief\": the full video brief in Markdown, everything the video editor needs, with these sections in order:\n"
        "  ## TOPIC (what the reel is about and why it's worth watching now)\n"
        "  ## HOOK (the first two seconds)\n"
        "  ## VOICE-OVER (only the narrator's words, one sentence per line, following the rules above)\n"
        "  ## SCENES (one numbered line per voice-over sentence: what the viewer sees while it's spoken)\n"

        "  ## MUSIC & SOUND (one or two lines)\n"
        "  ## FACT SOURCES (each key fact with its source)\n"
        + ("(For this brand the \"pictures\" list below is usually EMPTY []: these reels are explained with icons, "
           "logos and diagrams. Add 1-3 photos only when the reel is about a named place, person or device that must be seen.)\n"
           if store.style_key(b) == "grittech" else
           "(For this brand the \"pictures\" list below is EMPTY []: the video is explained with terminals, code editors, "
           "app windows, workflow diagrams and company/tool logos. Never stock photos, never AI-generated images.)\n"
           if store.style_key(b) == "buildai" else
           "(For this brand the VOICE-OVER is the cast's dialogue: every line starts with the speaker's name in capitals and "
           "a colon (JAY:, DEE:, MO:, ZOE:), exactly as in LENGTH & SHAPE; put the format (STAND-UP, PODCAST or HOME SKIT) in "
           "## TOPIC. The \"pictures\" list below is EMPTY []: the cartoon cast acts everything out, no photos.)\n"
           if store.style_key(b) == "dcc" else
           "(For this look the VOICE-OVER is the cartoon's lines: every line starts with the speaker's name in capitals and a "
           "colon (the characters' names, or NARRATOR:), exactly as in LENGTH & SHAPE. The \"pictures\" list below is EMPTY []: "
           "the characters, places and objects are all drawn.)\n"
           if store.style_key(b) == "anim" else
           "(For this look the VOICE-OVER is a text-message chat: every line starts with the sender's name in capitals and a "
           "colon, exactly as in LENGTH & SHAPE. The \"pictures\" list below is EMPTY []: the chat is the picture.)\n"
           if store.style_key(b) == "chat" else
           "(For this brand the pictures are the story's moments: places, battles, journeys, objects, crowds, era scenes "
           "and maps, each keyed to a word spoken in that moment. The legend's own photo only ONCE, as {\"keyword\": "
           "\"<surname as spoken>\", \"person\": \"<Full Name>\"}: it is shown at the reveal, when the name is first said.)\n"
           if store.style_key(b) == "legendopedia" else "") +
        "\"pictures\": a list of 5-8 real photos to find on free stock sites (Pexels, Openverse, Wikimedia Commons), one for "
        "each key moment. Each is {\"keyword\": ONE word spoken in the voice-over (the photo appears when it's heard), "
        "\"show\": what the photo must show in one concrete line (subject, setting, mood), \"search\": 3 short stock-photo "
        "searches from most to least specific (2-4 plain words each, the way photographers tag photos: 'empty office desk "
        "night', 'dubai shop owner', 'smartphone notification')}. Think like a photo editor: pick subjects that exist as "
        "real photos (objects, places, people doing things, hands, screens, streets), never abstract ideas. For a real, "
        "named person (politician, celebrity, historical figure) use {\"keyword\": \"<surname as spoken>\", \"person\": "
        "\"<Full Name>\"} instead; their real photo comes from Wikimedia Commons.\n"
        "\"captions\": Markdown with these sections: ## TITLES (3 options), ## INSTAGRAM & FACEBOOK CAPTION, "
        "## YOUTUBE SHORTS TITLE, ## YOUTUBE DESCRIPTION, ## TIKTOK CAPTION, ## HASHTAGS (8-12), ## FIRST COMMENT.\n\n"
        "BRAND:\n%s\n\nRESEARCH:\n%s\n\nTOPIC & KEY POINTS (from the researcher):\n%s"
        % (brand_card(b), (research or "(none)")[:14000 if long else 7000], text.strip()[:16000 if long else 9000]))
    if long:
        out = (out.replace("\"title\": the reel's title, max 7 words.", "\"title\": the video's title, max 8 words.")
               .replace("## TOPIC (what the reel is about and why it's worth watching now)",
                        "## TOPIC (what the video is about and why it's worth watching now)")
               .replace("## SCENES (one numbered line per voice-over sentence: what the viewer sees while it's spoken)",
                        "## CHAPTERS (one line per chapter, in order: 'Chapter title | the first 4-6 words of that chapter's "
                        "first VOICE-OVER sentence, copied exactly')\n  ## SCENES (one line per chapter: what the viewer sees)")
               .replace("a list of 5-8 real photos", ("a list of %d-%d real photos (about one every 15-20 seconds of the video)"
                        % (max(4, n_pics - 4), n_pics)) if n_pics else "a list of 5-8 real photos")
               .replace("Add 1-3 photos only", "Add up to %d photos only" % n_pics)
               .replace("\"captions\": Markdown with these sections: ## TITLES (3 options), ## INSTAGRAM & FACEBOOK CAPTION, "
                        "## YOUTUBE SHORTS TITLE, ## YOUTUBE DESCRIPTION, ## TIKTOK CAPTION, ## HASHTAGS (8-12), ## FIRST COMMENT.",
                        "\"captions\": Markdown with these sections: ## TITLES (3 YouTube title options), ## YOUTUBE DESCRIPTION "
                        "(3-5 short paragraphs, then the chapter titles as a list; the video editor adds the timestamps after the edit), "
                        "## TAGS (15-20), ## THUMBNAIL TEXT (2-4 punchy words), ## COMMUNITY POST, ## HASHTAGS (3-5), "
                        "## PINNED COMMENT."))
    if wide:
        out = out.replace("one for each key moment.", "one for each key moment. The video is HORIZONTAL 16:9: pick "
                          "subjects that work as wide landscape photos and add 'landscape' or 'wide' to one search each.")
    return out


def clarity_prompt(vo_lines, b):
    name = b["name"] if b else "the channel"
    if store.style_key(b) == "dcc":
        return ("You are a tough first-time listener and a comedy editor. Here is a short animated comedy piece for %s, one "
                "line of dialogue per line (NAME: line). Judge it as if you hear it once while scrolling.\nReturn JSON: "
                "{\"score\": 1-10 (10 = instantly clear and genuinely funny), \"problems\": [\"line or issue\", ...], "
                "\"voiceover\": \"the improved dialogue, one line per line, every line starting with the same speaker "
                "labels (JAY:, DEE:, MO:, ZOE:), same topic, same length range, ending with the Follow line\" (or \"\" if "
                "the score is 9 or 10)}\nFix: a setup that needs a second listen, a weak or buried punchline, jokes that "
                "explain themselves, lines that are too long to say fast, anything mean about protected traits.\n\n%s"
                % (name, "\n".join(vo_lines)))
    return ("You are a tough first-time listener. Here is a Reel voice-over for %s, one sentence per line. Judge it as if "
            "you hear it once while scrolling.\nReturn JSON: {\"score\": 1-10 (10 = instantly clear and gripping), "
            "\"problems\": [\"sentence or issue\", ...], \"voiceover\": \"the improved voice-over, one sentence per "
            "line, same facts, same length range, ending with the Follow line\" (or \"\" if the score is 9 or 10)}\n"
            "Fix: jargon, vague or abstract lines, jumps between ideas, sentences that need a second listen, a weak hook, "
            "a second topic sneaking in.\n\n%s" % (name, "\n".join(vo_lines)))


def fix_voiceover_prompt(text, problems, research):
    return ("Fix ONLY these problems in the script's VOICE-OVER section, keep the facts and every other section exactly as they "
            "are, and return the whole script in Markdown:\n- " + "\n- ".join(problems)
            + "\n\nRESEARCH (facts allowed):\n" + (research or "(none)")[:5000] + "\n\nSCRIPT:\n" + text)


def chatgpt_handoff(text, brand_id=""):
    """Free polish: open ChatGPT in the browser with the draft pre-filled (and copied to the clipboard)."""
    b = store.brand(brand_id) if brand_id else None
    prompt = store.polish_prompt(brand_card(b), text.strip())
    copied = copy_to_clipboard(prompt)
    if len(prompt) < 6000:
        url = "https://chatgpt.com/?" + urllib.parse.urlencode({"q": prompt})
        note = "Opened ChatGPT with your draft. It will start polishing right away."
    else:
        url = "https://chatgpt.com/"
        note = "Draft is long, so I opened ChatGPT and copied the prompt. Press ⌘V then Enter."
    opened = open_url(url)
    if not opened:
        note = "Couldn't open the browser here. The polish prompt is ready below."
    elif copied and len(prompt) < 6000:
        note += " (Also copied to your clipboard.)"
    return {"note": note, "prompt": prompt}


# ───────────────────────── Mac actions ─────────────────────────

def _run(cmd, inp=None):
    try:
        subprocess.run(cmd, input=inp, check=True, capture_output=True, timeout=30)
        return True
    except Exception:
        return False


def copy_to_clipboard(text):
    if IS_MAC:
        return _run(["pbcopy"], text.encode("utf-8"))
    if IS_WIN:
        return _run(["clip"], text.encode("utf-16le"))
    return False


def open_url(url, app=""):
    if not re.match(r"^https?://", url):
        url = "https://" + url
    if IS_MAC and app.strip():
        return _run(["open", "-a", app.strip(), url]) or _run(["open", url])
    import webbrowser
    try:
        return bool(webbrowser.open(url))
    except Exception:
        return False


def open_app(name):
    if IS_MAC:
        return _run(["open", "-a", name.strip()])
    if IS_WIN:
        return _run(["cmd", "/c", "start", "", name.strip()])
    return False


def run_shortcut(name):
    return IS_MAC and _run(["shortcuts", "run", name.strip()])


def list_shortcuts():
    if not IS_MAC:
        return []
    try:
        out = subprocess.run(["shortcuts", "list"], capture_output=True, text=True, timeout=15).stdout
        return [x.strip() for x in out.splitlines() if x.strip()]
    except Exception:
        return []


SITES = {
    "youtube": "https://www.youtube.com", "gmail": "https://mail.google.com", "chatgpt": "https://chatgpt.com",
    "instagram": "https://www.instagram.com", "facebook": "https://www.facebook.com", "linkedin": "https://www.linkedin.com",
    "tiktok": "https://www.tiktok.com", "google": "https://www.google.com", "whatsapp": "https://web.whatsapp.com",
    "x": "https://x.com", "canva": "https://www.canva.com",
}


# ───────────────────────── email (read-only) ─────────────────────────

KEYCHAIN_SERVICE = "ai-office-mail"

IMAP_HOSTS = {
    "gmail.com": "imap.gmail.com", "googlemail.com": "imap.gmail.com", "outlook.com": "outlook.office365.com",
    "hotmail.com": "outlook.office365.com", "live.com": "outlook.office365.com", "yahoo.com": "imap.mail.yahoo.com",
    "icloud.com": "imap.mail.me.com", "me.com": "imap.mail.me.com",
}


def guess_host(user):
    domain = user.split("@")[-1].lower()
    return IMAP_HOSTS.get(domain, "imap." + domain)


def _keyring():
    """The computer's own password store through the keyring package: Credential Manager on Windows.
    Not used on a Mac: there the Keychain ties each saved item to the exact program that saved it, and the office's
    bundled Python changes with every update (unsigned), so macOS would ask for the login password after each update.
    On a Mac the office uses Apple's own `security` tool instead, which never changes: one "Always Allow" lasts."""
    if IS_MAC:
        return None
    try:
        import keyring
        from keyring.backends import fail
        return None if isinstance(keyring.get_keyring(), fail.Keyring) else keyring
    except Exception:
        return None


def has_vault():
    return IS_MAC or _keyring() is not None


def keychain_set(user, password, service=KEYCHAIN_SERVICE):
    kr = _keyring()
    if kr is not None:
        kr.set_password(service, user, password)
        return
    if not IS_MAC:
        raise RuntimeError("This computer has no password store the office can use, so the key wasn't saved.")
    subprocess.run(["security", "add-generic-password", "-U", "-s", service, "-a", user, "-w", password],
                   check=True, capture_output=True, timeout=15)


def keychain_get(user, service=KEYCHAIN_SERVICE):
    kr = _keyring()
    if kr is not None:
        try:
            got = kr.get_password(service, user)
            if got:
                return got
        except Exception:
            pass
    if not IS_MAC:
        return ""
    r = subprocess.run(["security", "find-generic-password", "-s", service, "-a", user, "-w"],
                       capture_output=True, text=True, timeout=15)
    return r.stdout.strip() if r.returncode == 0 else ""


def keychain_delete(user, service=KEYCHAIN_SERVICE):
    kr = _keyring()
    if kr is not None:
        try:
            kr.delete_password(service, user)
        except Exception:
            pass
    if IS_MAC:
        _run(["security", "delete-generic-password", "-s", service, "-a", user])


def _dec(value):
    out = []
    for part, enc in email.header.decode_header(value or ""):
        if isinstance(part, bytes):
            out.append(part.decode(enc or "utf-8", "ignore"))
        else:
            out.append(part)
    return " ".join(out).strip()


def _body(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain" and "attachment" not in str(part.get("Content-Disposition")):
                payload = part.get_payload(decode=True) or b""
                return payload.decode(part.get_content_charset() or "utf-8", "ignore")
        for part in msg.walk():
            if part.get_content_type() == "text/html":
                payload = part.get_payload(decode=True) or b""
                return _strip(payload.decode(part.get_content_charset() or "utf-8", "ignore"))
        return ""
    payload = msg.get_payload(decode=True) or b""
    text = payload.decode(msg.get_content_charset() or "utf-8", "ignore")
    return _strip(text) if msg.get_content_type() == "text/html" else text


def fetch_emails(account, count=15, password=None):
    password = password or keychain_get(account["user"])
    if not password:
        raise RuntimeError("No password saved for %s. Add it in Inbox → Accounts." % account["user"])
    box = imaplib.IMAP4_SSL(account.get("host") or guess_host(account["user"]), int(account.get("port") or 993))
    try:
        box.login(account["user"], password)
        box.select("INBOX", readonly=True)  # read-only: never marks mail as read, never deletes
        _, data = box.search(None, "ALL")
        ids = data[0].split()[-count:]
        mails = []
        for i in reversed(ids):
            _, parts = box.fetch(i, "(BODY.PEEK[])")
            msg = email.message_from_bytes(parts[0][1])
            body = re.sub(r"\s+", " ", _body(msg))[:700]
            name, addr = email.utils.parseaddr(_dec(msg.get("From")))
            mails.append({
                "account": account.get("label") or account["user"],
                "from": name or addr, "from_addr": addr,
                "subject": _dec(msg.get("Subject")) or "(no subject)",
                "date": msg.get("Date", "")[:25], "snippet": body,
            })
        return mails
    finally:
        try:
            box.logout()
        except Exception:
            pass


def inbox_folder(acc):
    """Each email account has its own folder: AI Office Files › Inbox › <label or address>."""
    name = re.sub(r"[^\w @.&'-]+", "", acc.get("label") or acc.get("user") or "Email").strip(" .") or "Email"
    return os.path.join(store.STUDIO_DIR, "Inbox", name[:60])


def summarize_account(acc, instruction="", role="", step=None, count=15):
    """One account's summary, saved in its own folder with the date. Returns {label, user, text, emails, path, error}."""
    step = step or (lambda s: None)
    label = acc.get("label") or acc["user"]
    step("Reading %s" % label)
    try:
        mails = fetch_emails(acc, count)
    except Exception as e:
        return {"label": label, "user": acc["user"], "text": "", "emails": [], "path": "", "error": str(e)}
    if not mails:
        return {"label": label, "user": acc["user"], "text": "No new email.", "emails": [], "path": "", "error": ""}
    step("Summarising %d emails in %s" % (len(mails), label))
    listing = "\n\n".join("#%d | From: %s | Subject: %s\n%s" % (i + 1, m["from"], m["subject"], m["snippet"])
                           for i, m in enumerate(mails))
    msgs = [
        {"role": "system", "content": (role or "You are an executive assistant.") + " Summarise this inbox for a busy founder. "
         "Format: '🔴 Needs action' (with who, what, deadline), '🟡 Worth knowing', '⚪ Skip' (one line: newsletters, promos). "
         "Reference emails as #n. Be brief. Never invent details. " + llm.language_rule(instruction)},
        {"role": "user", "content": (instruction or "Summarise my inbox.") + "\n\nEMAILS (%s):\n" % label + listing},
    ]
    text = llm.chat(msgs, temperature=0.2)
    folder = inbox_folder(acc)
    path = ""
    try:
        os.makedirs(folder, exist_ok=True)
        stamp = time.strftime("%Y-%m-%d %H%M")
        body = text + "\n\n---\nEMAILS\n" + "\n".join("#%d %s · %s · %s" % (i + 1, m.get("date", "")[:16], m["from"], m["subject"])
                                                     for i, m in enumerate(mails))
        try:
            from . import word
            path = word.save_docx(folder, "%s - Inbox summary" % stamp, body, "%s · %s" % (label, time.strftime("%d %b %Y, %H:%M")))
        except Exception:
            path = os.path.join(folder, "%s - Inbox summary.md" % stamp)
            with open(path, "w", encoding="utf-8") as fh:
                fh.write("# %s · %s\n\n%s\n" % (label, time.strftime("%d %b %Y %H:%M"), body))
    except Exception:
        path = ""
    return {"label": label, "user": acc["user"], "text": text, "emails": mails, "path": path, "error": ""}


def summarize_emails(instruction="", role="", step=None, account=""):
    """Every account (or just `account`) summarised on its own and saved in its own dated folder.
    Returns (all summaries as one text with a heading per account, every email, the per-account results)."""
    step = step or (lambda s: None)
    s = store.settings()
    accounts = [a for a in s.get("email_accounts") or [] if not account or a["user"] == account]
    if not accounts:
        raise RuntimeError("No email account yet. Add one in the Inbox tab." if not account else "That email account isn't connected.")
    parts = [summarize_account(a, instruction, role, step, int(s.get("email_count", 15))) for a in accounts]
    if not any(p["text"] for p in parts):
        raise RuntimeError("Couldn't read email. " + " | ".join("%s: %s" % (p["label"], p["error"]) for p in parts if p["error"]))
    text = "\n\n".join("## %s\n%s" % (p["label"], p["text"] if p["text"] else "⚠️ Couldn't read it: " + p["error"]) for p in parts) \
        if len(parts) > 1 else (parts[0]["text"] or "⚠️ " + parts[0]["error"])
    mails = [dict(m, account=p["label"]) for p in parts for m in p["emails"]]
    return text, mails, parts


# ───────────────────────── voice (natural neural voices) ─────────────────────────

# Free Microsoft neural voices (edge-tts, needs internet): men and women, several English accents.
VOICES = {
    "en-GB-RyanNeural": "Ryan · British man, calm",
    "en-US-AndrewMultilingualNeural": "Andrew · American man, warm",
    "en-US-BrianMultilingualNeural": "Brian · American man, relaxed",
    "en-GB-ThomasNeural": "Thomas · British man, deep",
    "en-US-ChristopherNeural": "Christopher · American man, steady",
    "en-AU-WilliamMultilingualNeural": "William · Australian man",
    "en-US-GuyNeural": "Guy · American man, energetic",
    "en-US-EricNeural": "Eric · American man, friendly",
    "en-IN-PrabhatNeural": "Prabhat · Indian man",
    "en-CA-LiamNeural": "Liam · Canadian man",
    "en-US-AvaMultilingualNeural": "Ava · American woman, bright",
    "en-US-EmmaMultilingualNeural": "Emma · American woman, friendly",
    "en-US-JennyNeural": "Jenny · American woman, clear",
    "en-US-AriaNeural": "Aria · American woman, confident",
    "en-GB-SoniaNeural": "Sonia · British woman, polished",
    "en-GB-LibbyNeural": "Libby · British woman, warm",
    "en-AU-NatashaNeural": "Natasha · Australian woman",
    "en-IN-NeerjaNeural": "Neerja · Indian woman",
    "en-CA-ClaraNeural": "Clara · Canadian woman",
    "en-IE-EmilyNeural": "Emily · Irish woman",
    "en-ZA-LeahNeural": "Leah · South African woman",
    "en-NZ-MollyNeural": "Molly · New Zealand woman",
}
DEFAULT_VOICE = "en-GB-RyanNeural"


def ensure_edge_tts():
    """Install the edge-tts package on first run (in the background at start-up)."""
    try:
        import edge_tts  # noqa: F401
        return True
    except ImportError:
        from . import runtime
        if runtime.ms_store():  # the Store version ships its packages and installs none
            return False
        user = [] if (os.environ.get("PIP_TARGET") or sys.prefix != getattr(sys, "base_prefix", sys.prefix)) else ["--user"]
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet"] + user + ["edge-tts"], capture_output=True, timeout=600)
        try:
            import importlib
            importlib.invalidate_caches()
            import edge_tts  # noqa: F401
            return True
        except ImportError:
            return False


def _edge_mp3(text, voice, rate="+0%"):
    import asyncio
    import edge_tts

    async def run():
        buf = b""
        async for c in edge_tts.Communicate(text, voice, rate=rate).stream():
            if c["type"] == "audio":
                buf += c["data"]
        return buf

    data = asyncio.run(run())
    if not data:
        raise RuntimeError("no audio")
    return data


def tts_mp3(text, lang, voice=""):
    """Speech as mp3 bytes: a natural neural male voice (edge-tts)."""
    return _edge_mp3(text[:1500], voice if voice in VOICES else DEFAULT_VOICE, "+4%")
