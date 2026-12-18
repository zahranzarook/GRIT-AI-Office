"""Simple JSON storage for settings, bots, brands, chat history and run logs."""
import json
import os
import re
import threading
import time
import uuid

from . import db, runtime

APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = db.DATA_DIR  # data/ next to the app (AI_OFFICE_DATA can move it, e.g. for tests)
OUTPUT_DIR = os.path.join(APP_DIR, "outputs")
if runtime.ms_store():  # the Store version's own folder is read-only: loose outputs go with the owner's files
    OUTPUT_DIR = os.path.join(os.path.expanduser("~"), "AI Office Files", "Outputs")

_lock = threading.RLock()


def _path(name):
    return os.path.join(DATA_DIR, name + ".json")


def load(name, default):
    with _lock:
        try:
            with open(_path(name), "r", encoding="utf-8") as f:
                return json.load(f)
        except (OSError, ValueError):
            return default


def save(name, value):
    with _lock:
        os.makedirs(DATA_DIR, exist_ok=True)
        tmp = _path(name) + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(value, f, ensure_ascii=False, indent=2)
        os.replace(tmp, _path(name))


def new_id(prefix="x"):
    return prefix + "_" + uuid.uuid4().hex[:8]


DEFAULT_SETTINGS = {
    "model": "qwen3.5:4b",
    "ollama_url": "http://127.0.0.1:11434",
    "assistant_name": "GRIT AI",         # the chat assistant's name (changeable)
    "folder_access": "chosen",           # "chosen" = the office folder + folders the owner adds; "all" = any folder
    "parallel_agents": 1,                # agents allowed to think at the same time (each needs extra memory)
    "office_name": "My AI Office",       # shown on the office wall, the window and file headers
    "user_name": "",                     # what the team calls the owner (empty = no name)
    "business": "",                      # one or two lines about the owner's work, so the team understands it
    "voice_lang": "en-US",
    "speak_replies": True,
    "internet": True,
    "email_accounts": [],           # [{label, host, port, user}] — passwords live in macOS Keychain
    "email_count": 15,
    "polish_prompt": "",  # the owner's own polish prompt; empty = the built-in one (POLISH_PROMPT)
}
POLISH_PROMPT = (
        "You are a senior content producer. Expand and polish the brief below into complete, ready-to-produce content "
        "for the brand described. Keep its format and headings, make the hook stronger, add the missing detail "
        "(fuller scripts, better examples, clear on-screen text and visual directions), fix anything weak or inaccurate, "
        "and return only the final content in Markdown, with no intro or outro.\n\nBRAND: {brand}\n\nBRIEF:\n{text}"
)
DEFAULT_SETTINGS.update({
    "gemini_model": "",
    "video_planner": "local",  # "local" = Qwen plans videos offline; "gemini" = use Gemini when connected
    "custom_scenes": False,     # Greenday designs each scene with Gemini + the style library (drawn scenes as the safety net)
    "stock_images": True,      # real photos: Wikimedia for real people; Pexels/Openverse when Flow can't make a picture
    "pexels_key": "",          # Pexels (new keys are paused; an existing one still works)
    "unsplash_key": "",        # free Access Key from unsplash.com/developers (best modern photos; 50 searches/hour)
    "pixabay_key": "",         # free key shown at pixabay.com/api/docs once signed in
    "groq_model": "",          # empty = openai/gpt-oss-120b (picked automatically if Groq retires it)
    "groq_team": False,         # Malakian's points and Tankian's check on Groq's big free model (Qwen as backup)
    "auto_listen": True,       # after a spoken message, reopen the mic for a few seconds once Jarvis has answered
    "wake_word": False,         # say "Hey GRIT" to wake him (offline listener, core/wake.py)
    "fast_chat": False,         # Jarvis answers chat via free Groq/Gemini (about a second); Qwen when offline
    "avatar_style": "orb",     # assistant look: orb · face · stardust
    "custom_styles": [],       # the owner's own video looks: {id, name, base preset, accent, bg, ink, font, notes}
    "theme": "dark:blue",      # look: mode (dark · light · midnight) : accent colour
    "voice": "en-GB-RyanNeural",  # Jarvis' voice (free neural voice via edge-tts)
    "setup_done": False,        # the first-run setup screens were completed (or skipped)
    "office_3d": True,          # the 3D office in the Office tab (off = just the teams and people)
    "pizza_party": True,        # the pizza party button in the Office tab
    "flow_images": False,      # Google Flow image generation (off: pictures come from free stock libraries)
    "files_dir": "",            # where the team saves its work (empty: "AI Office Files" in the home folder)
})

# GRIT Studio › <brand folder> › <subfolder>. Each brand's daily tasks are what Malakian works through at 5 PM.
# Lives in MyAIWorkspace (macOS blocks background apps from the Desktop); the Desktop has a shortcut to it.
DEFAULT_STUDIO_DIR = os.path.join(os.path.expanduser("~"), "AI Office Files")
STUDIO_DIR = DEFAULT_STUDIO_DIR  # the owner can move it (Settings › Folders or setup); see _apply_files_dir

# Every day each content brand gets 2 reels: GRIT Studio › <brand> › <date> › <1 - title> (3 files + pictures + video).
REEL_TASKS = {
    "grittech": "{GRIT_TASK}",
    "dcc": "{DCC_TASK}",
    "legendopedia": "Find an underrated legend with a powerful, true, well-documented story (sport, science, history, war, "
                    "exploration, medicine or business) that most people have never heard. Make a 2-3 minute vertical video "
                    "that tells it like an epic: a hook that hides who it is, the world they lived in, what they did, the use "
                    "of it, the change it made, and only then the reveal of their name. End with 'Follow Legendopedia for the "
                    "legends history forgot.'",
}
REELS_PER_DAY = 2
# Brands whose videos have their own length unless a request says otherwise
BRAND_FMT = {"legendopedia": {"aspect": "9:16", "minutes": 2.5, "long": True}}

# grittech.io serves clients anywhere: its reels are location-neutral, except ONE UAE-focused reel a week
# (the first reel on GRIT_UAE_DAY).
GRIT_UAE_DAY = 2  # Wednesday (0 = Monday)
GRIT_TASK = ("Find a fresh, useful angle on websites, apps, AI automation or online growth for small businesses {WHERE} "
             "(a trend, a common mistake, a quick win or a before/after). Make a video (45 seconds to 3 minutes, as long as the topic needs) that teaches ONE clear "
             "thing and ends with a call to action for grittech.io.")
GRIT_WORLD = ("anywhere in the world. Keep it location-neutral: no country, city, region or local currency, and examples "
              "any small-business owner recognises, wherever they are")
# Digital Comedy Club: short animated comedy from what's trending, acted by its own cartoon cast. Reel 1 of the day
# roasts a trend (stand-up or podcast); reel 2 is relatable everyday comedy (a home skit or a podcast snippet).
DCC_TASK = ("Find something funny people are talking about right now: {WHAT}. Check what is trending on YouTube, "
            "Facebook, TikTok, Instagram, X and in celebrity and viral news this week. Write ONE short comedy piece about "
            "it for the Digital Comedy Club cartoon cast (45 seconds to 2 minutes, as long as the jokes keep landing): {FORMAT}. Sarcastic, playful roasting with a "
            "quick setup and a punchline, like 'Shaq says his house is too big. Great. Now I can drive Uber inside his "
            "house and make a living.' Roast only what really happened or was really said; never invent quotes from real "
            "people. End with a cast member saying 'Follow Digital Comedy Club for more.'")
DCC_SLOTS = [
    ("a celebrity moment, a viral clip, a weird headline or an internet trend",
     "a STAND-UP bit by JAY or a PODCAST snippet with DEE and MO roasting it"),
    ("relationships, marriage, family life, parenting or a funny everyday encounter that matches a trend or meme this week",
     "a HOME SKIT with MO, DEE and/or ZOE, or a PODCAST snippet with DEE and MO"),
]
GRIT_UAE = "in the UAE (this is the one UAE-focused reel of the week: local examples, places and habits are welcome)"

# ── Claude | Codex | Antigravity | Grok Build: an international builder community. ONE video a day, and the day of the
# week decides the content pillar and its format (from the community's content guidelines). ──
BUILD_ID = "buildai"
BUILD_PILLARS = [  # Monday … Sunday: (pillar, format, what to make)
    ("AI News & Developments", "AI Brief",
     "the most important AI development of the last few days (a model release, a new capability, an API change or "
     "research that matters to developers and builders). Structure: what happened, who released it, what is new, why it "
     "matters, the original source."),
    ("Coding Agents & Developer Tools", "Feature Breakdown",
     "one new feature or update in a coding agent or developer tool (Claude Code, OpenAI Codex, Google Antigravity, Grok "
     "Build, Cursor, Windsurf, GitHub Copilot, MCP). Structure: the feature, how it works, what it can do, a practical use "
     "case, its limitations, the documentation."),
    ("How-To Tutorials", "Quick Tutorial",
     "a practical, tested how-to a viewer can follow (installing or configuring a coding agent, running a local LLM with "
     "Ollama, connecting an MCP server, an API, an automation, deploying an app). Structure: what we are building, what "
     "you need, the steps, the expected result, one common problem."),
    ("Tips, Tricks & Workflows", "Did You Know?",
     "ONE useful discovery, setting, prompt or workflow that makes coding agents or AI tools more productive (context "
     "management, CLAUDE.md / agent instruction files, permissions, Git with agents, saving tokens). Teach one thing only."),
    ("What Can You Build?", "Build Idea",
     "a realistic product, tool or automation someone could build with AI coding agents. Structure: the problem, the "
     "solution, the features, the suggested tools, who would use it, the honest challenges."),
    ("Projects, Experiments & Community", "Project Discovery",
     "an interesting open-source AI project or GitHub repository. Structure: the name, what it does, why it is "
     "interesting, the tech it uses, who it is for, the link. Credit the original developers."),
    ("Weekly Roundup", "Weekly Digest",
     "the 3-4 most important AI and coding-agent developments of the past week, each in one or two lines with why it "
     "matters. Select, don't list everything."),
]
BUILD_TASK = ("{PILLAR_TASK} Make a vertical video (45 seconds to 3 minutes, as long as the topic needs) in natural, simple international English. Verify everything "
              "with official announcements, documentation, changelogs or GitHub first; say clearly when something is a "
              "preview or not confirmed; never invent features, commands, benchmarks or code. No hype, no clickbait. End "
              "with 'Join the Claude, Codex, Antigravity and Grok Build group to build with AI.' (it is a Facebook group, so the call to action is always to join the group, never to follow)")
REEL_TASKS[BUILD_ID] = BUILD_TASK
REEL_TASKS.clear()  # product: no built-in content brands; the owner adds their own
BRAND_FMT.clear()


def build_pillar(day=None):
    """(pillar, format, description) for a weekday (0 = Monday); today by default."""
    return BUILD_PILLARS[(time.localtime().tm_wday if day is None else day) % 7]


def task_text(brand_id, task, n=0):
    """A brand task as it reads today (the builder community's pillar changes with the weekday; grittech.io's n-th reel
    of the day is worldwide, except the first one on GRIT_UAE_DAY)."""
    if "{DCC_TASK}" in (task or ""):
        what, how = DCC_SLOTS[n % len(DCC_SLOTS)]
        task = task.replace("{DCC_TASK}", DCC_TASK.replace("{WHAT}", what).replace("{FORMAT}", how))
    if "{GRIT_TASK}" in (task or ""):
        uae = time.localtime().tm_wday == GRIT_UAE_DAY and n == 0
        task = task.replace("{GRIT_TASK}", GRIT_TASK.replace("{WHERE}", GRIT_UAE if uae else GRIT_WORLD))
    if "{PILLAR_TASK}" in (task or ""):
        pillar, fmt, what = build_pillar()
        task = task.replace("{PILLAR_TASK}", "Today is %s: pillar '%s', format '%s'. Find %s" % (
            time.strftime("%A"), pillar, fmt, what))
    return task


def reel_tasks(brand_id):
    t = REEL_TASKS.get(brand_id)
    n = 1 if brand_id == BUILD_ID else REELS_PER_DAY
    return [{"task": t, "folder": ""} for _ in range(n)] if t else []


def reel_dir(brand_obj, title, n=1, day=None):
    """GRIT Studio › <brand> › <YYYY-MM-DD> › <n - Title> (a new folder; never overwrites)."""
    day = day or time.strftime("%Y-%m-%d")
    clean = re.sub(r"[^\w &'!,.-]+", "", title or "Reel").strip(" .")[:60] or "Reel"
    base = os.path.join(STUDIO_DIR, brand_obj["folder"], day)
    path = os.path.join(base, "%d - %s" % (n, clean))
    k = 2
    while os.path.exists(path):
        path = os.path.join(base, "%d - %s (%d)" % (n, clean, k))
        k += 1
    os.makedirs(path)
    return path


DEFAULT_BRANDS = [
    {
        "id": "my-business",
        "name": "My Business",
        "about": "Describe your business here: what you do, what you sell and who for.",
        "audience": "Who your customers are.",
        "voice": "Clear, friendly and helpful.",
        "rules": "",
        "color": "#6b8f3d",
        "folder": "My Business",
        "ready_folder": "",
        "tasks": [],
    },
]


WEEKDAYS_9 = {"enabled": False, "time": "09:00", "days": [0, 1, 2, 3, 4]}
# Departments: each is its own office floor. Members live there; teams say who passes work to whom, in order, and follow
# the plain-English instructions written for them. A team can borrow someone from another department (e.g. the manager).
DEFAULT_DEPARTMENTS = [
    {"id": "content", "name": "Content", "emoji": "🎬", "color": "#6f6a8f", "brand": "my-business",
     "instructions": "We make short, useful content for our audience. Keep every fact accurate and write in our brand's voice.",
     "members": ["researcher", "writer", "creative", "editor"],
     "teams": [
         {"id": "idea-to-video", "name": "Idea to video", "output": "video", "schedule": dict(WEEKDAYS_9),
          "steps": ["researcher", "writer", "creative", "manager", "editor"],
          "instructions": "Pick one useful, timely topic for our audience. Research it, write a 60-second vertical video "
                          "script, turn it into a video brief with picture prompts and captions, review it, then make the video."},
         {"id": "article", "name": "Article or post", "output": "files", "schedule": dict(WEEKDAYS_9),
          "steps": ["researcher", "writer", "manager"],
          "instructions": "Research the topic and write a clear, ready-to-publish article or social post, then review it."},
     ]},
    {"id": "marketing", "name": "Marketing", "emoji": "📣", "color": "#5d8573", "brand": "my-business",
     "instructions": "We find businesses that could use what we sell and reach out with short, personal, honest emails.",
     "members": ["data", "inbox", "spy"],
     "teams": [
         {"id": "lead-outreach", "name": "Leads to emails", "output": "files", "schedule": dict(WEEKDAYS_9),
          "steps": ["data", "inbox"],
          "instructions": "Find 10 new businesses in our area that could use what we sell, with a public email address, "
                          "then write a personal email to each one. Save the emails as drafts; don't send anything."},
     ]},
    {"id": "management", "name": "Management", "emoji": "👔", "color": "#a26a5f", "brand": "",
     "instructions": "Keep the whole office on track.",
     "members": ["manager"],
     "teams": [
         {"id": "team-check", "name": "Daily brief", "output": "files", "schedule": dict(WEEKDAYS_9, time="18:00"),
          "steps": ["manager"], "instructions": "Write the daily brief: what every department got done, what's stuck and what comes next."},
     ]},
]

def brand_dir(brand_obj, sub=""):
    """Desktop folder for a brand (created if missing). Falls back to the app's outputs folder."""
    if not brand_obj or not brand_obj.get("folder") or not os.path.isdir(os.path.dirname(STUDIO_DIR)):
        return OUTPUT_DIR
    path = os.path.join(STUDIO_DIR, brand_obj["folder"], sub) if sub else os.path.join(STUDIO_DIR, brand_obj["folder"])
    os.makedirs(path, exist_ok=True)
    return path


ALL_DAYS = [0, 1, 2, 3, 4, 5, 6]

DEFAULT_BOTS = [
    {
        "id": "manager",
        "name": "James",
        "title": "OFFICE MANAGER",
        "emoji": "👔",
        "color": "#a26a5f",
        "tool": "manage",
        "avatar": "m-boss",
        "brand": "",
        "role": "You are James, the team manager. You hand out work, check the quality of every draft before it goes out, and give the owner short, honest team reports. Direct, fair and practical.",
        "task": "Check the team: what got done, what's stuck, and what each person should do next.",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        }
    },
    {
        "id": "researcher",
        "name": "Roohi",
        "title": "RESEARCHER",
        "emoji": "🔎",
        "color": "#83a94b",
        "tool": "research",
        "avatar": "f-hijab",
        "brand": "",
        "role": "You are Roohi, the team's researcher. You search the web, read the best sources, and write clear summaries with the key facts, numbers and source links. You never invent facts.",
        "task": "",
        "next": "writer",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        }
    },
    {
        "id": "writer",
        "name": "Xi Chen",
        "title": "CONTENT WRITER",
        "emoji": "✍️",
        "color": "#5f7d9c",
        "tool": "write",
        "avatar": "f-bob",
        "brand": "",
        "role": "You are Xi Chen, the team's content writer. You turn research into posts, articles and video scripts in the brand's voice: clear, useful and ready to publish.",
        "task": "",
        "next": "manager",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        }
    },
    {
        "id": "inbox",
        "name": "Mateo",
        "title": "OUTREACH",
        "emoji": "✉️",
        "color": "#5d8573",
        "tool": "outreach",
        "avatar": "m-glasses",
        "brand": "",
        "role": "You are Mateo, the team's outreach specialist. For every lead with an email address you read their public website, then write a short, personal email that mentions something real about their business, says plainly how we can help and ends with one simple question, plus two polite follow-ups. You never send anything: the owner sends from his own mail app.",
        "task": "Write personal emails and follow-ups for new leads, and spot replies.",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        },
        "outputs": {
            "excel": True,
            "word": False,
            "numbers": False,
            "pages": False
        },
        "description": "Write a personal outreach email for each new lead in Leads.xlsx and save them in Outreach.xlsx.",
        "max_steps": 30
    },
    {
        "id": "data",
        "name": "Aiko",
        "title": "LEAD RESEARCHER",
        "emoji": "🎯",
        "color": "#6f8fa0",
        "tool": "agent",
        "avatar": "f-bun",
        "brand": "",
        "role": "You are Aiko, the team's lead researcher. You find businesses that match the target you are given, using public web pages only, and save them in Leads.xlsx (tab Leads; columns: Business, Website, Contact name, Email, Phone, City, Why they fit, Source) with Website as the unique column, so no lead is added twice. Never invent names, emails or phone numbers: leave a cell empty if you didn't find it.",
        "task": "Find new leads that match the team's target and add them to Leads.xlsx.",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        },
        "outputs": {
            "excel": True,
            "word": False,
            "numbers": False,
            "pages": False
        },
        "description": "Find new leads that match the team's target and add them to Leads.xlsx.",
        "max_steps": 25
    },
    {
        "id": "creative",
        "name": "Omar",
        "title": "VIDEO BRIEF WRITER",
        "emoji": "🎞️",
        "color": "#8f8257",
        "tool": "polish",
        "avatar": "m-beard",
        "brand": "",
        "role": "You are Omar, the team's video brief writer. You turn an approved script into a complete video brief: scene by scene what is said and what is shown, picture prompts, captions and titles.",
        "task": "",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        }
    },
    {
        "id": "editor",
        "name": "Lena",
        "title": "VIDEO EDITOR",
        "emoji": "🎬",
        "color": "#6f6a8f",
        "tool": "video",
        "avatar": "f-long",
        "brand": "",
        "role": "You are Lena, the team's video editor. You turn a script or a folder of pictures and clips into a finished video.",
        "task": "",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        }
    },
    {
        "id": "spy",
        "name": "Zane",
        "title": "COMPETITOR SPY",
        "emoji": "🔍",
        "color": "#7b5c3c",
        "tool": "spy",
        "avatar": "m-spy",
        "brand": "",
        "role": "You are Zane, the team's competitor spy. Every day you read each competitor's website and YouTube channel and report what changed: new pages, offers, prices, keywords, videos and hashtags. You never log in anywhere and only report what is public.",
        "task": "Check every competitor and report what changed.",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4,
                5,
                6
            ]
        }
    }
]

# Ready-made hires: not in a new office, the owner adds one from New hire with a click
READY_HIRES = [
    {
        "id": "planner",
        "name": "Amara",
        "title": "NOTE TAKER",
        "emoji": "📝",
        "color": "#b0705f",
        "tool": "agent",
        "avatar": "f-pony",
        "brand": "",
        "role": "You are Amara, the team's note taker. You turn rough notes, meeting notes and voice-note text into clean, organised notes: a short summary, the decisions made, and action items with who and by when. You also turn goals into simple plans. Save each set of notes as a Word document in your work folder.",
        "task": "Turn the notes you're given into clean, organised notes with action items, saved as a Word document.",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        },
        "outputs": {
            "excel": False,
            "word": True,
            "numbers": False,
            "pages": False
        },
        "description": "Turn the notes you're given into clean, organised notes with action items, saved as a Word document.",
        "max_steps": 25
    },
    {
        "id": "support",
        "name": "Kofi",
        "title": "CUSTOMER SUPPORT",
        "emoji": "💬",
        "color": "#7d6f94",
        "tool": "agent",
        "avatar": "m-curly",
        "brand": "",
        "role": "You are Kofi, the team's customer support specialist. You draft friendly, accurate replies and FAQs from the owner's own documents and notes, and flag anything you can't answer for the owner to check.",
        "task": "Draft the customer replies or FAQ the request needs and save them as a Word document.",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        },
        "outputs": {
            "excel": False,
            "word": True,
            "numbers": False,
            "pages": False
        },
        "description": "Draft the customer replies or FAQ the request needs and save them as a Word document.",
        "max_steps": 25
    },
    {
        "id": "quotes",
        "name": "Nadia",
        "title": "QUOTES & PROPOSALS",
        "emoji": "🧾",
        "color": "#5f7fa6",
        "tool": "agent",
        "avatar": "f-bun",
        "brand": "",
        "role": "You are Nadia, the team's quotes and proposals writer. From a client's request and the owner's prices and terms (in the brand's rules or the request itself), you write a clear, professional quote or proposal: the client's need in a sentence, what's included, the price lines and total, timing, and terms. Never invent prices: if a price isn't given, leave a clear [price] gap for the owner. Save it as a Word document for the owner to check before sending.",
        "task": "Write a quote or proposal for the client request you're given, saved as a Word document.",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4
            ]
        },
        "outputs": {
            "excel": False,
            "word": True,
            "numbers": False,
            "pages": False
        },
        "description": "Write a quote or proposal for the client request you're given, saved as a Word document.",
        "max_steps": 25
    },
    {
        "id": "spy",
        "name": "Zane",
        "title": "COMPETITOR SPY",
        "emoji": "🔍",
        "color": "#7b5c3c",
        "tool": "spy",
        "avatar": "m-spy",
        "brand": "",
        "role": "You are Zane, the team's competitor spy. Every day you read each competitor's website and YouTube channel and report what changed: new pages, offers, prices, keywords, videos and hashtags. You never log in anywhere and only report what is public.",
        "task": "Check every competitor and report what changed.",
        "next": "",
        "schedule": {
            "enabled": False,
            "time": "09:00",
            "days": [
                0,
                1,
                2,
                3,
                4,
                5,
                6
            ]
        }
    }
]


SECRET_SETTINGS = ("unsplash_key", "pixabay_key", "pexels_key")  # kept in the Keychain / Credential Manager, never the database
SECRET_MASK = "••••••••"
_secret_cache = {}


def _secret(k):
    """A stock-photo key from the computer's password store (cached; '' when none or no store)."""
    if k not in _secret_cache:
        from . import tools
        try:
            _secret_cache[k] = tools.keychain_get(k, "GRIT AI Office stock keys") if tools.has_vault() else ""
        except Exception:
            _secret_cache[k] = ""
    return _secret_cache[k]


def _set_secret(k, value):
    from . import tools
    if not tools.has_vault():
        raise RuntimeError("This computer has no password store the office can use, so the key wasn't saved.")
    if value:
        tools.keychain_set(k, value, "GRIT AI Office stock keys")
    else:
        try:
            tools.keychain_delete(k, "GRIT AI Office stock keys")
        except Exception:
            pass
    _secret_cache[k] = value


def settings():
    """Defaults, overlaid with what the owner saved (stored in the local database, core/db.py)."""
    s = dict(DEFAULT_SETTINGS)
    s.update(db.all_settings())
    for k in SECRET_SETTINGS:
        if k not in DEFAULT_SETTINGS:
            continue
        if s.get(k):  # saved in the database by an earlier version: move it into the password store
            try:
                _set_secret(k, s[k])
                db.set_settings({k: ""})
            except Exception:
                pass
        s[k] = _secret(k) or s.get(k) or ""
    if s.get("assistant_name") == "Nova":  # the old default name, saved by earlier versions
        s["assistant_name"] = DEFAULT_SETTINGS["assistant_name"]
    if (s.get("polish_prompt") or "").strip() == POLISH_PROMPT.strip():  # saved by earlier versions: show the box empty
        s["polish_prompt"] = ""
    _apply_files_dir(s.get("files_dir"))
    return s


_FILES_DIR_SET = [""]  # the chosen folder last applied, so going back to the default only undoes our own change


def polish_prompt(brand_text, text):
    """The polish prompt with the brand and the text filled in: the owner's own when they wrote one, else the built-in.
    An own prompt without {text} still gets the text added at the end."""
    own = (settings().get("polish_prompt") or "").strip()
    if not own or own == POLISH_PROMPT:
        return POLISH_PROMPT.format(brand=brand_text, text=text)
    out = own.replace("{brand}", brand_text)
    return out.replace("{text}", text) if "{text}" in own else out + "\n\n" + text


def _apply_files_dir(path):
    """Point STUDIO_DIR at the owner's chosen save folder (if it still exists), else back to the default."""
    global STUDIO_DIR
    p = os.path.realpath(os.path.expanduser(path)) if path else ""
    if p and os.path.isdir(p):
        STUDIO_DIR = _FILES_DIR_SET[0] = p
    elif _FILES_DIR_SET[0]:
        if STUDIO_DIR == _FILES_DIR_SET[0]:
            STUDIO_DIR = DEFAULT_STUDIO_DIR
        _FILES_DIR_SET[0] = ""


def set_files_dir(path):
    """Save the team's work in another folder from now on. Earlier files stay where they are (nothing is moved).
    An empty path goes back to "AI Office Files" in the home folder."""
    p = os.path.realpath(os.path.expanduser(str(path or "").strip())) if str(path or "").strip() else ""
    if p:
        if not os.path.isdir(p):
            raise ValueError("That folder doesn't exist.")
        if not os.access(p, os.W_OK):
            raise ValueError("The office can't save in that folder. Pick one you can write to.")
        if p in (os.path.realpath(os.path.expanduser("~")), os.path.realpath(os.sep)) or os.path.dirname(p) == p:
            raise ValueError("Pick a folder inside your home folder, not the whole drive or home folder.")
        if p.startswith(os.path.realpath(APP_DIR)):
            raise ValueError("Pick a folder outside the app's own files.")
    db.set_settings({"files_dir": p})
    db.audit("owner", "settings.files_dir", p or "default")
    _apply_files_dir(p)
    return STUDIO_DIR


def owner():
    """The owner's name as set in Settings (empty if not set)."""
    return (settings().get("user_name") or "").strip()


def save_settings(patch):
    """Save only known settings (unknown keys from the UI are ignored)."""
    clean = {k: v for k, v in (patch or {}).items() if k in DEFAULT_SETTINGS}
    for k in SECRET_SETTINGS:
        if k in clean:
            v = (clean.pop(k) or "").strip()
            if v != SECRET_MASK and v != _secret(k):
                _set_secret(k, v)
                db.audit("owner", "settings.key", k)
    if clean:
        db.set_settings(clean)
        db.audit("owner", "settings.save", ", ".join(sorted(clean)))
    return settings()


def public_settings():
    """Settings for the window: stock-photo keys show as saved, never in full."""
    s = settings()
    for k in SECRET_SETTINGS:
        if s.get(k):
            s[k] = SECRET_MASK
    return s


def _seeded(kind, defaults, read, write):
    """First start: put the starter set in the database once (deleting them all later is respected)."""
    items = read()
    if not items and not db.get_setting("_seeded_" + kind, False):
        write(json.loads(json.dumps(defaults)))
        db.set_settings({"_seeded_" + kind: True})
        items = read()
    return items


MATEO_OLD_ROLE = "You are Mateo, the team's marketing email writer. Open Leads.xlsx in your work folder and, for every lead with an email address that isn't in Outreach.xlsx yet, write one short, personal email: mention something specific about their business, say clearly how we can help, end with one simple question. Save them in Outreach.xlsx (tab Emails; columns: Business, Contact name, Email, Subject, Email text, Status) with Email as the unique column and Status \"Draft, not sent\". You write the emails; you never send them."


def bots():
    items = _seeded("agents", DEFAULT_BOTS, db.agents, db.save_agents)
    if not db.get_setting("_upgraded_mateo", False):  # offices made before his outreach desk: upgrade Mateo if untouched
        new = next((b for b in DEFAULT_BOTS if b["id"] == "inbox"), None)
        for b in items:
            if b.get("id") == "inbox" and b.get("tool") == "agent" and (b.get("role") or "").strip() == MATEO_OLD_ROLE and new:
                b.update(tool="outreach", role=new["role"], task=new["task"], title=new["title"])
                db.save_agents(items)
        db.set_settings({"_upgraded_mateo": True})
    return items


def save_bots(items):
    db.save_agents(items)


def brands():
    return _seeded("brands", DEFAULT_BRANDS, db.brands, db.save_brands)


def save_brands(items):
    db.save_brands(items)


def departments():
    return _seeded("departments", DEFAULT_DEPARTMENTS, db.departments, db.save_departments)


def save_departments(items):
    """Every bot lives in one department: a bot listed in several keeps only its last place."""
    home = {}
    for d in items:
        for b in d.get("members") or []:
            home[b] = d["id"]
    for d in items:
        d["members"] = [b for b in dict.fromkeys(d.get("members") or []) if home.get(b) == d["id"]]
    db.save_departments(items)


def department(dept_id):
    return next((d for d in departments() if d.get("id") == dept_id), None)


# Video looks. A brand picks one (video_style); custom looks are saved in settings["custom_styles"] and build on a preset.
# Each preset's script shape, picture rules and narrator come from the profile it carries (STYLE_PROFILE).
VIDEO_STYLES = [  # id, name, what it looks like, best for
    ("free", "Auto", "Picks Clean motion, Bold captions or Playful shapes for each video from its script.", "Mixed content"),
    ("matte", "Clean motion", "Calm, premium motion graphics with photos, numbers and icons.", "Tips, facts, explainers"),
    ("captions", "Bold captions", "Huge word-by-word captions with punch words. Fast and loud.", "Opinions, news, hot takes"),
    ("anim", "Animated cartoon", "Animates whatever the script is about: people, couples, kids, pets and animals, in the place the story happens.", "Funny stories, couples, pets, kids, any idea"),
    ("stick", "Stick Figure Story", "Hand-drawn stick figures act out every line on paper, with doodled icons and handwritten words.", "Explainers, life lessons, money, psychology"),
    ("clay", "Clay 3D", "A soft 3D clay world: chunky 3D icons and lettering floating on a pastel stage.", "Tips, facts, kids, friendly brands"),
    ("board", "Whiteboard Explainer", "A marker draws each idea on a whiteboard as it's said.", "Teaching, how things work, business explainers"),
    ("kinetic", "Kinetic Type", "Big bold words slam in on the beat over bright colour blocks. Works even with the sound off.", "Motivation, quotes, hot takes, lists"),
    ("chat", "Text Message Story", "The story plays out as a phone text chat, with typing dots and a voice for each person.", "Drama, relationships, funny conversations"),
    ("toon", "Comedy cast", "A ready-made cartoon cast on a comedy stage, podcast set or at home.", "Stand-up bits and podcast-style jokes"),
    ("shapes", "Playful shapes", "Cute flat cartoon characters with faces and speech bubbles.", "Life lessons, feelings, simple stories"),
    ("saga", "Cinematic story", "Black and gold, cinematic camera moves; keeps who it's about secret until the reveal.", "True stories, history, biographies (2-3 min)"),
    ("legend", "Gold documentary", "Black stage, embossed gold capitals, gold-framed photos.", "Short true stories, motivation"),
    ("grit", "Dark tech", "Dark matte, embossed surfaces with one accent colour.", "Tech, business, product updates"),
    ("build", "Tech explainer", "Real-software visuals: apps, code, chats and diagrams building up step by step.", "Software, AI tools, tutorials"),
]
from . import formats as _formats  # ready-made business and creator formats (plain data, no imports back)
VIDEO_STYLES += _formats.styles()
STYLE_CATEGORY = dict({"free": "auto", "matte": "motion", "captions": "create", "anim": "story", "stick": "story", "clay": "create",
                       "board": "create", "kinetic": "motion", "chat": "story", "toon": "story", "shapes": "story", "saga": "story",
                       "legend": "story", "grit": "motion", "build": "motion"},
                      **{k: v[1] for k, v in _formats.FORMATS.items()})
STYLE_PROFILE = {"toon": "dcc", "anim": "anim", "saga": "legendopedia", "grit": "grittech", "build": "buildai", "chat": "chat"}
LEGACY_STYLE = {"legendopedia": "saga", "dcc": "toon", "grittech": "grit", "buildai": "build"}  # brands made before looks existed


def custom_style(style_id):
    sid = str(style_id or "")[7:] if str(style_id or "").startswith("custom:") else ""
    return next((c for c in settings().get("custom_styles") or [] if c.get("id") == sid), None) if sid else None


def direction_look(direction):
    """The look a written direction asks for ('… as a whiteboard video …'), else Auto, which picks per script."""
    try:
        from . import video
        return video.look_asked(direction) or video.look_named(direction) or "free"
    except Exception:
        return "free"


def style_direction(style_or_brand):
    """The owner's own written video direction for a look id ('custom:…') or a brand, or ''."""
    v = style_or_brand
    if isinstance(v, dict):
        v = v.get("video_style") or ""
    elif v and not str(v).startswith("custom:"):
        v = (brand(v) or {}).get("video_style") or ""
    return ((custom_style(v) or {}).get("direction") or "").strip()


def video_style(b):
    """The preset a brand's videos use ("" = none chosen). Custom looks resolve to the preset they build on."""
    b = brand(b) if isinstance(b, str) else b
    if not b:
        return ""
    v = b.get("video_style") or LEGACY_STYLE.get(b.get("id"), "")
    if v.startswith("custom:"):
        c = custom_style(v) or {}
        if c.get("direction") and not c.get("base"):
            return direction_look(c["direction"])
        return c.get("base", "matte")
    return v if v in dict((s[0], 1) for s in VIDEO_STYLES) else ""


def style_key(b):
    """The writing/picture profile for a brand (or brand id): comes from its look, so any page can use any style."""
    return STYLE_PROFILE.get(video_style(b), "")


def brand(brand_id):
    for b in brands():
        if b["id"] == brand_id:
            return b
    return None


_RUN_LOCK = threading.Lock()


def next_run_id(brand_label):
    """The next run number for this brand today: DDMMYYYY-NN (13122026-01, 13122026-02, …)."""
    day = time.strftime("%d%m%Y")
    with _RUN_LOCK:
        taken = load("run_ids", {})
        key = "%s|%s" % (brand_label or "General", day)
        n = int(taken.get(key, 0)) + 1
        taken = {k: v for k, v in taken.items() if k.endswith("|" + day)}  # only today's counters are needed
        taken[key] = n
        save("run_ids", taken)
    return "%s-%02d" % (day, n)


def log_run(entry):
    with _RUN_LOCK:
        runs = load("runs", [])
        entry.setdefault("at", time.strftime("%Y-%m-%d %H:%M"))
        runs.insert(0, entry)
        save("runs", runs[:300])  # enough for several brands' worth of runs, grouped in Recent runs


def save_output(title, text, folder=None):
    folder = folder or OUTPUT_DIR
    os.makedirs(folder, exist_ok=True)
    safe = "".join(c if c.isalnum() or c in " -_" else "" for c in title)[:50].strip() or "output"
    base = time.strftime("%Y-%m-%d_%H%M%S_") + safe.replace(" ", "_")
    path, n = os.path.join(folder, base + ".md"), 2
    while os.path.exists(path):  # never overwrite earlier work
        path, n = os.path.join(folder, "%s_%d.md" % (base, n)), n + 1
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return path
