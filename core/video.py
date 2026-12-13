"""Video bot: turns an episode folder into a finished vertical video.

Episode folder (GRIT Studio/<brand>/00 Episodes/<name>/) holds:
  - the script (.docx / .md / .txt)     required (or the bot uses the newest Legendopedia script from GRIT Studio)
  - the voice-over (.m4a / .mp3 / .wav)  optional: without it a free neural voice (edge-tts) reads the script
  - images (.jpg / .png / .webp)          optional but recommended

Pipeline: narration → voice timings → images (+ Qwen looks at each one) → scene plan (Gemini, else Qwen)
→ checks → Remotion render of the AutoEpisode template → loudness master → Qwen checks frames → delivery.
"""
import base64
import glob
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

from . import gemini, llm, store, story, tools

LEG_ROOT = os.path.join(os.path.expanduser("~"), "MyAIWorkspace", "Legendopedia")
# The video maker ships inside the app (video-engine/); its packages download on the first video.
APP_ENGINE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "video-engine")
PROJECT = os.environ.get("AI_OFFICE_VIDEO_ENGINE") or (APP_ENGINE if os.path.isdir(APP_ENGINE)
                                                       else os.path.join(LEG_ROOT, "project"))
VIDEOS_OUT = os.path.join(store.STUDIO_DIR, "03 Legendopedia", "05 Videos")
# One place for everything: episode folders live in GRIT Studio on the Desktop (old location kept as a fallback)
EPISODES = (os.path.join(store.STUDIO_DIR, "03 Legendopedia", "00 Episodes") if os.path.isdir(store.STUDIO_DIR)
            else os.path.join(LEG_ROOT, "episodes"))
OLD_EPISODES = os.path.join(LEG_ROOT, "episodes")

# ── every brand gets its own episode folders: GRIT Studio › <brand> › 00 Episodes ──
STYLE_FOR_BRAND = store.LEGACY_STYLE  # (kept for old callers) each brand keeps ONE look: see store.video_style
CTX = {"brand": None}  # the brand of the episode being made


def brand_obj(brand_or_id):
    return store.brand(brand_or_id) if isinstance(brand_or_id, str) else brand_or_id


def brand_folder(b, sub):
    """<GRIT Studio>/<brand folder>/<sub>, or None for a brand without its own folder."""
    if not b or not b.get("folder") or not os.path.isdir(store.STUDIO_DIR):
        return None
    return os.path.join(store.STUDIO_DIR, b["folder"], sub)


def episodes_dir(b):
    if b and b.get("id") == "legendopedia":
        return EPISODES
    return brand_folder(b, "00 Episodes")


def videos_dir(b):
    if not b:
        return None  # a folder that belongs to no brand: the video stays in that folder only
    if b.get("id") == "legendopedia":
        return VIDEOS_OUT
    return brand_folder(b, "05 Videos")


DATE_DIR = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def reel_folders():
    """Every reel folder: GRIT Studio › <brand> › <YYYY-MM-DD> › <n - title> (newest first)."""
    out = []
    for b in store.brands():
        base = brand_folder(b, "")
        if not base or not os.path.isdir(base):
            continue
        for day in os.listdir(base):
            if DATE_DIR.match(day) and os.path.isdir(os.path.join(base, day)):
                out += [os.path.join(base, day, r) for r in os.listdir(os.path.join(base, day))
                        if os.path.isdir(os.path.join(base, day, r)) and not r.startswith(".")]
    return sorted(out, key=os.path.getmtime, reverse=True)


def all_episode_dirs():
    """(brand, folder) for every brand that has its own folder, Legendopedia first."""
    out = [(store.brand("legendopedia"), EPISODES)]
    for b in store.brands():
        d = episodes_dir(b)
        if d and b.get("id") != "legendopedia":
            out.append((b, d))
    return out


def brand_of_folder(folder):
    real = os.path.realpath(folder)
    for b in store.brands():
        base = brand_folder(b, "")
        if base and real.startswith(os.path.realpath(base) + os.sep):
            return b
    for b, d in all_episode_dirs():
        if d and real.startswith(os.path.realpath(d) + os.sep):
            return b
    if real.startswith(os.path.realpath(OLD_EPISODES) + os.sep):
        return store.brand("legendopedia")
    return None


def brand_name():
    b = CTX.get("brand")
    return b["name"] if b else "this channel"


def brand_voice(b):
    """The AI narrator for a brand: its own pick, else the one that suits its look."""
    return (b or {}).get("ai_voice") or BRAND_VOICE.get(store.style_key(b))


def brand_logo(b):
    """Copy the brand's logo into the video engine; returns its path under public/ ("" = no logo)."""
    src = (b or {}).get("logo") or ""
    dest_dir = os.path.join(PROJECT, "public", "brand")
    if os.path.isdir(dest_dir):
        for f in os.listdir(dest_dir):
            os.remove(os.path.join(dest_dir, f))
    if not src or not os.path.isfile(src):
        return ""
    os.makedirs(dest_dir, exist_ok=True)
    ext = os.path.splitext(src)[1].lower() if os.path.splitext(src)[1].lower() in (".png", ".jpg", ".jpeg", ".webp") else ".png"
    shutil.copy(src, os.path.join(dest_dir, "logo" + ext))
    return "brand/logo" + ext


def cta_title(style):
    b = CTX.get("brand")
    return ["Follow for more"] if style == "shapes" else ["Follow for", "more"]

AUDIO = (".m4a", ".mp3", ".wav", ".aac", ".aiff", ".aif", ".caf", ".ogg", ".flac")
IMAGES = (".jpg", ".jpeg", ".png", ".webp")
SCRIPTS = (".docx", ".md", ".txt")
DRAW_KINDS = ["prop", "crowd", "versus", "timeline", "headline", "erase", "spark", "journey", "rise"]
KINDS = ["image", "big", "date", "icon", "count", "keys", "switch", "quote", "dots", "person", "cta"] + DRAW_KINDS
ICONS = ("check close plus minus arrowRight arrowLeft arrowUp arrowDown chevronRight play pause search link copy code terminal lock "
         "unlock star heart bolt globe chat user mail bell sliders home download upload image video mic speaker chart trendUp dollar "
         "calendar clock shield warning info sparkles chip folder file eye pin bag bank phone pulse quote menu flag").split()
ACCENTS = ["#B5471F", "#1F5FA8", "#2E7A55", "#8A3D9E", "#A8781A", "#A3303A", "#2B6E7A"]
VOICE = "en-US-AndrewNeural"   # free Microsoft neural voice used when no voice-over is supplied
CTA_LINE = {}  # brands whose ending isn't a 'Follow' line (set the brand's own ending in Rules instead)
BRAND_VOICE = {"buildai": "en-US-AndrewMultilingualNeural",  # by look (store.style_key): warm, conversational
               "legendopedia": "en-US-ChristopherNeural"}  # deep, authoritative storyteller (Cinematic story)
BRAND_TONE = {"legendopedia": {"rate": 0.9, "pitch": "-7Hz"}}  # slower and deeper: an epic narrator  # the most natural free English voice: warm, conversational
FPS = 30
SIZES = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}  # any size asked for


# ───────────────────────── environment ─────────────────────────

def _env():
    """PATH for node/npx/ffmpeg on Mac and Windows: the app's own tools first (the office may start with a minimal PATH)."""
    from . import runtime
    return runtime.env([os.path.join(store.DATA_DIR, "bin")])


def _which(name):
    return shutil.which(name, path=_env()["PATH"])


def ensure_ffmpeg():
    if _which("ffmpeg"):
        return
    try:  # free static ffmpeg shipped inside a pip package
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        os.makedirs(os.path.join(store.DATA_DIR, "bin"), exist_ok=True)
        link = os.path.join(store.DATA_DIR, "bin", "ffmpeg.exe" if os.name == "nt" else "ffmpeg")
        if not os.path.exists(link):
            if os.name == "nt":  # Windows: no symlinks without admin rights, so a copy
                shutil.copy(exe, link)
            else:
                os.symlink(exe, link)
    except ImportError:
        raise RuntimeError("ffmpeg is missing. Run install.sh again (it adds a free copy).")


def _run(cmd, step=None, cwd=PROJECT, timeout=900, label=""):
    p = subprocess.run(cmd, cwd=cwd, env=_env(), capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        tail = (p.stderr or p.stdout or "").strip().splitlines()[-6:]
        raise RuntimeError("%s failed: %s" % (label or cmd[0], " | ".join(tail)[:400]))
    return p.stdout


def ensure_project(step):
    if not _which("node") or not _which("npx"):
        raise RuntimeError("The video maker's Node.js is missing. Open Settings › This computer & AI models and press "
                           "'Get the video maker', then run the bot again.")
    if not os.path.isdir(os.path.join(PROJECT, "src", "videos", "auto")):
        raise RuntimeError("The video maker is missing from the app folder (video-engine), so the video itself wasn't made. "
                           "The brief, picture prompts and captions are ready in the episode folder.")
    if not os.path.isdir(os.path.join(PROJECT, "node_modules", "remotion")):
        step("First video: downloading the video engine's parts (a few minutes, only once)")
        _run(["npm", "install", "--no-audit", "--no-fund"], timeout=1800, label="npm install")
    ensure_ffmpeg()
    ensure_engine_files()


# Sounds and textures every look uses. A missing one stops the whole render ("AssetDownloadError"), so any that
# are missing are filled in before rendering: quiet stand-ins for sounds, a plain texture for the grain.
ENGINE_SOUNDS = ("click", "hit", "keytap", "pop", "riser", "swoosh", "tick", "whoosh", "bass", "blip", "boom", "buzz", "camera_flash",
                 "cash", "chime", "ding", "glitch", "notify", "pop2", "rise_short", "shutter", "sparkle", "success", "swipe", "tap",
                 "thud", "tick_tock", "type", "whip", "whoosh_low")


def ensure_engine_files():
    pub = os.path.join(PROJECT, "public")
    sfx = os.path.join(pub, "sfx")
    os.makedirs(sfx, exist_ok=True)
    for name in ENGINE_SOUNDS:
        f = os.path.join(sfx, name + ".wav")
        if not os.path.isfile(f) or os.path.getsize(f) < 64:
            _silent_wav(f, 0.4)
    lengths = os.path.join(sfx, "lengths.json")
    if not os.path.isfile(lengths):
        with open(lengths, "w") as fh:
            json.dump({n: 0.4 for n in ENGINE_SOUNDS}, fh)
    grain = os.path.join(pub, "grain.png")
    if not os.path.isfile(grain) or os.path.getsize(grain) < 64:
        _plain_png(grain, 64)


def _silent_wav(path, seconds, rate=48000):
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
        w.writeframes(b"\x00\x00" * int(rate * seconds))


def _plain_png(path, size):
    import struct, zlib
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    raw = b"".join(b"\x00" + b"\x80" * size for _ in range(size))  # mid-grey: the overlay blend leaves colours as they are
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 0, 0, 0, 0)) \
        + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def ensure_style_library(step):
    """Greenday's style library (open-source Remotion components) and the packages it needs; downloaded once."""
    from . import stylelib
    missing = [p for p in stylelib.NPM if not os.path.isdir(os.path.join(PROJECT, "node_modules", *p.split("/")))]
    if missing:
        step("Installing animation packages (once)")
        ver = json.load(open(os.path.join(PROJECT, "node_modules", "remotion", "package.json")))["version"]
        _run(["npm", "install", "--no-audit", "--no-fund"] + ["%s@%s" % (p, ver) for p in missing], timeout=1800, label="npm install")
    if not stylelib.installed(PROJECT):
        step("Downloading Greenday's style library (once, about a minute)")
        stylelib.install(PROJECT, step)


# ───────────────────────── inputs ─────────────────────────

def latest_episode():
    """The newest reel (or episode) folder without a video yet, across every brand."""
    reels = [r for r in reel_folders() if not glob.glob(os.path.join(r, "*.mp4"))]
    if reels:
        return reels[0]
    todo = []
    for _, d in all_episode_dirs():
        if d and os.path.isdir(d):
            todo += [x for x in glob.glob(os.path.join(d, "*")) if os.path.isdir(x) and not glob.glob(os.path.join(x, "*.mp4"))]
    todo.sort(key=os.path.getmtime, reverse=True)
    return todo[0] if todo else None


def _pages_text(path):
    """Apple Pages document → plain text (Pages exports it; nothing else can read the format)."""
    out = os.path.join(tempfile.gettempdir(), "grit-pages-%d.txt" % (abs(hash(path)) % 10 ** 8))
    script = ('tell application "Pages"\n set d to open (POSIX file "%s")\n export d to (POSIX file "%s") as unformatted text\n'
              ' close d saving no\nend tell' % (path.replace('"', '\\"'), out))
    subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=120)
    return open(out, encoding="utf-8", errors="ignore").read() if os.path.exists(out) else ""


def _norm_name(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def find_folder(text):
    """A folder the owner names in a request ("make a video from the micheal caine new folder"): any folder in GRIT Studio
    (brand folders, dates, reels) or on the Desktop whose name appears in the text. The longest name wins."""
    t = " %s " % _norm_name(text)
    from . import permissions
    roots = permissions.search_roots()  # only the office's folders (or everywhere common when the owner allowed all)
    best, size = None, 0
    for root, depth in roots:
        if not os.path.isdir(root):
            continue
        base = root.rstrip("/").count("/")
        for d, subs, _ in os.walk(root):
            if d.count("/") - base >= depth:
                subs[:] = []
            subs[:] = [x for x in subs if not x.startswith(".") and x not in ("node_modules",)]
            name = _norm_name(os.path.basename(d))
            if d != root and len(name) >= 4 and not DATE_DIR.match(os.path.basename(d)) and " %s " % name in t and len(name) > size:
                best, size = d, len(name)
    return best


def _read_script(path):
    if path.lower().endswith(".pages"):
        return _pages_text(path)
    if path.lower().endswith(".docx"):
        from docx import Document
        doc = Document(path)
        rows = [" ".join(c.text for c in r.cells) for t in doc.tables for r in t.rows]
        return "\n".join([p.text for p in doc.paragraphs] + rows)
    text = open(path, encoding="utf-8", errors="ignore").read()
    if text.lstrip().startswith("{\\rtf"):  # TextEdit rich text saved with a .txt/.rtf name
        try:
            text = subprocess.run(["textutil", "-convert", "txt", "-stdout", path], capture_output=True, text=True, timeout=30).stdout or text
        except Exception:
            pass
        if text.lstrip().startswith("{\\rtf"):  # no textutil: strip RTF codes
            text = text.replace("\\\n", "\n")
            text = re.sub(r"\{\\(fonttbl|colortbl|\*\\expandedcolortbl)[^}]*\}+", "", text)
            text = re.sub(r"\\'([0-9a-f]{2})", lambda m: bytes([int(m.group(1), 16)]).decode("cp1252", "ignore"), text)
            text = re.sub(r"\\[a-zA-Z]+-?\d* ?|[{}]", "", text)
    return text


def gather(folder):
    files = sorted(os.listdir(folder))
    full = lambda f: os.path.join(folder, f)
    audio = [full(f) for f in files if f.lower().endswith(AUDIO) and not f.startswith(".")]
    from . import reference
    images = [full(f) for f in files if f.lower().endswith(IMAGES) and not f.startswith(".") and not reference.is_reference(f)]  # references are for the look
    scripts = [full(f) for f in files if f.lower().endswith(SCRIPTS) and not f.startswith(".")
               and f.lower() not in ("facts.md", "storyboard.md", "publish.md", "script.md", "review.md", "style.txt", "image prompts.txt", "flow project.txt", "caption & titles.docx")
               and not f.upper().startswith("ADD PHOTOS") and "image" not in f.lower()]  # an image brief isn't the script
    return audio, images, scripts


def image_brief(folder):
    """{picture name: what it shows / when to use it} from the owner's image brief in the folder: any .txt/.md/.docx with
    'image' in its name, lines like 'door.jpg - she bangs on the farmhouse doors' (or the Image prompts.txt format)."""
    from . import images as image_maker
    out = {}
    for f in sorted(os.listdir(folder)):
        if "image" not in f.lower() or not f.lower().endswith((".txt", ".md", ".docx", ".pages", ".rtf")) or f.startswith("."):
            continue
        try:
            text = _read_script(os.path.join(folder, f))
        except Exception:
            continue
        for m in re.finditer(r"^\s*(?:[-*•\d.)]+\s*)?([\w .'’()…-]+?)\.(?:jpe?g|png|webp|heic)\s*[:\-–—|=>]+\s*(.+)$", text, re.I | re.M):
            out[m.group(1).strip().lower().replace(" ", "-")] = m.group(2).strip()
        for m in re.finditer(r"name: (\S+)\nShow: (.+)", text):
            out.setdefault(m.group(1).lower(), m.group(2).strip())
    return out


def calm_scenes(scenes, tj, step=None, min_s=2.4):
    """No rushing: a scene that cuts in mid-sentence (on a word) must get at least min_s seconds on screen and leave the
    one before it the same, or it is dropped and the scene before it plays on."""
    sents = tj.get("sentences") or []

    def start(sc):
        i = int(sc.get("s", 0) or 0)
        if i >= len(sents):
            return 0.0
        st, en, say = sents[i]["start"], sents[i]["end"], sents[i].get("say", "")
        w = str(sc.get("w") or "").lower()
        k = say.lower().find(w) if w else -1
        return st + (en - st) * (k / max(1, len(say))) if k > 0 else st

    keep = []
    for n, sc in enumerate(scenes):
        if sc.get("w") and keep and not sc.get("chapter"):
            t0 = start(sc)
            nxt = next((start(x) for x in scenes[n + 1:]), (sents[-1]["end"] if sents else t0 + 9))
            if t0 - start(keep[-1]) < min_s or nxt - t0 < min_s:
                continue
        keep.append(sc)
    if step and len(keep) < len(scenes):
        step("Pacing: %d quick cuts merged so every scene has time to breathe" % (len(scenes) - len(keep)))
    for k, sc in enumerate(keep, 1):
        sc["id"] = "s%d" % k
    return keep


def voice_only(folder, audio, b, step, pictures=True):
    """A folder with only the owner's voice-over: listen to it, write its script (VOICE-OVER, word for word) and the picture
    list, so Greenday can make the whole video around his voice."""
    from . import groq, images as image_maker, zedit
    work = os.path.join(folder, ".greenday")
    os.makedirs(work, exist_ok=True)
    listen = zedit._mp3(audio, work)
    name = (b or {}).get("name") or "the channel"
    ask = ("This is the voice-over of a %s video (%s). Return JSON {\"title\": \"a short title, max 7 words\", "
           "\"lines\": [every spoken sentence, WORD FOR WORD in English, in order, one sentence per item], "
           "\"pictures\": [8-16 pictures for the story's moments: {\"keyword\": ONE word that is spoken in that moment, "
           "\"show\": what the photo must show in one concrete line, \"search\": [3 short stock-photo searches]}], "
           "\"person\": {\"keyword\": \"the legend's surname as spoken\", \"name\": \"their full name\"} or {}}. "
           "Pictures are real places, objects, people doing things and era scenes, never abstract ideas."
           % (name, ((b or {}).get("about") or "")[:200]))
    got, text = None, ""
    if gemini.has_key():
        step("Listening to your voice-over (Gemini)")
        try:
            raw = gemini.generate(ask + "\n\nThe audio is attached.", 0.2, json_mode=True,
                                  images=[("audio/mp3", base64.b64encode(open(listen, "rb").read()).decode())])
            got = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        except Exception as e:
            step("Gemini couldn't listen (%s); trying Groq" % str(e)[:60])
    if not (got or {}).get("lines") and groq.has_key():
        step("Writing down your voice-over (Groq Whisper)")
        segs = groq.translate_audio(listen)
        text = " ".join(x["text"] for x in segs).strip()
        raw = (gemini.generate(ask + "\n\nTHE VOICE-OVER (as text):\n" + text, 0.2, json_mode=True) if gemini.has_key()
               else groq.generate(ask + "\n\nTHE VOICE-OVER (as text):\n" + text, 0.2, json_mode=True))
        got = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
    lines = [str(x).strip() for x in (got or {}).get("lines") or [] if str(x).strip()]
    if not lines:
        raise RuntimeError("Couldn't listen to the voice-over: connect Gemini or Groq in Settings, or add the script "
                           "(a .txt with the words you said) to the folder.")
    title = str((got or {}).get("title") or lines[0][:40]).strip()
    with open(os.path.join(folder, "Voice-over script.txt"), "w", encoding="utf-8") as f:
        f.write("TITLE\n%s\n\nVOICE-OVER\n%s\n" % (title, "\n".join(lines)))
    rows = [(re.sub(r"\W+", "", str(p.get("keyword") or "")).lower(), str(p.get("show") or ""), p.get("search") or [])
            for p in (got.get("pictures") or []) if isinstance(p, dict) and p.get("keyword") and p.get("show")]
    who = got.get("person") or {}
    finds = [(re.sub(r"\W+", "", str(who.get("keyword"))).lower(), str(who.get("name")))] if who.get("keyword") and who.get("name") else []
    if pictures and rows and not image_maker.prompts_path(folder):
        image_maker.write_prompts(folder, rows[:16], finds)
    try:  # its length decides the shape (a 2-3 minute story gets chapters' pacing and YouTube extras)
        probe = zedit._ff().replace("ffmpeg", "ffprobe")
        secs = float(subprocess.run([probe if os.path.exists(probe) else "ffprobe", "-v", "error", "-show_entries",
                                     "format=duration", "-of", "csv=p=0", audio],
                                    capture_output=True, text=True, timeout=60).stdout.strip() or 0)
    except Exception:
        secs = 0
    secs = secs or len(" ".join(lines).split()) / 2.4  # about 2.4 spoken words a second
    if secs > 96 and not os.path.exists(os.path.join(work, "format.json")):
        json.dump({"aspect": "9:16", "minutes": round(secs / 60, 2), "long": True, "chapters": []},
                  open(os.path.join(work, "format.json"), "w"))
    step("Your voice-over: %d sentences, %d pictures to find" % (len(lines), len(rows)))


def newest_studio_script(b=None):
    b = b or store.brand("legendopedia")
    base = os.path.join(store.STUDIO_DIR, b["folder"]) if b and b.get("folder") else ""
    folders = glob.glob(os.path.join(base, "03 Script*")) if base else []
    docs = sorted((p for f in folders for p in glob.glob(os.path.join(f, "*.docx"))), key=os.path.getmtime, reverse=True)
    return docs[0] if docs else None


# ───────────────────────── AI helpers ─────────────────────────

def ask_json(prompt, schema, step=None, local=None):
    """Local Qwen by default (Settings: video_planner = "gemini" to use Gemini when connected)."""
    if local is None:
        local = store.settings().get("video_planner") != "gemini"
    if not local and gemini.has_key():
        err = None
        for attempt in range(2):
            try:
                txt = gemini.generate(prompt + "\n\nReturn ONLY valid JSON.", temperature=0.4, json_mode=True)
                txt = re.sub(r"^```(?:json)?|```$", "", txt.strip(), flags=re.M).strip()
                txt = txt[txt.find("{"): txt.rfind("}") + 1]
                txt = re.sub(r",\s*([}\]])", r"\1", txt)  # tolerate trailing commas
                return json.loads(txt)
            except Exception as e:
                err = e
                print("Gemini attempt %d failed: %s" % (attempt + 1, e), flush=True)
        if step:
            step("Gemini failed (%s), using %s instead" % (str(err)[:90], llm.model_label()))
    return llm.chat([{"role": "user", "content": prompt}], schema=schema, temperature=0.3, timeout=900)


def look_at(path):
    """Qwen vision: one-line description of an image (who/what, era, colour or black & white)."""
    try:
        from PIL import Image
        im = Image.open(path).convert("RGB")
        im.thumbnail((768, 768))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=85)
        b64 = base64.b64encode(buf.getvalue()).decode()
        r = llm.chat([{"role": "user", "content": "Describe this image in one short line for a video editor: who or what it shows, "
                       "the setting, and whether it is an old black-and-white photo. Max 20 words.", "images": [b64]}], temperature=0.2, timeout=300)
        return r.strip().splitlines()[0][:160] if r.strip() else ""
    except Exception as e:
        return "(couldn't look: %s)" % str(e)[:60]


def is_mono(path):
    try:
        from PIL import Image, ImageStat
        im = Image.open(path).convert("RGB")
        im.thumbnail((200, 200))
        r, g, b = ImageStat.Stat(im).mean
        hsv = im.convert("HSV")
        return ImageStat.Stat(hsv).mean[1] < 28
    except Exception:
        return False


def slugify(t):
    s = re.sub(r"[^a-z0-9]+", "-", (t or "episode").lower()).strip("-")
    return s[:40] or "episode"


# ───────────────────────── steps ─────────────────────────

NARRATION_SCHEMA = {"type": "object", "properties": {
    "title": {"type": "string"},
    "sentences": {"type": "array", "items": {"type": "object", "properties": {
        "beat": {"type": "string"}, "say": {"type": "string"}}, "required": ["beat", "say"]}}},
    "required": ["title", "sentences"]}


BEATS = ["hook", "hook", "origin", "origin", "struggle", "struggle", "turn", "turn", "impact", "impact", "forgotten", "forgotten", "cta"]


# How a script is read:
#   • Only the VOICE-OVER (or NARRATION / VO) section is spoken, word for word.
#   • The section ends at the next heading: a Markdown heading, a line in capitals, a known section name
#     (On-Screen Ideas, Visuals, Caption, Hashtags, Photo ideas, Sources, Notes...) or any short title-like line.
#   • Everything else (hooks, slides, visual directions, captions, hashtags) is never read aloud; the
#     visual directions are passed to the scene planner as ideas for what to show.
SECTION_WORDS = (r"on[\s-]*screen|visuals?|slides?|scenes?|shots?|b[\s-]*roll|images?|photos?|pictures?|captions?|hashtags?|tags|"
                 r"sources?|fact\s*sources?|facts|notes?|music|sound|sfx|cta|call\s*to\s*action|description|title|hook|script|"
                 r"thumbnail|text|on[\s-]*screen\s*text|ideas?|references?|credits?|posting|publish")
HEADING_RE = re.compile(r"^\s*(#+\s|\*\*[^*]+\*\*\s*:?\s*$|\*\*[^*]{2,40}:\s*\*\*|[A-Z][A-Z0-9 &'/()-]{3,}:?\s*$|(?:%s)\b[^.!?]{0,40}:?\s*$)" % SECTION_WORDS, re.I)
DIRECTION_RE = re.compile(r"(^\s*[*_]*\s*(visual|slide\s*\d*|scene\s*\d*|shot|text|on[\s-]*screen|b[\s-]*roll|image|photo|caption|sfx|music)\s*\d*\s*[:\-–—])"
                          r"|\b(a photo of|an image of|close[\s-]*up|cut to|fade to (black|white)|split[\s-]*screen|motion blur|high contrast|"
                          r"desaturated|texture|overlaid|overlay|composite image|footage|archival photo|b[\s-]*roll)\b|#\w", re.I)


def _is_heading(t):
    words = t.rstrip(":").split()
    if HEADING_RE.match(t):
        return True
    # a short title-like line with no sentence punctuation, e.g. "On-Screen Ideas", "Caption", "Rosa & Claudette Contrast"
    return (len(words) <= 5 and not re.search(r"[.!?,\"”]$", t) and sum(w[:1].isupper() for w in words) >= max(1, len(words) - 1))


def clean_narration(sents):
    """Last safety net: never speak a visual direction, a hashtag line or an emoji-only line."""
    out = []
    for x in sents:
        say = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d]+", "", x["say"]).strip()
        say = re.sub(r"\s+#\w+.*$", "", say).strip()
        if not say or DIRECTION_RE.search(say) or not re.search(r"[A-Za-z]{2}", say):
            continue
        out.append(dict(x, say=say))
    return out


def visual_notes(text):
    """The script's own visual directions (Visuals, Slides, On-Screen Ideas...): ideas for the scene planner, never spoken."""
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    notes, on = [], False
    for t in lines:
        if re.match(r"^\s*#*\s*(voice[\s-]*over|narration|vo|caption|hashtags?|sources?|fact\s*sources?)\b", t, re.I) and len(t.split()) <= 5:
            on = False
            continue
        if re.match(r"^\s*#*\s*(on[\s-]*screen|visuals?|slides?|scenes?|shots?|b[\s-]*roll|image\s*ideas?|photo\s*ideas?)\b", t, re.I) and len(t.split()) <= 5:
            on = True
            continue
        if re.match(r"^(#\w+\s*)+$", t):
            continue
        if on or DIRECTION_RE.search(t):
            notes.append(re.sub(r"^[-*•]\s*", "", t))
    return " | ".join(notes)[:1500]


def voiceover_section(text):
    """If the script has a VOICE-OVER / NARRATION section, take those lines exactly (no AI rewriting)."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"^\s*#*\s*\**\s*(voice[\s-]*over|narration|vo)\b\s*\**\s*:?\s*\**\s*$", l.strip(), re.I)), None)
    if start is None:
        return None
    body = []
    for l in lines[start + 1:]:
        t = l.strip()
        if not t:
            continue
        if _is_heading(t):  # next section: stop reading
            break
        body.append(re.sub(r"^[-*•]\s*|^\d+[.)]\s*|^\*\*|\*\*$", "", t))
    text = " ".join(body)
    sents = [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z\"“])", text) if x.strip()]
    sents = [x["say"] for x in clean_narration([{"say": x} for x in sents])]
    if len(sents) < 3:
        return None
    n = len(sents)
    out = []
    for i, sv in enumerate(sents):
        beat = "cta" if i == n - 1 and re.search(r"\b(follow|join)\b", sv, re.I) else BEATS[min(len(BEATS) - 2, int(i * (len(BEATS) - 1) / max(1, n - 1)))]
        out.append({"beat": beat, "say": sv})
    return out


VO_LINE = re.compile(r"^\s*[-*•]?\s*\**\s*(?:vo|v\.o\.|voice[\s-]*over|narrator|narration)\s*\**\s*[:\-–—]\s*(.+)$", re.I)


def vo_lines(text):
    """Scripts written as 'Scene 1 … / VO: … / Text: …': the VO lines are the narration, word for word;
    the other lines (what the scene shows, on-screen text) become notes for the scene planner."""
    lines = text.splitlines()
    if sum(1 for l in lines if VO_LINE.match(l)) < 2:
        return None
    sents, notes, pending = [], {}, []
    for l in lines:
        m = VO_LINE.match(l)
        if not m:
            t = l.strip()
            if t:
                pending.append(t)
            continue
        say = re.sub(r"^[\"“”']+|[\"“”']+$", "", m.group(1).strip()).strip()
        if not say:
            continue
        parts = [x.strip() for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])", say) if x.strip()]
        for k, part in enumerate(parts):
            if k == 0 and pending:
                notes[len(sents)] = " ".join(pending)[-500:]
            sents.append(part)
        pending = []
    if len(sents) < 2:
        return None
    n = len(sents)
    out = [{"beat": "cta" if i == n - 1 and re.search(r"\b(follow|join)\b", sv, re.I) else BEATS[min(len(BEATS) - 2, int(i * (len(BEATS) - 1) / max(1, n - 1)))],
            "say": sv} for i, sv in enumerate(sents)]
    head = next((l.strip() for l in lines if l.strip() and not VO_LINE.match(l)), "")
    head = re.sub(r"^\W*(title|video|script)\s*[:\-–—]\s*", "", head, flags=re.I).strip(" *#")
    return (head[:60] if 0 < len(head) <= 60 else ""), out, notes


def narration(script_text, has_voiceover, step):
    """The spoken sentences, with the ending line following the owner's setting (off / custom / the brand's own)."""
    from . import rules
    title, sents, notes = _narration(script_text, has_voiceover, step)
    bid = (CTX.get("brand") or {}).get("id")
    if sents and not has_voiceover:  # his own recording can't be changed: only AI-voiced lines are adjusted
        last_is_end = sents[-1].get("beat") == "cta" or rules.is_ending_sentence(sents[-1]["say"], bid)
        if rules.ending_off(bid) and last_is_end and len(sents) > 2:
            sents = sents[:-1]
            step("Ending line left out (your rule)")
        elif rules.ending_custom(bid):
            line = {"beat": "cta", "say": rules.ending_custom(bid)["text"]}
            sents = (sents[:-1] if last_is_end else sents) + [line]
    return title, sents, notes


def _narration(script_text, has_voiceover, step):
    step("Reading the script")
    labelled = [m.group(1).strip().upper() for m in re.finditer(r"(?m)^\s*\**([A-Z][A-Za-z .'-]{0,18}?)\**\s*:\s+\S", script_text)]
    cast_lines = len([x for x in labelled if x.replace(" ", "") not in ("NARRATOR", "VO", "V.O.", "VOICEOVER", "VOICE-OVER", "NARRATION",
                                                                        "TITLE", "HOOK", "CAPTION", "TOPIC", "NOTE", "NOTES")])
    vo = vo_lines(script_text) if cast_lines < 2 else None  # a cartoon's dialogue: keep every character's lines, not only the narrator's
    if cast_lines >= 2 and not voiceover_section(script_text):  # a plain dialogue script: every labelled line is spoken as written
        said = [l.strip() for l in script_text.splitlines() if re.match(r"^\s*\**[A-Z][A-Za-z .'-]{0,18}?\**\s*:\s+\S", l)
                and not re.match(r"^\s*\**(TITLE|HOOK|CAPTION|TOPIC|NOTES?)\b", l, re.I)]
        if len(said) >= 3:
            sents = clean_narration([{"beat": "story", "say": l} for l in said])
            if sents and re.search(r"\b(follow|subscribe)\b", sents[-1]["say"], re.I):
                sents[-1]["beat"] = "cta"
            elif not has_voiceover:
                sents.append({"beat": "cta", "say": "NARRATOR: Follow for more."})
            sents[0]["beat"] = "hook"
            return "", sents, {}  # the title comes from the folder's name
    if vo:
        t, sents, notes = vo
        if sents[-1]["beat"] != "cta" and not has_voiceover:
            sents.append({"beat": "cta", "say": "Follow for more."})
        return (t or sents[0]["say"][:40]), sents, notes
    exact = voiceover_section(script_text)
    if exact and exact[-1]["beat"] != "cta" and not has_voiceover:  # no follow line in the script: add one
        b = CTX.get("brand")
        exact.append({"beat": "cta", "say": "Follow %s for more." % brand_name() if b else "Follow for more."})
    if exact:
        m = re.search(r"^\s*(?:%s|TITLE)\s*[—:-]\s*(.+)$" % re.escape(brand_name().upper()), script_text, re.M | re.I)
        title = (m.group(1).split(",")[0].strip() if m else exact[0]["say"])[:60]
        return title, exact, {}
    rule = ("Copy every spoken sentence WORD FOR WORD, exactly as written (the voice-over was recorded from it). "
            if has_voiceover else
            "Keep the wording, but make it ready to be read aloud: spell out numbers and dates as spoken words, "
            "short sentences, 130-200 words in total. ")
    b = CTX.get("brand")
    about = (b.get("about") or "")[:160] if b else "a short video"
    prompt = ("Below is a script for a %s short video (%s). Extract ONLY the " % (brand_name(), about) +
              "voice-over narration, in order, as separate sentences. Ignore headings, hooks written as notes, slide or visual "
              "directions, on-screen text, image and photo ideas, captions, hashtags and anything describing what to SHOW. "
              + rule +
              "Give each sentence a beat from: hook, origin, struggle, turn, impact, forgotten, cta. The last sentence should be the "
              "call to action (if the script has none, add: \"%s\"). " % (
                  "Follow %s for more." % brand_name() if b else "Follow for more.") +
              "Also give a short title (max 6 words).\n\nSCRIPT:\n" + script_text[:9000])
    try:
        r = ask_json(prompt, NARRATION_SCHEMA, step)
    except Exception as e:  # the model couldn't read it: the plain sentences below still make a video
        step("Couldn't read the script with the model (%s); using its sentences as they are" % str(e)[:60])
        r = {}
    sents = [{"beat": (s.get("beat") or "story").lower(), "say": re.sub(r"\s+", " ", s.get("say", "")).strip()}
             for s in r.get("sentences", []) if s.get("say", "").strip()]
    sents = clean_narration(sents)
    if len(sents) < 3:  # keep going with what there is: the script's own sentences, without headings and notes
        plain = re.sub(r"(?m)^\s*(#+.*|[-*•]\s.*|[A-Z][A-Z &/-]{2,}:?\s*)$", " ", script_text)
        plain = re.sub(r"[*_`>#]+", " ", plain)
        said = [x.strip() for x in re.split(r"(?<=[.!?])\s+", re.sub(r"\s+", " ", plain)) if len(x.split()) >= 3][:14]
        sents = clean_narration([{"beat": "story", "say": x} for x in said])
        if len(sents) >= 2:
            step("Couldn't find a voice-over section, so the script's own sentences are read out")
            sents[0]["beat"] = "hook"
            if not re.search(r"\b(follow|subscribe)\b", sents[-1]["say"], re.I) and not has_voiceover:
                sents.append({"beat": "cta", "say": "Follow %s for more." % brand_name() if CTX.get("brand") else "Follow for more."})
            return (r.get("title") or sents[0]["say"][:40]).strip(), sents, {}
        raise RuntimeError("Couldn't find the narration in the script. Put the voice-over text in a .txt file in the episode folder.")
    return (r.get("title") or brand_name()).strip(), sents, {}


def make_voice(slug, audio, stories_path, step, voice=None):
    py = sys.executable
    if audio:
        step("Timing your voice-over to the script")
        out = _run([py, "scripts/align_voiceover.py", audio, stories_path, slug], label="voice alignment")
        checks = [l.strip() for l in out.splitlines() if "CHECK" in l]
    else:
        step("No voice-over found: recording one with a free AI voice")
        try:
            out = _run([py, "scripts/tts.py", stories_path, "--engine", "edge", "--voice", voice or VOICE, "--speed", "1.0", "--only", slug],
                       label="AI voice", timeout=900)
        except Exception as e:  # the voice must never stop the video: the computer's own voice, or silent timing
            step("The AI voice didn't work (%s); using this computer's own voice" % str(e)[:80])
            out = _run([py, "scripts/tts.py", stories_path, "--engine", "system", "--only", slug], label="computer voice", timeout=900)
        if "FALLBACK built-in voice" in out:
            step("The online AI voice wasn't reachable, so this computer's own voice read some lines")
        if "FALLBACK silent" in out:
            step("No voice was available for some lines, so they're silent with captions on screen")
        checks = []
    wm = os.path.join(store.DATA_DIR, "vosk-model-small-en-us-0.15")  # the offline speech model the wake word already uses
    if os.path.isdir(wm):  # every word gets its real start and end time, so the captions and cuts land on the spoken word
        step("Timing every spoken word")
        try:
            step(_run([py, "scripts/words_align.py", slug, wm], label="word timing", timeout=900).strip().splitlines()[-1])
        except Exception as e:
            step("Word timing skipped, using sentence timing (%s)" % str(e)[:120])
    tj = json.load(open(os.path.join(PROJECT, "out", slug, "voice.timings.json")))
    return tj, checks


def prep_images(images, step):
    if not images:
        return []
    step("Preparing %d image%s" % (len(images), "s" if len(images) > 1 else ""))
    before = set(os.listdir(os.path.join(PROJECT, "public", "media"))) if os.path.isdir(os.path.join(PROJECT, "public", "media")) else set()
    _run([sys.executable, "scripts/prep_media.py"] + images, label="image prep")
    man = json.load(open(os.path.join(PROJECT, "public", "media", "manifest.json")))
    out = []
    for src in images:
        name = os.path.splitext(os.path.basename(src))[0].replace(" ", "-").lower()
        key = next((k for k in man if os.path.splitext(os.path.basename(k))[0] == name), None)
        if not key:
            continue
        info = man[key]
        step("Looking at %s" % os.path.basename(src))
        out.append({"src": key, "orientation": info.get("orientation", "landscape"), "mono": is_mono(src),
                    "about": look_at(src), "keywords": name_keywords(os.path.basename(src))})
    return out


GENERIC = set("image images img photo photos pic pics picture pictures copy final edited edit screenshot screen shot "
              "jpeg jpg png webp heic untitled file download downloads".split())


def name_keywords(filename):
    """'nyc-streetcar_2.jpg' -> ['nyc streetcar', 'streetcar', 'nyc'] (generic words and numbers dropped)."""
    stem = os.path.splitext(filename)[0].lower()
    toks = [t for t in re.split(r"[-_\s.()]+", stem) if t and t not in GENERIC and not t.isdigit() and len(t) > 1]
    out = []
    if len(toks) > 1:
        out.append(" ".join(toks))
    out += sorted(set(toks), key=len, reverse=True)
    return out


def keyword_anchor(keywords, sents):
    """First place the voice-over says one of the keywords: (sentence index, exact word(s) as spoken)."""
    for kw in keywords:
        words = kw.split()
        pat = r"\b" + r"\s+".join(re.escape(w) for w in words)
        pat += r"\w*\b" if len(words[-1]) >= 4 else r"(?:s|es|'s)?\b"   # car/cars, streetcar/streetcars, legend/legendary
        for i, st in enumerate(sents):
            m = re.search(pat, st["say"], re.I)
            if m:
                return i, m.group(0)
    return None


PLAN_SCHEMA = {"type": "object", "properties": {
    "accent": {"type": "string"},
    "scenes": {"type": "array", "items": {"type": "object", "properties": {
        "s": {"type": "integer"}, "w": {"type": "string"}, "kind": {"type": "string", "enum": KINDS},
        "title": {"type": "array", "items": {"type": "string"}}, "accent": {"type": "array", "items": {"type": "string"}},
        "key": {"type": "string"}, "image": {"type": "string"}, "pill": {"type": "string"}, "icon": {"type": "string"},
        "value": {"type": "number"}, "from": {"type": "number"}, "unit": {"type": "string"}, "prefix": {"type": "string"},
        "suffix": {"type": "string"}, "label": {"type": "string"}, "word": {"type": "string"}, "fromIcon": {"type": "string"},
        "toIcon": {"type": "string"}, "fromLabel": {"type": "string"}, "toLabel": {"type": "string"},
        "lines": {"type": "array", "items": {"type": "string"}}, "by": {"type": "string"}, "name": {"type": "string"},
        "role": {"type": "string"}, "wipe": {"type": "boolean"}}, "required": ["s", "kind"]}}},
    "required": ["scenes"]}

KIND_GUIDE = """Scene kinds (pick by MEANING; every scene has `s` = sentence index where it starts, optional `w` = exact phrase from that
sentence where the cut lands mid-sentence, optional `key` = exact phrase from that sentence where the main motion lands,
`title` = on-screen headline as 1-2 short lines (max 16 characters per line, max 5 words per line), `accent` = 1 word from the title to colour):
- image: a photo. fields: image (one of the image paths), title, pill (optional caption). Strongest image goes to the turning point.
- big: a headline with pulsing rings. fields: title, label (1-6 chars shown inside, e.g. a year) or icon. Good for hooks and turning points.
- date: a date plate counting up. fields: label (month or 'YEAR'), value (number), from (start number), pill (place).
- icon: a pressed key-tile icon. fields: title, icon, pill. For a single idea/object/place.
- count: a big number counting up on a plate. fields: title (lead-in words), value, unit, prefix/suffix, key (the phrase saying the number).
- keys: 2-4 letter keycaps pressed one by one. fields: title, word (2-4 letters/digits e.g. NO, WON, 1ST, 100), key.
- switch: two-state switch flipping from before to after. fields: title, fromIcon, toIcon, fromLabel, toLabel (<=7 letters each), pill, key (the word naming the change).
- quote: a quote card. fields: lines (2-4 short lines), by (who said it). Only real, attributed quotes from the script.
- dots: a spinning dot ring = time passing / waiting / forgotten. fields: title, label.
- person: a name card. fields: name, role (short), title, pill.
- cta: the final 'Follow' button scene. fields: title (e.g. ["Follow for", "more legends"]).
Set wipe:true on at most 2 scenes that start a hard topic change (e.g. 'but then', 'why forgotten')."""


def plan(title, tj, images, step):
    step("Planning the scenes")
    sents = tj["sentences"]
    listing = "\n".join("%d. [%s] (%.1fs-%.1fs) %s" % (s["i"], s["beat"], s["start"], s["end"], s["say"]) for s in sents)
    imgs = "\n".join("- %s (file keyword: '%s'; %s%s): %s" % (i["src"], (i.get("keywords") or ["-"])[0], i["orientation"],
                                                                ", black & white" if i["mono"] else "", i["about"]) for i in images) or "(no images: use components only)"
    target = max(6, min(28, int(round(tj["duration"] / 2.8))))
    prompt = (
        "You are the editor of " + brand_name() + ", fast-cut story videos (vertical 9:16 unless the brief asks for another size), in a calm matte "
        "neumorphic style. Plan the scenes for this voice-over.\n\nTITLE: %s\nVOICE-OVER (%.1f s), sentences with timing:\n%s\n\n"
        "IMAGES AVAILABLE:\n%s\n\n%s\n\nRules:\n- About %d scenes in total: a new scene every 2-4 seconds, never more than 5 seconds on one "
        "scene. Long sentences get 2-3 scenes (use `w` for mid-sentence cuts on a key word).\n- Scenes are in time order. The first "
        "scene starts at sentence 0 with no `w`. The last scene is kind 'cta' on the last sentence.\n- `w` and `key` must be copied "
        "EXACTLY from the text of sentence `s` (case-sensitive), and each `w` must come later in the voice-over than the previous cut.\n"
        "- Alternate image scenes with component scenes; use each image at most twice; don't use the same kind more than 2 times in a row.\n"
        "- Each image's FILE KEYWORD says where it belongs: show it exactly when the voice-over says that word or the thing it refers to "
        "(e.g. keyword 'kfc' -> the words 'fried chicken'; 'wiper' -> 'rubber blade'), cutting on that word with `w`.\n"
        "- On-screen text must be short and true to the script; numbers and dates only if the script says them. Headlines reuse the "
        "strongest words of the voice-over (e.g. 'Never earned a cent', 'Patent 743,801'); never vague labels like 'The Problem' or 'Today's World'.\n"
        "- Use the number kinds whenever the script says a year, date or number (date, count, keys), and always set `icon` and `accent`.\n"
        "- Choose `accent` (one colour for the whole video) from: %s.\n- Icons must be from: %s."
    ) % (title, tj["duration"], listing, imgs, KIND_GUIDE, target, ", ".join(ACCENTS), ", ".join(ICONS))
    return ask_json(prompt, PLAN_SCHEMA, step)


SENTENCE_SCHEMA = {"type": "object", "properties": {
    "kind": {"type": "string", "enum": [k for k in KINDS if k not in ("cta", "quote")]},
    "title": {"type": "string"}, "icon": {"type": "string", "enum": ICONS}, "image": {"type": "string"},
    "value": {"type": "number"}, "unit": {"type": "string"}, "label": {"type": "string"}, "word": {"type": "string"},
    "name": {"type": "string"}, "role": {"type": "string"}, "fromIcon": {"type": "string", "enum": ICONS},
    "toIcon": {"type": "string", "enum": ICONS}, "fromLabel": {"type": "string"}, "toLabel": {"type": "string"}, "key": {"type": "string"}},
    "required": ["kind", "title"]}


# ── drawn scenes: show what the sentence MEANS, not a generic icon ──
DRAW_PROPS = ["bus", "car", "train", "ship", "plane", "newspaper", "mic", "megaphone", "book", "document", "bulb", "trophy", "medal",
              "crown", "coins", "house", "factory", "court", "gavel", "chain", "flag", "globe", "pin", "phone", "camera", "film", "music",
              "ball", "heart", "clock", "calendar", "rocket", "flask", "pen", "letter", "key", "lock", "seat", "fire", "star", "person",
              "ballot", "brain", "road"]
PROP_WORDS = [
    (r"\bbus(es)?\b|streetcar|tram", "bus"), (r"\bcars?\b|\bdriv(e|er|ing)\b|taxi", "car"), (r"\btrains?\b|railway|station", "train"),
    (r"\bships?\b|\bboats?\b|\bsail|voyage|navy|\bsea\b|ocean", "ship"), (r"\bplanes?\b|\bfl(ew|y|ight)\b|pilot|airport", "plane"),
    (r"newspaper|headline|\bpress\b|reporter|journalist|\bnews\b|magazine", "newspaper"), (r"\bspeech|\bspoke|voice|silenc|microphone|interview", "mic"),
    (r"protest|rally|march(ed|es)?\b|campaign|activis", "megaphone"), (r"\bbooks?\b|novel|author|library", "book"),
    (r"\blaws?\b|contract|patent|certificate|degree|treaty|document", "document"), (r"\bidea|invent|discover|genius|breakthrough", "bulb"),
    (r"\bwon\b|\bwin(s|ning)?\b|champion|award|prize|trophy", "trophy"), (r"medal|olympi|\bgold\b|honou?r", "medal"),
    (r"\bking|\bqueen|royal|crown|throne|empire", "crown"), (r"money|\bpaid\b|dollar|million|\brich\b|salary|\bcents?\b|price|cost|fortune|bankrupt", "coins"),
    (r"\bhome\b|\bhouse|family|childhood", "house"), (r"factory|industr|workers?\b|company|business", "factory"),
    (r"\bcourt|judge|trial|arrest|justice|\bsued\b|lawyer", "court"), (r"verdict|sentenced|ruled|convicted", "gavel"),
    (r"freedom|\bfree\b|slaver|chains?\b|escape", "chain"), (r"\bcountry|nation|\bflag|independen|\bwar\b|army", "flag"),
    (r"\bworld|global|everywhere|international|countries", "globe"), (r"\bcity|\btown|street|village", "pin"),
    (r"phone|\bcall(ed)?\b|\bapp\b", "phone"), (r"photo|camera|picture", "camera"), (r"\bmovie|\bfilm|hollywood|cinema|actor|actress", "film"),
    (r"\bsong|music|\bsang|singer|album|concert", "music"), (r"football|soccer|basketball|baseball|cricket|\bmatch\b|\bsport", "ball"),
    (r"\blove|married|heart|kindness", "heart"), (r"\bhours?\b|minutes|waiting|\blate\b|\btime\b", "clock"),
    (r"\bmonths?\b|\bweeks?\b|\bdays?\b", "calendar"), (r"\bspace\b|rocket|nasa|launch|\bmoon\b", "rocket"),
    (r"scien|\blab\b|experiment|chemist|medicine|\bcure|vaccine|doctor|disease", "flask"), (r"\bwrote|\bwrit(er|ing)|poet|signed", "pen"),
    (r"\bletters?\b|\bmail\b", "letter"), (r"unlock|secret|\bkey\b", "key"), (r"prison|\bjail|locked|\bbanned?\b", "lock"),
    (r"\bseat|\bsat\b|\bchair|\bsit\b", "seat"), (r"\bfire\b|burn|flame|rage|anger", "fire"), (r"famous|celebrit|\bstars?\b|legend", "star"),
    (r"\bvot(e|ed|ing)\b|election|ballot", "ballot"), (r"\bmind\b|\bsmart|math|\bthink|brain", "brain"), (r"\broad\b|journey|walked|\bmiles\b|\bpath\b", "road"),
]
NUMWORD = r"(\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fifteen|twenty|thirty|fifty|a hundred|a few|several|many)"
IDEA_RULES = [  # (pattern, kind) checked in order; the first match is the suggested drawing for that sentence
    (r"\b(newspapers?|headlines?|the press|reporters?|the media|magazines?)\b|\bcalled (her|him|them|it)\b", "headline"),
    (r"\b(forgot|forgotten|erased|overlooked|vanished|lost to history|written out|nobody remembers|no one remembers)\b", "erase"),
    (r"\b" + NUMWORD + r"\s+(days?|weeks?|months?|years?|decades?|centuries)\s+(earlier|later|before|after|ago)\b|\buntil (decades|years) later\b", "timeline"),
    (r"\b(first|the only|alone|before anyone|stood up|stood out|one of the|among)\b", "crowd"),
    (r"\b(spark(ed)?|ignit\w*|kick(ed)? off|started it|began a|movement|inspired)\b", "spark"),
    (r"\bfrom [A-Z][a-z]+.{0,30}\bto [A-Z][a-z]+|\b(journey|travel(l?ed)?|route|road|sailed|flew|drove|walked)\b", "journey"),
    (r"\b(grew|growing|rose|rise|rising|soared|doubled|tripled|spread|skyrocket\w*|record)\b", "rise"),
    (r"\b(but|while|instead|unlike|versus|vs)\b", "versus"),
]
NEG = r"\b(refused|silenced|rejected|banned|denied|lost|failed|never|ignored|no one|nobody|mocked|stopped|blocked)\b"
POS = r"\b(won|approved|passed|succeeded|finally|achieved|proved|changed)\b"
CROSS = r"\b(silenced|rejected|banned|denied|lost|failed|blocked|stopped|cancell?ed|destroyed|shut down)\b"  # the object itself was negated
NAME_RE = re.compile(r"\b([A-Z][a-z]+(?:\s+(?:de |van |von |da |al-)?[A-Z][a-z]+)+)\b")


LEAD = ("In", "But", "The", "Yet", "And", "So", "Then", "When", "While", "History", "Follow", "After", "Before", "Today", "Meet", "This", "That")


def names_in(text):
    out = []
    for n in NAME_RE.findall(text):
        w = n.split()
        while w and w[0] in LEAD:
            w = w[1:]
        if len(w) >= 2:
            out.append(" ".join(w))
    return out


def story_names(sents):
    """People named in the narration, most mentioned first (the hero of the story is usually first)."""
    counts = {}
    for st in sents:
        for n in names_in(st["say"]):
            counts[n] = counts.get(n, 0) + 1
    # a surname mentioned alone counts for the full name too ("Colvin" → "Claudette Colvin"),
    # and "But <name>" is how a story turns to its real hero
    for st in sents:
        for n in list(counts):
            last = n.split()[-1]
            if re.search(r"\b%s\b" % re.escape(last), st["say"]) and n not in st["say"]:
                counts[n] += 1
            if re.search(r"\b(but|yet|meet)\s+%s\b" % re.escape(n), st["say"], re.I):
                counts[n] += 2
    return sorted(counts, key=lambda n: -counts[n])


def props_for(text):
    return [name for pat, name in PROP_WORDS if re.search(pat, text, re.I)]


def prop_for(text):
    return (props_for(text) or [None])[0]


def draw_idea(say, prev_say="", story=None):
    """Rule-based: the drawing that best shows what this sentence means (or None)."""
    story = story or []
    hero = story[0] if story else ""
    here = names_in(say)
    low = say.lower()
    for pat, kind in IDEA_RULES:
        if not re.search(pat, say, re.I):
            continue
        if kind == "headline":
            q = re.search(r"[\"“']([^\"”']{4,60})[\"”']", say)
            head = (q.group(1) if q else re.sub(r"^\W*(yet|but|and|so)\W+", "", say, flags=re.I).split(",")[0][:48]).strip(" .,!?")
            stamp = re.search(NEG, say, re.I)
            return {"kind": "headline", "headline": head, "stamp": stamp.group(1) if stamp else None}
        if kind == "erase":
            return {"kind": "erase", "text": (here or [hero] or ["Her name"])[0], "label": None}
        if kind == "timeline":
            m = re.search(r"\b" + NUMWORD + r"\s+(days?|weeks?|months?|years?|decades?|centuries)\s+(earlier|later|before|after|ago)\b", say, re.I)
            gap = ("%s %s %s" % m.groups()) if m else "decades later"
            other = [n for n in story if n != hero][:1]
            if m and m.group(3).lower() in ("earlier", "before"):
                pts = [{"label": (hero.split()[-1] if hero else "First")}, {"label": (other[0].split()[-1] if other else "Then")}]
            else:
                pts = [{"label": "Then"}, {"label": "Later"}]
            return {"kind": "timeline", "points": pts, "label": gap}
        if kind == "crowd":
            return {"kind": "crowd", "count": 9, "highlight": 2, "label": (here or [hero] or [""])[0] or None}
        if kind == "spark":
            m = re.search(r"\b(?:of|for|to) (the |a )?([a-z]+(?: [a-z]+)?)", low)
            return {"kind": "spark", "label": (m.group(2).title() if m else None)}
        if kind == "journey":
            m = re.search(r"\bfrom ([A-Z][a-z]+).{0,30}\bto ([A-Z][a-z]+)", say)
            return {"kind": "journey", "prop": prop_for(say) or "road", "fromPlace": m.group(1) if m else None, "toPlace": m.group(2) if m else None}
        if kind == "rise":
            return {"kind": "rise", "label": None}
        if kind == "versus":
            near = here + [n for n in names_in(prev_say) if n not in here]
            pair = (near + [n for n in story if n not in near])[:2]
            if len(pair) == 2 and len(near) >= 1 and (here or re.search(r"\b(but|instead)\b", low)):
                win = "right" if re.search(r"\bbut\b|\byet\b|\binstead\b", low) else "left"
                return {"kind": "versus", "left": {"label": pair[1] if win == "right" else pair[0], "prop": "person"},
                        "right": {"label": pair[0] if win == "right" else pair[1], "prop": "person"}, "win": win}
    p = prop_for(say)
    if p:
        mark = "cross" if re.search(CROSS, say, re.I) else ("check" if re.search(POS, say, re.I) else None)
        return {"kind": "prop", "prop": p, "mark": mark}
    if re.search(CROSS, say, re.I):
        return {"kind": "prop", "prop": "person", "mark": "cross"}
    return None


VISUAL_MENU = (
    "- prop: draw ONE object that the sentence is about (bus, newspaper, trophy, mic, court, coins, ship...) -> prop; "
    "mark = 'cross' only if that object itself was silenced/banned/lost, 'check' if it was won/approved\n"
    "- crowd: one person stands out from a crowd (first, only, alone, among many) -> label = their name\n"
    "- versus: two people or things compared (but, while, instead, unlike) -> left.label, right.label, win = the side that matters\n"
    "- timeline: time passing between two moments (two months earlier, decades later) -> points = 2 labels, label = the gap\n"
    "- headline: newspapers / the press / being called something -> headline = what they said, stamp = one verdict word\n"
    "- erase: someone or something forgotten, erased, overlooked -> text = the name being erased\n"
    "- spark: something started a bigger movement -> label = what it started\n"
    "- journey: travel or a route between places -> prop = vehicle, fromPlace, toPlace\n"
    "- rise: growth, spread, getting bigger -> label\n"
    "- date: the sentence names a year -> value = the year; count: an amount -> value, unit\n"
    "- person: introduces a person -> name, role (max 4 words); quote: a short quote someone said -> lines, by\n"
    "- image: one of these photos fits the sentence -> image = its path\n%s\n"
)
SENTENCE_SCHEMA = {"type": "object", "properties": {
    "kind": {"type": "string", "enum": [k for k in KINDS if k not in ("cta", "big", "icon", "keys", "switch", "dots")]},
    "title": {"type": "string"}, "image": {"type": "string"}, "prop": {"type": "string", "enum": DRAW_PROPS},
    "mark": {"type": "string", "enum": ["none", "cross", "check"]}, "value": {"type": "number"}, "unit": {"type": "string"},
    "label": {"type": "string"}, "name": {"type": "string"}, "role": {"type": "string"}, "text": {"type": "string"},
    "headline": {"type": "string"}, "stamp": {"type": "string"}, "fromPlace": {"type": "string"}, "toPlace": {"type": "string"},
    "left": {"type": "object", "properties": {"label": {"type": "string"}, "prop": {"type": "string", "enum": DRAW_PROPS}}},
    "right": {"type": "object", "properties": {"label": {"type": "string"}, "prop": {"type": "string", "enum": DRAW_PROPS}}},
    "win": {"type": "string", "enum": ["left", "right"]},
    "points": {"type": "array", "items": {"type": "object", "properties": {"label": {"type": "string"}, "sub": {"type": "string"}}}},
    "lines": {"type": "array", "items": {"type": "string"}}, "by": {"type": "string"}, "key": {"type": "string"}},
    "required": ["kind", "title"]}
GENERIC = ("big", "icon", "dots", "keys", "switch")


def _matte_scene(title, st, prev, imgs, prev_say="", story=None, notes=""):
    """One Matte scene for one sentence: Qwen picks the drawing that SHOWS the meaning; rules back it up."""
    idea = draw_idea(st["say"], prev_say, story)
    prompt = (
        "You design one scene of a short vertical story video about %s. The voice-over says:\n\"%s\"\n\n"
        "Show what this sentence MEANS with a small animated drawing. Pick ONE (avoid repeating the last kinds: %s):\n%s\n"
        "%s%s"
        "title = 2 to 5 words copied from the sentence, the strongest words. "
        "key = 1-2 exact words from the sentence where the main motion should land. Keep every label short (max 3 words)."
    ) % (title, st["say"], ", ".join(prev[-2:]) or "none", VISUAL_MENU % imgs,
         ("A good fit here: %s.\n" % json.dumps(idea)) if idea else "",
         ("The script's own visual ideas (use them if one matches this line): %s\n" % notes[:700]) if notes else "")
    try:
        r = llm.chat([{"role": "user", "content": prompt}], schema=SENTENCE_SCHEMA, temperature=0.3, timeout=300)
    except Exception:
        r = {"kind": (idea or {}).get("kind", "big"), "title": st["say"]}
    if isinstance(r.get("title"), str):
        r["title"] = [r["title"]]
    # the rules win when Qwen falls back to something generic, or repeats itself, or forgets the details
    k = r.get("kind")
    repeated = len(prev) >= 2 and prev[-1] == prev[-2] == k
    if idea and (k in GENERIC or k not in KINDS or repeated or (k == idea["kind"] and k in DRAW_KINDS)):
        merged = dict(idea)
        if k == idea["kind"]:
            merged.update({x: v for x, v in r.items() if v not in (None, "", [], {}) and x != "kind"})
        merged["title"] = r.get("title")
        if r.get("key"):
            merged["key"] = r["key"]
        r = merged
    if r.get("mark") == "none":
        r.pop("mark")
    return r


def _clean_draw(d, say, story):
    """Make a drawn scene safe: known props, short labels, required fields filled from the sentence."""
    kind = d["kind"]
    short = lambda x, n=3: " ".join(str(x or "").replace('"', "").split()[:n]) or None
    idea = draw_idea(say, "", story) or {}
    if kind == "prop":
        if d.get("prop") not in DRAW_PROPS:
            d["prop"] = prop_for(say) or idea.get("prop") or "star"
        if d.get("mark") not in ("cross", "check"):
            d.pop("mark", None)
    if kind == "crowd":
        d["label"] = short(d.get("label") or idea.get("label") or (story[0] if story else ""), 3)
        d["count"] = max(5, min(11, int(d.get("count") or 9))) if str(d.get("count") or "9").isdigit() else 9
        d["highlight"] = 2
    if kind == "versus":
        L, R = d.get("left") or {}, d.get("right") or {}
        if not (L.get("label") and R.get("label")):
            if idea.get("kind") == "versus":
                L, R, d["win"] = idea["left"], idea["right"], idea["win"]
            else:
                d["kind"] = "prop"
                return _clean_draw(d, say, story)
        for side in (L, R):
            side["label"] = short(side.get("label"), 3)
            side["prop"] = side.get("prop") if side.get("prop") in DRAW_PROPS else "person"
        d["left"], d["right"] = L, R
        d["win"] = d.get("win") if d.get("win") in ("left", "right") else "right"
    if kind == "timeline":
        pts = [p for p in (d.get("points") or []) if isinstance(p, dict) and p.get("label")][:3]
        if len(pts) < 2:
            pts = (idea.get("points") if idea.get("kind") == "timeline" else None) or [{"label": "Then"}, {"label": "Later"}]
        d["points"] = [{"label": short(p["label"], 2), **({"sub": short(p.get("sub"), 2)} if p.get("sub") else {})} for p in pts]
        d["label"] = short(d.get("label") or idea.get("label"), 4)
    if kind == "headline":
        d["headline"] = " ".join(str(d.get("headline") or idea.get("headline") or say).replace('"', "").split()[:8]).strip(" .,!?")
        d["stamp"] = short(d.get("stamp") or idea.get("stamp"), 1)
    if kind == "erase":
        d["text"] = short(d.get("text") or idea.get("text") or (story[0] if story else "Forgotten"), 3)
    if kind in ("spark", "rise"):
        d["label"] = short(d.get("label") or idea.get("label"), 3)
    if kind == "journey":
        d["prop"] = d.get("prop") if d.get("prop") in ("bus", "car", "train", "ship", "plane", "road") else (prop_for(say) if prop_for(say) in ("bus", "car", "train", "ship", "plane") else "car")
        d["fromPlace"], d["toPlace"] = short(d.get("fromPlace"), 2), short(d.get("toPlace"), 2)
    for f in [x for x, v in list(d.items()) if v in (None, "", [], {})]:
        d.pop(f)
    return d


def _img_list(images):
    return "\n".join("- %s: %s" % (i["src"], ((i.get("keywords") or [""])[0] + " — " + i["about"]).strip(" —")) for i in images) or "(none)"


def plan_local(title, tj, images, step):
    """Qwen plans one sentence at a time (small, focused questions work far better for a 4B model)."""
    sents = tj["sentences"]
    imgs = _img_list(images)
    scenes, prev = [], []
    for st in sents:
        i = st["i"]
        if i == len(sents) - 1:
            scenes.append({"s": i, "kind": "cta", "title": cta_title("matte"), "accent": cta_title("matte")[-1:]})
            break
        step("Planning scene %d of %d" % (i + 1, len(sents)))
        r = _matte_scene(title, st, prev, imgs, sents[i - 1]["say"] if i else "", CTX.get("story"), CTX.get("notes", ""))
        r["s"] = i
        scenes.append(r)
        prev.append(r.get("kind", "big"))
    return {"accent": ACCENTS[sum(map(ord, title)) % len(ACCENTS)], "scenes": scenes}


# ── video styles: one editor, a switch ──
STYLES = ("matte", "captions", "shapes")
STYLE_NAMES = {k: n for k, n, _, _ in store.VIDEO_STYLES}
STORY_LOOKS = ("stick", "clay", "board", "kinetic", "chat")  # core/story.py: drawn looks, no pictures needed
from . import formats  # noqa: E402  ready-made business and creator formats (core/formats.py)
FORMAT_LOOKS = tuple(formats.FORMATS)
FIXED_LOOKS = ("grit", "legend", "build", "toon", "saga", "anim") + STORY_LOOKS + FORMAT_LOOKS  # looks with their own scene sets
STYLE_KINDS = {"matte": KINDS, "captions": ["say", "punch", "image", "cta"],
               "shapes": ["duo", "solo", "together", "versus", "object", "text", "cta"]}
STYLE_DEFAULT_KIND = {"matte": "big", "captions": "say", "shapes": "solo"}
STYLE_ACCENTS = {"matte": ACCENTS, "captions": ["#FFD23F", "#3DDC97", "#FF4D6D", "#4CC9F0", "#FF9F1C"],
                 "shapes": ["#FF5D73", "#4D7CFE", "#2FBF9B", "#9B7BFF", "#FF9A3D"]}
CTA_TITLE = {"matte": ["Follow for", "more"], "captions": ["Follow for", "more"], "shapes": ["Follow for more"]}
MOODS = ["happy", "sad", "angry", "surprised", "calm", "love", "worried"]
ARMS = ["down", "open", "up", "wave", "crossed", "hug"]
CHAR_COLORS = ["blue", "coral", "yellow", "mint", "purple", "pink", "orange", "green", "grey"]
PROPS = ["heart", "cracked-heart"] + list(ICONS)
STYLE_WORDS = {"auto": "free", "free": "free", "freestyle": "free", "matte": "matte", "tactile": "matte", "classic": "matte",
               "caption": "captions", "captions": "captions", "bold": "captions", "bold captions": "captions", "text": "captions",
               "shape": "shapes", "shapes": "shapes", "playful": "shapes", "playful shapes": "shapes", "characters": "shapes", "cartoon": "shapes"}


def norm_style(x):
    x = re.sub(r"[^a-z ]", "", (x or "").lower()).strip()
    return STYLE_WORDS.get(x) or next((v for k, v in STYLE_WORDS.items() if k in x.split()), None)


LOOK_WORDS = [  # words in a request → a look (most specific first)
    ("stick", r"stick[\s-]?(?:figures?|man|men|people)|stickman"), ("chat", r"text[\s-]?messages?|texting|imessage|chat story|whatsapp chat"),
    ("board", r"white[\s-]?board|doodle"), ("kinetic", r"kinetic|typography|text animation"), ("clay", r"clay(?:mation)?|3d"),
    ("toon", r"comedy|stand[\s-]?up"), ("anim", r"cartoon|animated|animation"), ("saga", r"cinematic"), ("legend", r"documentary"),
    ("captions", r"bold captions?|captions"), ("shapes", r"playful shapes|shapes"), ("matte", r"clean motion"),
    ("grit", r"dark tech"), ("build", r"tech explainer"),
    ("promo", r"product promo|promo ad|product ad"), ("sale", r"sale|discount|offer"), ("beforeafter", r"before\s*(?:&|and)\s*after"),
    ("menu", r"menu|price list"), ("property", r"property|real estate|listing tour"), ("review", r"customer review|testimonial"),
    ("event", r"event|launch announcement"), ("hiring", r"hiring|job post"), ("top5", r"top\s*\d+|countdown|ranking"),
    ("howto", r"how[\s-]?to|step[\s-]by[\s-]step|tutorial"), ("versus", r"\bvs\b|versus|this vs that|comparison"),
    ("myth", r"myths?(?: vs| and| or)? facts?|myth"), ("podcast", r"podcast|audiogram"), ("roundup", r"roundup|news recap|weekly news"),
    ("appshow", r"app showcase|app demo|phone mockup"), ("datastory", r"data story|charts?|graphs?|infographic"),
    ("diagram", r"diagram|flow ?chart"), ("boldtype", r"bold statement|bold type"), ("particles", r"particles?"),
    ("liquid", r"liquid|blobs?"), ("terminal", r"terminal|code style|coding"), ("beat", r"beat visuali[sz]er|visuali[sz]er"),
    ("parallax", r"parallax"), ("newsflash", r"news flash|breaking news")]


def look_asked(text):
    """A look named in the request ('a whiteboard video about…', '… in stick figure style'), or None.
    Only the words before the topic count, or a look followed by 'style'/'look', so 'a video about 3D printing' stays put."""
    t = (text or "").lower()
    head = re.split(r"\b(?:about|on|explaining|that|where|showing)\b", t, 1)[0]
    for look, pat in LOOK_WORDS:
        if look in STYLE_NAMES and (re.search(r"\b(?:%s)\b" % pat, head) or
                                    re.search(r"\b(?:%s)\s*(?:style|look|video|animation)\b" % pat, t)):
            return look
    return None


def look_settings(b, look, custom=None):
    """The owner's settings for this look (Brands › video style › settings), on top of the look's own; a written
    direction's colours win."""
    saved = ((b or {}).get("style_settings") or {}).get(look) or {}
    out = formats.clean_settings(look, saved)
    if out.get("music") not in (None, "", "off") and not os.path.isfile(os.path.join(PROJECT, "public", "music", "%s.mp3" % out["music"])):
        out["music"] = "off"  # the bed is missing: no music rather than a failed render
    if custom and custom.get("direction"):
        out.update(direction_colours(custom["direction"]))
        if re.search(r"\bno music\b|\bwithout music\b", custom["direction"], re.I):
            out["music"] = "off"
    return out


def look_named(text):
    """Any look named anywhere in a written direction (directions describe the look, not a topic), or None."""
    t = (text or "").lower()
    for look, pat in LOOK_WORDS:
        if look in STYLE_NAMES and re.search(r"\b(?:%s)\b" % pat, t):
            return look
    return None


HEX = r"#[0-9a-fA-F]{6}\b"


def direction_colours(direction):
    """Colours written in a direction: 'background #101211', 'text #ffffff', 'accent #83A94B' (a lone colour = accent)."""
    t, out = direction or "", {}
    for key, pat in (("bg", r"(?:background|bg|backdrop)"), ("ink", r"(?:text|font|words?)\s*colou?r|text"),
                     ("accent", r"(?:accent|highlight|main colou?r|brand colou?r)")):
        m = re.search(pat + r"[^#\n]{0,24}(" + HEX + ")", t, re.I)
        if m:
            out[key] = m.group(1)
    if not out:
        m = re.search(HEX, t)
        if m:
            out["accent"] = m.group(0)
    return out


def requested_style(folder, given=None):
    """Run-sheet choice wins, then the brief's VIDEO STYLE, then style.txt in the folder, else the brand's look, else Free."""
    if norm_style(given):
        return norm_style(given)
    brief = next((os.path.join(folder, f) for f in os.listdir(folder) if f.lower() == "video brief.docx"), None)
    if brief:
        try:
            m = re.search(r"VIDEO STYLE\s*:?\s*\n+\s*\**\s*([A-Za-z ]+)", _read_script(brief), re.I)
            if m and norm_style(m.group(1).split()[0]):
                return norm_style(m.group(1).split()[0])
        except Exception:
            pass
    p = os.path.join(folder, "style.txt")
    if os.path.isfile(p):
        try:
            return norm_style(open(p, errors="ignore").read()) or "free"
        except OSError:
            pass
    b = brand_of_folder(folder)
    if store.video_style(b) and brief:
        return store.video_style(b)
    return "free"


STYLE_SCHEMA = {"type": "object", "properties": {"style": {"type": "string", "enum": list(STYLES)}, "reason": {"type": "string"}},
                "required": ["style"]}


def choose_style(title, script_text, sents, step):
    """Free mode: read the script and pick the look that fits it."""
    step("Free style: reading the script to pick a look")
    t = script_text.lower()
    guess = ("shapes" if re.search(r"\b(circle|circles|square|triangle|blob|character|characters|cartoon|shapes?)\b", t)
             else "captions" if re.search(r"\b(lol|meme|trump|biden|celebrity|celeb|hot take|crazy|insane|wild|rant)\b", t)
             else "matte")
    prompt = ("Pick the visual style for a short vertical video from its script.\n"
              "- matte: calm, premium motion graphics with photos, dates, numbers and icons. Best for true stories, history, facts.\n"
              "- captions: huge word-by-word captions with punch words, fast and loud. Best for commentary, comedy, opinions, news, hot takes.\n"
              "- shapes: cute flat cartoon characters (coloured circles with faces, arms, speech bubbles). Best for stories between "
              "characters, feelings, relationships, simple life lessons, or when the script describes characters or shapes.\n\n"
              "Title: %s\nSCRIPT:\n%s") % (title, script_text[:3500])
    try:
        r = llm.chat([{"role": "user", "content": prompt}], schema=STYLE_SCHEMA, temperature=0.2, timeout=300)
        st = r.get("style") if r.get("style") in STYLES else guess
    except Exception:
        st = guess
    if guess == "shapes" and st != "shapes" and re.search(r"\b(circle|circles|blob|cartoon)\b", t):
        st = "shapes"  # the script literally describes shape characters
    return st


CAPTION_SCHEMA = {"type": "object", "properties": {
    "kind": {"type": "string", "enum": ["say", "punch"]}, "kicker": {"type": "string"}, "punch": {"type": "string"},
    "image": {"type": "string"}}, "required": ["kind", "kicker"]}

CHAR_SCHEMA = {"type": "object", "properties": {
    "color": {"type": "string", "enum": CHAR_COLORS}, "mood": {"type": "string", "enum": MOODS},
    "arms": {"type": "string", "enum": ARMS}, "bubble": {"type": "string"}}}
SHAPE_SCHEMA = {"type": "object", "properties": {
    "kind": {"type": "string", "enum": [k for k in STYLE_KINDS["shapes"] if k != "cta"]}, "title": {"type": "string"},
    "left": CHAR_SCHEMA, "right": CHAR_SCHEMA, "prop": {"type": "string", "enum": PROPS}}, "required": ["kind", "title"]}


def _caption_scene(title, st, prev, imgs):
    prompt = ("You design one scene of a fast vertical video with big word-by-word captions. Topic: %s.\nThe voice-over says:\n\"%s\"\n\n"
              "kind: 'say' for a normal line (captions roll over a dark background or a photo), or 'punch' when this line is the "
              "punchline, the shock or the big reveal (one huge word flashes on a colour screen). Use punch rarely (last kinds: %s).\n"
              "kicker = a 1-3 word topic label taken from the sentence (e.g. 'THE PATENT').\n"
              "punch = for punch only: the 1-2 strongest words copied from the sentence.\n"
              "image = the path of a photo that fits this sentence, or empty:\n%s") % (title, st["say"], ", ".join(prev[-2:]) or "none", imgs)
    try:
        r = llm.chat([{"role": "user", "content": prompt}], schema=CAPTION_SCHEMA, temperature=0.3, timeout=300)
    except Exception:
        r = {"kind": "say", "kicker": ""}
    out = {"kind": r.get("kind") or "say", "title": [(r.get("punch") if r.get("kind") == "punch" else r.get("kicker")) or ""]}
    if r.get("image"):
        out["image"] = r["image"]
    return out


def _shape_scene(title, st, prev, note, cast):
    prompt = ("You design one scene of a cute flat cartoon video: coloured circle characters with faces, arms and speech bubbles. "
              "Topic: %s.\nThe voice-over says:\n\"%s\"\n%s\n"
              "Scene kinds (avoid repeating the last kinds: %s):\n"
              "- duo: two characters talk (left and right, each can have a bubble)\n- versus: two characters argue or compete\n"
              "- together: two characters make up, hug or team up (a heart joins between them)\n- solo: one character (left) reacts\n"
              "- object: one big prop is the point (prop), a small character reacts\n- text: a key line as a big title, one character cheers\n\n"
              "Characters: color, mood (%s), arms (%s), bubble = what they say, max 5 words. %s\n"
              "title = 2 to 5 words from the voice-over line. prop = an object if one matters (heart, cracked-heart or an icon name).")
    prompt = prompt % (title, st["say"], ("What the script shows here: " + note[:400]) if note else "",
                       ", ".join(prev[-2:]) or "none", ", ".join(MOODS), ", ".join(ARMS),
                       ("Keep the same colours for the same characters: %s." % cast) if cast else "")
    try:
        r = llm.chat([{"role": "user", "content": prompt}], schema=SHAPE_SCHEMA, temperature=0.4, timeout=300)
    except Exception:
        r = {"kind": "solo", "title": st["say"]}
    if isinstance(r.get("title"), str):
        r["title"] = [r["title"]]
    return r


YEAR_OR_NUMBER = re.compile(r"\b(1[5-9]\d\d|20\d\d|\d[\d,.]*\s*(%|percent|million|billion|thousand|dollars|people|years))\b", re.I)


NUMBER_WORDS = re.compile(r"\b(hundred|thousand|million|billion|nineteen|eighteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)\b", re.I)


def plan_styled(style, title, tj, images, step, notes=None, free=False):
    """Plan in one style; in Free mode, borrow a scene from another style where it clearly fits better."""
    sents = tj["sentences"]
    notes = notes or {}
    imgs = _img_list(images)
    scenes, prev = [], []
    for st in sents:
        i = st["i"]
        if i == len(sents) - 1 and (st.get("beat") == "cta" or __import__("core.rules", fromlist=["x"]).is_ending_sentence(st["say"], (CTX.get("brand") or {}).get("id"))):
            scenes.append({"s": i, "kind": "cta", "title": cta_title(style)})  # only a real ending line becomes the end card
            break
        step("Planning scene %d of %d (%s)" % (i + 1, len(sents), STYLE_NAMES[style]))
        words = len(st["say"].split())
        last_mixed = bool(scenes) and scenes[-1].get("style") not in (None, style)
        if style == "matte":
            if free and 0 < i and words <= 6 and not last_mixed and not YEAR_OR_NUMBER.search(st["say"]) and not NUMBER_WORDS.search(st["say"]):
                core = [w.strip(",.!?:;") for w in st["say"].split() if w.strip(",.!?:;").lower() not in STOP]
                r = {"kind": "punch", "title": [core[0] if core else st["say"]], "style": "captions"}
            else:
                r = _matte_scene(title, st, prev, imgs, sents[i - 1]["say"] if i else "", CTX.get("story"), CTX.get("notes", ""))
        elif style == "captions":
            if free and i > 0 and YEAR_OR_NUMBER.search(st["say"]) and not last_mixed:
                r = _matte_scene(title, st, prev, imgs, sents[i - 1]["say"] if i else "", CTX.get("story"), CTX.get("notes", ""))
                r["style"] = "matte"
            else:
                r = _caption_scene(title, st, prev, imgs)
        else:
            cast = ", ".join(sorted({"%s=%s" % (side, sc[side]["color"]) for sc in scenes for side in ("left", "right")
                                     if isinstance(sc.get(side), dict) and sc[side].get("color")}))
            r = _shape_scene(title, st, prev, notes.get(i, ""), cast)
        r["s"] = i
        scenes.append(r)
        prev.append(r.get("kind", STYLE_DEFAULT_KIND[style]))
    acc = STYLE_ACCENTS[style]
    return {"accent": acc[sum(map(ord, title)) % len(acc)], "scenes": scenes}


def _char(c, default_color):
    c = c if isinstance(c, dict) else {}
    out = {"color": c.get("color") if c.get("color") in CHAR_COLORS else default_color}
    if c.get("mood") in MOODS:
        out["mood"] = c["mood"]
    if c.get("arms") in ARMS:
        out["arms"] = c["arms"]
    b = re.sub(r"\s+", " ", str(c.get("bubble") or "")).strip().strip('"')
    words = b.split()
    if len(words) > 5:  # keep it short, and never end on a dangling little word
        words = words[:5]
        while len(words) > 1 and words[-1].lower().strip(",.!?") in STOP:
            words.pop()
    if words:
        out["bubble"] = " ".join(words)
    return out


def _clean_styled(d, st, say, img_ok, uses):
    """Make a captions / shapes scene safe to render."""
    kind = d["kind"]
    core = [x.strip(",.!?:;\"'") for x in say.split() if x.strip(",.!?:;\"'").lower() not in STOP]
    t = d.get("title") if isinstance(d.get("title"), list) else ([d["title"]] if d.get("title") else [])
    t = [x for x in (str(y).strip() for y in t) if x]
    spoken = say.lower()
    content = lambda txt: [x.strip(",.!?:;'\"").lower() for x in txt.split() if x.strip(",.!?:;'\"").lower() not in STOP]
    if st == "captions":
        if kind == "punch":
            w = " ".join(t)[:24].strip(",.!?:;\"'")
            if not content(w) or not all(x in spoken for x in content(w)):
                w = max(core, key=len) if core else (say.split() or ["WOW"])[0]
            d["title"] = [" ".join(w.split()[:2])]
        elif kind != "cta":
            k = " ".join(" ".join(t).split()[:3]).strip(",.!?:;\"'")
            if not k or not any(x in spoken for x in content(k)):
                k = " ".join(core[:2])
            k = k.strip(",.!?:;\"'")
            d["title"] = [k[:22]] if k else []
            src = d.get("image")
            if src in img_ok and uses.get(src, 0) < 2:
                d["kind"] = "image"
                uses[src] = uses.get(src, 0) + 1
                d["orientation"] = img_ok[src]["orientation"]
                d["grade"] = "mono" if img_ok[src]["mono"] else "matte"
            else:
                d.pop("image", None)
                d["kind"] = "say"
        for f in ("left", "right", "prop", "icon"):
            d.pop(f, None)
    else:
        d.pop("image", None)
        if kind != "cta":
            words = " ".join(t).split()
            if not words or not any(x in spoken for x in content(" ".join(words))):
                words = []
            if not words or len(words) > 5:  # too long: the whole short line, its first clause, else its strongest words
                clause = re.split(r"[,;:.!?]", say)[0].split()
                words = say.split() if len(say.split()) <= 6 else clause if 2 <= len(clause) <= 5 else core[:4]
            d["title"] = _wrap(" ".join(words).strip(",.!?:;"), 16, 3)
        d["left"] = _char(d.get("left"), "blue")
        if kind in ("duo", "versus", "together"):
            d["right"] = _char(d.get("right"), "coral" if d["left"]["color"] != "coral" else "blue")
        else:
            d.pop("right", None)
        if d.get("prop") not in PROPS:
            d.pop("prop", None)
    d.pop("accent", None)
    if d.get("title") and kind != "punch":
        d["accent"] = accent_for(d["title"])
    return d


def _filler(style, prev, title, text):
    """A scene to cover a long hold, in the episode's own style."""
    if style == "captions":
        return {"kind": "say", "title": [" ".join(title[0].split()[:2])] if title else []}
    if style == "shapes":
        if prev.get("kind") != "text":
            return {"kind": "text", "title": title, "left": {"color": (prev.get("left") or {}).get("color", "mint"), "mood": "happy", "arms": "up"}}
        return {"kind": "solo", "title": title, "left": {k: v for k, v in (prev.get("left") or {"color": "blue"}).items() if k != "bubble"}}
    idea = draw_idea(text, "", CTX.get("story"))
    if idea and idea["kind"] != prev.get("kind"):
        return _clean_draw(dict(idea, title=title, accent=accent_for(title)), text, CTX.get("story") or [])
    p = next((x for x in props_for(text) if not (prev.get("kind") == "prop" and prev.get("prop") == x)), None)
    if p:
        return {"kind": "prop", "prop": p, "title": title, "accent": accent_for(title),
                **({"mark": "cross"} if re.search(CROSS, text, re.I) else {})}
    return {"kind": "icon" if prev.get("kind") != "icon" else "big", "title": title, "accent": accent_for(title), "icon": icon_for(" ".join(title), text)}


def _wrap(text, width=18, max_lines=3):
    """Balanced line breaks: one line if it fits, otherwise the split with the shortest longest line."""
    words = str(text).split()
    if not words:
        return []
    if len(" ".join(words)) <= width:
        return [" ".join(words)]
    best = None
    for n in range(2, max_lines + 1):
        if n > len(words):
            break
        def splits(ws, k):
            if k == 1:
                yield [" ".join(ws)]
                return
            for i in range(1, len(ws) - k + 2):
                for rest in splits(ws[i:], k - 1):
                    yield [" ".join(ws[:i])] + rest
        for cand in splits(words, n):
            score = (max(len(l) for l in cand), n)
            if best is None or score < best[0]:
                best = (score, cand)
        if best and best[0][0] <= width:
            break
    return best[1]


STOP = set("the a an and or but of to in on at for with from by is was were are be been it its her his their they she he you your "
           "this that these those as so then than every time almost nobody day".split())
ICON_WORDS = [
    (r"patent|document|paper|law|letter|book|wrote|write", "file"), (r"money|cent|dollar|paid|rich|earn|royalt|price|cost", "dollar"),
    (r"world|global|everywhere|countr|internation", "globe"), (r"expire|year|time|decade|wait|later|years|clock", "clock"),
    (r"scoff|reject|refus|denied|no one|nobody|laugh|fail", "close"), (r"invent|idea|sketch|design|fix|built|create", "sparkles"),
    (r"city|street|home|town|place|born|from", "pin"), (r"car|drive|bus|train|streetcar|travel|road", "arrowRight"),
    (r"famous|hall of fame|award|honou?r|legend|star", "star"), (r"woman|man|person|name|she|he|people|driver", "user"),
    (r"lock|ban|prison|jail|arrest|blocked|closed", "lock"), (r"win|won|success|approved|yes", "check"),
    (r"science|power|electric|energy", "bolt"), (r"see|watch|vision|glass|look", "eye"), (r"love|heart|family", "heart"),
    (r"speak|said|voice|told|quote", "quote"), (r"danger|risk|warn|distract|accident", "warning"), (r"date|calendar|november|january|winter|summer", "calendar")]


def icon_for(*texts):
    for text in texts:  # the headline wins over the sentence
        t = (text or "").lower()
        for pat, ic in ICON_WORDS:
            if re.search(pat, t):
                return ic
    return "sparkles"


def accent_for(lines):
    words = [w.strip(",.!?:;'\"") for l in lines for w in l.split()]
    cand = [w for w in words if w.lower() not in STOP and len(w) >= 3]
    if not cand:
        return []
    nums = [w for w in cand if re.search(r"\d", w)]
    return [nums[0] if nums else max(cand, key=len)]


def _cut_frame(tj, s, w):
    st = tj["sentences"][s]
    sf, ef = round(st["start"] * FPS), round(st["end"] * FPS)
    if not w:
        return sf
    k = st["say"].find(w)
    return round(sf + (ef - sf) * k / max(1, len(st["say"]))) - 3


def _use_all_images(out, tj, images):
    """Every photo the user added appears at least once: unused ones replace evenly spaced text-only scenes."""
    used = {sc.get("image") for sc in out if sc.get("kind") == "image"}
    unused = [i for i in images if i["src"] not in used]
    if not unused:
        return out
    swappable = [k for k, sc in enumerate(out) if 0 < k < len(out) - 1 and sc.get("kind") in ("big", "icon", "dots", "person", "quote", "say")
                 and not sc.get("style")
                 and not (k > 0 and out[k - 1].get("kind") == "image")]
    if not swappable:
        return out
    sents = tj["sentences"]
    words = lambda t: {w for w in re.findall(r"[a-z]{4,}", (t or "").lower()) if w not in STOP}
    picks = []
    for img in unused:  # what Qwen saw in the photo vs. what each sentence says
        seen = words(img.get("about")) | words(" ".join(img.get("keywords") or []))
        free = [k for k in swappable if k not in picks]
        if not free:
            break
        score = lambda k: len(seen & words(sents[out[k]["s"]]["say"] + " " + " ".join(out[k].get("title") or [])))
        best = max(free, key=score)
        if score(best) == 0:  # nothing in common: spread it out instead
            best = free[min(len(free) - 1, len(picks) * max(1, len(free) // max(1, len(unused))))]
        picks.append(best)
    for k, img in zip(picks, unused):
        sc = out[k]
        sc.update({"kind": "image", "image": img["src"], "orientation": img["orientation"], "grade": "mono" if img["mono"] else "matte"})
    return out


def _anchor_images(out, tj, images):
    """Exact file-name keyword in the voice-over -> that image cuts in on that word."""
    sents = tj["sentences"]
    pinned = set()
    for img in images:
        hit = keyword_anchor(img.get("keywords") or [], sents)
        if not hit:
            continue
        s, word = hit
        w = None if (s == 0 and sents[0]["say"].lower().startswith(word.lower())) else word
        f = _cut_frame(tj, s, w)
        existing = [sc for sc in out if sc.get("image") == img["src"]]
        if any(abs(_cut_frame(tj, sc["s"], sc.get("w")) - f) <= 30 for sc in existing):
            pinned.update(id(sc) for sc in existing)
            continue
        tail = [x.strip(",.!?:;") for x in sents[s]["say"][sents[s]["say"].lower().find(word.lower()):].split()]
        title = _wrap(" ".join(([x for x in tail if x.lower() not in STOP] or tail)[:3]).capitalize())
        sc = existing[0] if existing else None
        if sc is None:
            sc = {"kind": "image", "image": img["src"], "orientation": img["orientation"], "grade": "mono" if img["mono"] else "matte"}
            out.append(sc)
        sc.update({"title": title, "accent": [word.split()[0]] if any(word.split()[0] in l for l in title) else accent_for(title)})
        sc.update({"s": s, "beat": sents[s]["beat"]})
        sc.pop("w", None)
        if w:
            sc["w"] = w
        pinned.add(id(sc))
    out.sort(key=lambda sc: _cut_frame(tj, sc["s"], sc.get("w")))
    kept = []
    for sc in out:  # keep cuts at least 0.8 s apart; a keyword-pinned image wins over a planned scene
        f = _cut_frame(tj, sc["s"], sc.get("w"))
        if kept and f - _cut_frame(tj, kept[-1]["s"], kept[-1].get("w")) < 24:
            if id(sc) in pinned and id(kept[-1]) not in pinned and len(kept) > 1:
                kept[-1] = sc
            continue
        kept.append(sc)
    if kept and kept[0].get("w"):  # the video must start at the first word
        kept[0]["s"] = 0
        kept[0].pop("w")
    return kept


def validate(raw, tj, images, style="matte"):
    """Make the plan safe to render: exact phrases, increasing cuts, valid kinds/icons/images, readable titles."""
    sents = tj["sentences"]
    N = len(sents)
    img_ok = {i["src"]: i for i in images}
    uses = {}
    out, last_frame = [], -999
    for sc in raw.get("scenes", []):
        sst = sc.get("style") if sc.get("style") in STYLES else style
        kind = sc.get("kind") if sc.get("kind") in STYLE_KINDS[sst] else STYLE_DEFAULT_KIND[sst]
        try:
            s = max(0, min(N - 1, int(sc.get("s", 0))))
        except (TypeError, ValueError):
            continue
        say = sents[s]["say"]
        fix = lambda p: (say[say.lower().find(p.lower()): say.lower().find(p.lower()) + len(p)] if p and p.lower() in say.lower() else None)
        w = fix((sc.get("w") or "").strip()) if not out == [] else None
        if out == []:
            s, w = 0, None
        frame = 0 if not out else _cut_frame(tj, s, w)
        if out and frame - last_frame < 24:          # shorter than 0.8 s: skip this cut
            continue
        d = {k: v for k, v in sc.items() if v not in (None, "", []) and k not in ("s", "w", "kind", "style")}
        d.update({"id": "s%d" % (len(out) + 1), "s": s, "beat": sents[s]["beat"], "kind": kind})
        if w:
            d["w"] = w
        if sst != style:
            d["style"] = sst  # a scene borrowed from another style (Free mode)
        if sst != "matte":
            kk = fix(d.pop("key", "") or "")
            if kk:
                d["key"] = kk
            out.append(_clean_styled(d, sst, say, img_ok, uses))
            last_frame = frame
            continue
        if d.get("key"):
            k = fix(d["key"])
            if k:
                d["key"] = k
            else:
                d.pop("key")
        if d.get("title"):
            t = d["title"] if isinstance(d["title"], list) else [d["title"]]
            words = [x.strip(",.!?:;'\"").lower() for x in " ".join(t).split()]
            content = [x for x in words if x and x not in STOP]
            spoken = say.lower()
            if kind != "cta" and content and sum(1 for x in content if x in spoken) / len(content) < 0.5:
                core = [x.strip(",.!?:;") for x in say.split() if x.strip(",.!?:;").lower() not in STOP][:4]
                t = [" ".join(core).capitalize()] if core else t  # invented headline: use the sentence's own words
            elif kind != "cta" and len(" ".join(t).split()) > 6:  # a whole sentence is not a headline: keep its strongest words
                clause = [x for x in re.split(r"[,;:.!?]", " ".join(t))[0].split()]
                core = [x.strip(",.!?:;\"") for x in " ".join(t).split() if x.strip(",.!?:;\"").lower() not in STOP and x.strip(",.!?:;\"").lower() not in ("but", "yet", "while")][:4]
                t = [" ".join(clause)] if 2 <= len(clause) <= 5 else [" ".join(core)]
            d["title"] = _wrap(" ".join(t))
            d["accent"] = [a for a in (d.get("accent") or []) if any(a in l for l in d["title"])][:2]
        if kind in ("icon", "person", "big") and d.get("icon") not in ICONS:
            d["icon"] = "user" if kind == "person" else icon_for(" ".join(d.get("title") or []), say)
        for f in ("fromIcon", "toIcon"):
            if f in d and d[f] not in ICONS:
                d[f] = "lock" if f == "fromIcon" else "check"
        if d.get("title") and not d.get("accent"):
            d["accent"] = accent_for(d["title"])
        if kind == "image":
            src = d.get("image")
            if src not in img_ok or uses.get(src, 0) >= 2:
                free = [i for i in images if uses.get(i["src"], 0) < 1] or [i for i in images if uses.get(i["src"], 0) < 2]
                if not free:
                    d["kind"] = "big"
                    d.pop("image", None)
                else:
                    src = free[0]["src"]
            if d["kind"] == "image":
                d["image"] = src
                uses[src] = uses.get(src, 0) + 1
                d["orientation"] = img_ok[src]["orientation"]
                d["grade"] = "mono" if img_ok[src]["mono"] else "matte"
        if kind in ("count", "date"):
            try:
                d["value"] = float(str(d.get("value")).replace(",", ""))
                if d["value"].is_integer():
                    d["value"] = int(d["value"])
            except (TypeError, ValueError):
                d["kind"] = "big"
            if d["kind"] == "count" and isinstance(d.get("value"), int) and 1000 <= d["value"] <= 2100:
                d["kind"] = "date"  # a year counts like a year (1920, not 1,920)
                d.setdefault("label", "YEAR")
                d.setdefault("from", d["value"] - 20)
            if d["kind"] == "count" and isinstance(d.get("value"), int) and d["value"] >= 100000 and not d.get("unit"):
                d.setdefault("from", d["value"] - 999)  # an ID like a patent number rolls in, not counted from zero
                d.setdefault("prefix", "No. ")
        if kind == "keys":
            d["word"] = re.sub(r"[^A-Za-z0-9]", "", d.get("word") or "")[:4] or "YES"
        for f in ("fromLabel", "toLabel"):
            if f in d and len(str(d[f])) > 7:  # too long for the switch track: show icons instead
                d.pop(f)
        if kind == "quote" and d.get("lines"):
            d["lines"] = _wrap(" ".join(d["lines"]), 22, 5)
        if kind == "person" and not d.get("name"):
            who = names_in(say) or (CTX.get("story") or [])[:1]
            if who:
                d["name"] = who[0]
            else:
                d["kind"] = kind = "prop"
                d["prop"] = prop_for(say) or "person"
        if kind in DRAW_KINDS:
            d = _clean_draw(d, say, CTX.get("story") or [])
        out.append(d)
        last_frame = frame
    if not out:
        raise RuntimeError("The scene plan came back empty.")
    out = _anchor_images(out, tj, images)
    out = _use_all_images(out, tj, images)
    # every sentence gets at least one cut, so nothing holds for long
    for i in range(1, N):
        f = _cut_frame(tj, i, None)
        if any(0 <= _cut_frame(tj, sc["s"], sc.get("w")) - f <= 45 for sc in out):
            continue
        prev = max((sc for sc in out if _cut_frame(tj, sc["s"], sc.get("w")) < f), key=lambda sc: _cut_frame(tj, sc["s"], sc.get("w")), default=None)
        nxt = min([_cut_frame(tj, sc["s"], sc.get("w")) for sc in out if _cut_frame(tj, sc["s"], sc.get("w")) > f] + [10 ** 9])
        if prev is None or f - _cut_frame(tj, prev["s"], prev.get("w")) < 45 or nxt - f < 30:
            continue
        say = sents[i]["say"]
        words = [w.strip(",.!?:;") for w in say.split()]
        core = [w for w in words if w.lower() not in STOP][:4] or words[:3]
        title = _wrap(" ".join(core).capitalize())
        sc = dict(_filler(style, prev, title, say), id="x%d" % i, s=i, beat=sents[i]["beat"])
        out.append(sc)
    out.sort(key=lambda sc: _cut_frame(tj, sc["s"], sc.get("w")))
    # split anything still longer than ~5.5 s at a clause inside its sentence
    end_frame = round(tj["duration"] * FPS)
    k = 0
    while k < len(out):
        a = _cut_frame(tj, out[k]["s"], out[k].get("w"))
        b = _cut_frame(tj, out[k + 1]["s"], out[k + 1].get("w")) if k + 1 < len(out) else end_frame
        if b - a > 165 and out[k]["kind"] != "cta":
            i = out[k]["s"]
            say = sents[i]["say"]
            best = None
            for m in re.finditer(r"[,:;]\s+(\w+(?:\s+\w+)?)", say):
                f = _cut_frame(tj, i, m.group(1))
                if a + 45 <= f <= b - 45 and (best is None or abs(f - (a + b) / 2) < abs(best[0] - (a + b) / 2)):
                    best = (f, m.group(1), say[m.start(1):])
            if best:
                clause = [w.strip(",.!?:;") for w in best[2].split()]
                core = [w for w in clause if w.lower() not in STOP][:4] or clause[:3]
                title = _wrap(" ".join(core).capitalize())
                out.insert(k + 1, dict(_filler(style, out[k], title, best[2]), id="", s=i, w=best[1], beat=sents[i]["beat"]))
                continue
        k += 1
    for k, sc in enumerate(out):
        sc["id"] = "s%d" % (k + 1)
    # always finish on the CTA (last sentence)
    if out[-1]["kind"] != "cta":
        cta = {"id": "s%d" % (len(out) + 1), "s": N - 1, "beat": sents[-1]["beat"], "kind": "cta", "title": cta_title(style),
               "accent": cta_title(style)[-1:] if style != "shapes" else []}
        if _cut_frame(tj, N - 1, None) - last_frame >= 24:
            out.append(cta)
        else:
            out[-1].update({k: v for k, v in cta.items() if k not in ("id", "s", "beat", "w")})
            out[-1]["kind"] = "cta"
            out[-1].pop("style", None)
            for f in ("image", "right", "prop"):
                out[-1].pop(f, None)
    accent = raw.get("accent") if raw.get("accent") in STYLE_ACCENTS[style] else STYLE_ACCENTS[style][0]
    return accent, out


MEDIA_EXT = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".svg", ".mp4", ".mov", ".webm", ".wav", ".mp3", ".m4a")


def preflight():
    """Before rendering, make sure every file the video asks for is really there, so one missing picture or
    sound can't stop the whole video. Missing pictures are left out (that scene uses its drawn look), a missing
    voice-over becomes silence of the same length. Returns what was fixed."""
    fixed = []
    ensure_engine_files()
    pub = os.path.join(PROJECT, "public")
    auto = os.path.join(PROJECT, "src", "videos", "auto")
    ep_path = os.path.join(auto, "episode.json")
    try:
        ep = json.load(open(ep_path))
    except Exception:
        return fixed

    def walk(o):
        if isinstance(o, dict):
            for k in list(o):
                v = o[k]
                if isinstance(v, str) and k != "voice" and v.lower().endswith(MEDIA_EXT) and "://" not in v \
                        and not os.path.isfile(os.path.join(pub, v.lstrip("/"))):
                    fixed.append(v)
                    del o[k]
                else:
                    walk(v)
        elif isinstance(o, list):
            for x in o:
                walk(x)
    walk(ep.get("scenes"))
    voice = ep.get("voice")
    if voice and not os.path.isfile(os.path.join(pub, "voice", voice)):
        try:
            dur = float(json.load(open(os.path.join(auto, "voice.timings.json"))).get("duration") or 30)
        except Exception:
            dur = 30.0
        os.makedirs(os.path.join(pub, "voice"), exist_ok=True)
        _silent_wav(os.path.join(pub, "voice", voice), dur + 1)
        fixed.append("voice/" + voice)
    if fixed:
        with open(ep_path, "w") as fh:
            json.dump(ep, fh, indent=1, ensure_ascii=False)
    return fixed


def _render_error(text):
    """The useful line from a failed render, in plain words (not the stack trace)."""
    m = re.search(r"downloading \S*?/public/(\S+?):", text)
    if m:
        return "the video needed a file that wasn't there (%s)" % m.group(1)
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("Error") or "Error:" in line:
            return re.sub(r"^\w*Error:\s*", "", line)[:240]
    return text[-300:].replace("\n", " ")


def render(slug, step, seconds=60, _retry=True):
    step("Rendering the video (this takes a few minutes)")
    missing = preflight()
    if missing:
        step("Left out %d missing file%s (%s) and carried on" % (len(missing), "" if len(missing) == 1 else "s",
                                                               ", ".join(os.path.basename(m) for m in missing[:3])))
    os.makedirs(os.path.join(PROJECT, "out", slug), exist_ok=True)
    raw = os.path.join(PROJECT, "out", slug, "raw.mp4")
    log = open(os.path.join(PROJECT, "out", slug, "render.log"), "w")
    cmd = ["npx", "remotion", "render", "src/index.ts", "AutoEpisode", raw, "--crf=18", "--concurrency=2"]
    if os.environ.get("GRIT_BROWSER"):  # only for testing on machines without Remotion's own browser
        cmd.append("--browser-executable=" + os.environ["GRIT_BROWSER"])
    p = subprocess.Popen(cmd,
                         cwd=PROJECT, env=_env(), stdout=log, stderr=subprocess.STDOUT)
    started, last = time.time(), 0
    while p.poll() is None:
        time.sleep(5)
        if time.time() - started > max(5400, seconds * 30):
            p.kill()
            raise RuntimeError("Render took over %d minutes and was stopped." % (max(5400, seconds * 30) // 60))
        if time.time() - last > 30:
            last = time.time()
            try:
                tail = open(log.name).read()[-300:]
                m = re.findall(r"Rendered (\d+)/(\d+)", tail)
                if m:
                    step("Rendering %d%%" % (100 * int(m[-1][0]) // int(m[-1][1])))
            except Exception:
                pass
    log.close()
    if p.returncode != 0 or not os.path.exists(raw):
        text = open(log.name).read()
        if _retry and "DownloadError" in text:  # a file went missing mid-way: fill the gaps and try once more
            return render(slug, step, seconds, _retry=False)
        raise RuntimeError("Render failed: " + _render_error(text) + ". Details are in " + log.name)
    return raw


def master(raw, final, step, seconds=60):
    step("Mastering sound and picture")
    ff = _which("ffmpeg") or "ffmpeg"
    _run([ff, "-loglevel", "error", "-y", "-i", raw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
          "-vf", "scale=in_range=pc:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
          "-profile:v", "high", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
          "-r", "30", "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", final], cwd=os.path.dirname(final), label="mastering",
         timeout=max(1800, int(seconds * 4)))


def review(final, duration, step):
    """Qwen looks at 6 frames and flags visual problems."""
    step("Checking the finished frames")
    ff = _which("ffmpeg") or "ffmpeg"
    notes = []
    for k in range(6):
        t = duration * (k + 0.5) / 6
        jpg = final + ".f%d.jpg" % k
        try:
            subprocess.run([ff, "-loglevel", "error", "-y", "-ss", "%.2f" % t, "-i", final, "-frames:v", "1", "-vf", "scale=540:-2", jpg],
                           env=_env(), check=True, capture_output=True, timeout=60)
            b64 = base64.b64encode(open(jpg, "rb").read()).decode()
            r = llm.chat([{"role": "user", "content": "This is a frame from a vertical social video. Is any text cut off at the edges, "
                           "overlapping other elements, or unreadable? Reply exactly OK if it looks fine, otherwise one short line "
                           "describing the problem.", "images": [b64]}], temperature=0, timeout=300).strip()
            if r and not r.upper().startswith("OK"):
                notes.append("%.0fs: %s" % (t, r.splitlines()[0][:140]))
        except Exception:
            pass
        finally:
            if os.path.exists(jpg):
                os.remove(jpg)
    return notes


def new_episode(script_path, title, brand=None):
    """Called when Odadjian finishes a video script: make the episode folder (in that brand's 00 Episodes) with the script inside."""
    b = brand_obj(brand) if brand else store.brand("legendopedia")
    home = episodes_dir(b) or EPISODES
    os.makedirs(home, exist_ok=True)
    base = time.strftime("%Y-%m-%d-") + slugify(re.split(r"[:—–|]", title)[0])
    folder, n = os.path.join(home, base), 2
    while os.path.exists(folder):
        folder, n = os.path.join(home, "%s-%d" % (base, n)), n + 1
    os.makedirs(folder)
    shutil.copy(script_path, os.path.join(folder, "script" + os.path.splitext(script_path)[1]))
    with open(os.path.join(folder, "ADD PHOTOS AND VOICE-OVER HERE.txt"), "w") as f:
        f.write("1. Drop the photos for this video into this folder (jpg/png).\n"
                "2. Optional: add your voice-over recording (m4a/mp3/wav), read from the VOICE-OVER part of the script.\n"
                "3. In GRIT: Office > Greenday > Run. The finished video appears here and in 05 Videos.\n"
                "4. The look comes from the brand (no settings needed).\n")
    return folder


# ───────────────────────── the whole job ─────────────────────────

def latest_finished_reel():
    """The newest reel that already has its video (the one you'd most likely want to fix)."""
    done = [r for r in reel_folders() if glob.glob(os.path.join(r, "*.mp4"))]
    done.sort(key=lambda r: max(os.path.getmtime(m) for m in glob.glob(os.path.join(r, "*.mp4"))), reverse=True)
    return done[0] if done else None


def edit_episode(text, step=None):
    """Fix a finished reel from a plain request. The reel is named in the request (part of its folder name) or it's the
    newest one; e.g. 'Bugatti: replace the image at 2.39 with punch'."""
    from . import editor, scenes as designer
    step = step or (lambda s: None)
    reels = reel_folders()
    low = text.lower()
    named = [r for r in reels if len(re.sub(r"^\d+\s*-\s*", "", os.path.basename(r))) > 3
             and re.sub(r"^\d+\s*-\s*", "", os.path.basename(r)).lower() in low]
    if not named:  # a few words of the title are enough ("the bugatti one")
        words = set(re.findall(r"[a-z]{4,}", low)) - {"replace", "image", "picture", "photo", "with", "change", "titled",
                                                      "named", "called", "remove", "scene", "title", "text", "video", "reel"}
        scored = sorted(((len(words & set(re.findall(r"[a-z]{4,}", os.path.basename(r).lower()))), r) for r in reels),
                        reverse=True)
        named = [r for n, r in scored if n and glob.glob(os.path.join(r, "*.mp4"))][:1]
    folder = named[0] if named else latest_finished_reel()
    if not folder:
        raise RuntimeError("No finished reel to edit yet.")
    CTX["brand"] = brand_of_folder(folder) or store.brand("legendopedia")
    ensure_project(step)
    if not editor.has_package(folder):  # made before Greenday kept edit notes: fine if it's still the engine's last render
        try:
            last = json.load(open(os.path.join(PROJECT, "src", "videos", "auto", "episode.json")))
            if os.path.exists(os.path.join(folder, "%s.mp4" % last.get("slug"))):
                editor.save_package(PROJECT, folder, last["slug"])
        except Exception:
            pass
    return editor.edit(PROJECT, _env(), folder, text, step, prep_images, render, master, designer.scene_frames)


def chapter_starts(chapters, sents):
    """[(sentence index, title, n)] for the chapters' first words found in the voice-over."""
    norm = lambda x: re.sub(r"[^a-z0-9 ]", "", (x or "").lower().replace("’", "'"))
    out, after = [], 0
    for n, (title, first) in enumerate(chapters, 1):
        want = " ".join(norm(first).split()[:5])
        for i in range(after, len(sents)):
            if want and norm(sents[i].get("say")).startswith(want[: max(8, len(want) - 2)]):
                out.append((i, title, n))
                after = i + 1
                break
    return out


def apply_chapters(scenes, chapters, vstyle):
    """The first scene of each chapter becomes a chapter card ('CHAPTER 2' + its title) in the brand's look."""
    for si, title, n in chapters:
        sc = next((x for x in scenes if x["s"] == si and not x.get("w")), None)
        if not sc:
            continue
        words, lines = title.split(), [""]
        for w in words:
            if len(lines[-1] + " " + w) > 18 and lines[-1]:
                lines.append(w)
            else:
                lines[-1] = (lines[-1] + " " + w).strip()
        lines = lines[:3]
        if vstyle == "legend":
            sc["legend"] = {"layout": "title", "lines": lines, "accent": [lines[-1]], "label": "CHAPTER %d" % n}
        elif vstyle == "build":
            sc["build"] = {"layout": "hook", "tone": "dark", "t": (sc.get("build") or {}).get("t", 0), "lines": lines,
                           "accent": [lines[-1]], "label": "CHAPTER %d" % n}
        else:
            sc["grit"] = {"layout": "hook", "lines": lines[:2], "accent": [lines[-1]] if len(lines) > 1 else [], "label": "CHAPTER %d" % n}
        sc["chapter"] = n


def youtube_extras(folder, final, chapters, tj, step):
    """For a video the owner sized himself: YouTube chapter timestamps and a thumbnail frame next to the video."""
    out = []
    sents = tj.get("sentences") or []
    if chapters and sents:
        stamp = lambda t: ("%d:%02d:%02d" % (t // 3600, t % 3600 // 60, t % 60)) if t >= 3600 else "%d:%02d" % (t // 60, t % 60)
        rows = ["0:00 Intro"] if chapters[0][0] > 0 else []
        for si, title, n in chapters:
            t = 0 if not rows and n == 1 else int(float(sents[si].get("start", 0)))
            rows.append("%s %s" % (stamp(t), title))
        if rows:
            rows[0] = "0:00" + rows[0][rows[0].index(" "):]
        with open(os.path.join(folder, "YouTube chapters.txt"), "w", encoding="utf-8") as f:
            f.write("\n".join(rows) + "\n")
        cap = os.path.join(folder, ".greenday", "captions.md")
        if os.path.exists(cap):
            with open(cap, "a", encoding="utf-8") as f:
                f.write("\n\n## CHAPTERS (timestamps)\n" + "\n".join(rows) + "\n")
        out.append("📑 YouTube chapters with timestamps: YouTube chapters.txt (%d chapters)." % len(rows))
    ff = _which("ffmpeg") or "ffmpeg"
    thumb = os.path.join(folder, "Thumbnail.jpg")
    try:
        _run([ff, "-loglevel", "error", "-y", "-ss", "1.2", "-i", final, "-frames:v", "1", "-q:v", "2", thumb],
             cwd=folder, label="thumbnail", timeout=120)
        out.append("🖼 Thumbnail frame saved (Thumbnail.jpg); the THUMBNAIL TEXT idea is in Caption & titles.")
    except Exception:
        pass
    return out


def make_episode(folder="", step=None, style=None, brand=None, own=False, request=""):
    from core import license
    license.guard("video")
    step = step or (lambda s: None)
    if folder and not os.path.isabs(folder):
        found = [r for r in reel_folders() if r.rstrip("/").endswith(folder.strip("/")) or folder.lower() in os.path.basename(r).lower()]
        found += [x for x in [find_folder(folder)] if x]  # any folder named in the request, wherever it is in GRIT Studio
        found += [os.path.join(d, folder) for _, d in all_episode_dirs() + [(None, OLD_EPISODES)]
                  if d and os.path.isdir(os.path.join(d, folder))]
        folder = found[0] if found else ""
    folder = folder if folder and os.path.isdir(folder) else latest_episode()
    if not folder:
        raise RuntimeError("No reel waiting for a video. Reels are made by the team's daily round (GRIT Studio › brand › date).")
    b = CTX["brand"] = (store.brand(brand) if brand else None) or brand_of_folder(folder) or store.brand("legendopedia")
    run_look = style if style in STYLE_NAMES or str(style or "").startswith("custom:") else ""  # a look picked for this video
    run_look = run_look or look_asked(request) or ""  # or one named in the request ("a whiteboard video about…")
    LOOK = store.video_style({"video_style": run_look}) if run_look else store.video_style(b)
    from . import rules
    rules.set_scope((b or {}).get("id"), rules.scope()[1] or "editor")  # this video follows its brand's rules
    direction = store.style_direction(run_look or b or "")
    asked_text = request or ""  # what was asked for this video (the direction is how, not what)
    if direction:  # the owner's own written direction: followed exactly, the usual brand rules step aside
        rules.set_scope(None, "editor")
        request = (direction + "\n\n" + (request or "")).strip()
        step("Following your video direction")
    step("Episode: %s%s" % (os.path.basename(folder), (" (%s)" % b["name"]) if b else ""))
    ensure_project(step)
    audio, images, scripts = gather(folder)
    if audio and not scripts:  # only the owner's voice-over: listen to it and write its script + picture list
        voice_only(folder, audio[0], b, step, pictures=not own)
        audio, images, scripts = gather(folder)
    used_studio = False
    if not scripts and len(asked_text.split()) >= 25:  # no script in the folder: the owner's brief is the script
        brief_path = os.path.join(folder, "Script (from your brief).txt")
        with open(brief_path, "w", encoding="utf-8") as fh:
            fh.write(asked_text.strip() + "\n")
        step("No script in the folder, so I'm using your brief as the script")
        scripts = [brief_path]
    if not scripts:
        s = newest_studio_script(b)
        if not s:
            raise RuntimeError("No script in the folder. Add a .txt, .md or .docx with what should be said, write the script "
                               "in the brief, or use Open and tell the editor what to do.")
        shutil.copy(s, folder)
        scripts, used_studio = [os.path.join(folder, os.path.basename(s))], True
    script_text = "\n".join(_read_script(p) for p in scripts)
    from . import images as image_maker
    if own:
        step("Using only the pictures in the folder (no internet search): %d" % len(images))
    elif LOOK not in ("build", "toon", "anim") + STORY_LOOKS + tuple(x for x in FORMAT_LOOKS if not formats.wants_pictures(x)) \
            and image_maker.prompts_path(folder) and \
            any(not image_maker.have(folder, r[0]) for r in sum(image_maker.read_prompts(folder), [])):
        try:  # pictures still missing: find them as free stock photos (real people from Wikimedia Commons)
            look = requested_style(folder, style)
            rep = image_maker.make_missing(folder, look if look in ("matte", "captions", "shapes") else "free", step,
                                           (b or {}).get("id", ""))
            if rep:
                step(rep)
            audio, images, scripts = gather(folder)
            scripts = [p for p in scripts if os.path.basename(p).lower() != "image prompts.txt"]
        except Exception as e:
            step("Couldn't make the pictures (%s); carrying on without them" % str(e)[:80])

    fmt = image_maker.folder_fmt(folder)  # {} for a normal reel; size/length/chapters for one the owner asked for
    asked = tools.size_asked(request)  # a size named in this request wins, for every style
    if asked and asked != (fmt.get("aspect") or "9:16"):
        fmt = dict(fmt, aspect=asked, long=asked == "16:9")
    wide, long = fmt.get("aspect") == "16:9", bool(fmt.get("long"))
    if fmt:
        step("Format: %s" % tools.fmt_label(fmt))
    title, sents, notes = narration(script_text, bool(audio), step)
    title = title or os.path.basename(folder.rstrip("/")) or "Video"
    if DATE_DIR.match(os.path.basename(os.path.dirname(folder.rstrip("/")))):  # a reel: its folder name is its title
        title = re.sub(r"^\d+\s*-\s*", "", os.path.basename(folder.rstrip("/"))) or title
    CTX["story"] = story_names(sents)
    CTX["notes"] = visual_notes(script_text)
    own_look = store.custom_style(run_look or (b or {}).get("video_style"))
    if own_look and own_look.get("notes"):  # the owner's own words about their look
        CTX["notes"] = (CTX["notes"] + " | The owner's look: " + own_look["notes"]).strip(" |")
    if direction:  # every scene is planned to the owner's direction, word for word
        CTX["notes"] = "THE OWNER'S VIDEO DIRECTION (follow it exactly; it overrides every other rule): " + direction[:3000]
    slug = slugify(os.path.basename(folder.rstrip("/")).split("-", 3)[-1] if re.match(r"\d{4}-\d{2}-\d{2}-", os.path.basename(folder)) else title)
    stories_path = os.path.join(PROJECT, "scripts", "%s.stories.json" % slug)
    toon_set, toon_lines = None, []
    if LOOK == "toon":  # the cast's dialogue: one voice per character
        from . import toon
        if audio:  # the owner's own recording: only the speakers are needed
            toon_set, toon_lines = toon.parse(sents, script_text)
            toon_lines = [dict(x, emo="neutral", gesture="palms", laugh=False) for x in toon_lines]
        else:
            toon_set, toon_lines = toon.cast_lines(sents, script_text, step)
        sents = toon_lines
    anim_info, anim_lines = None, []
    if LOOK == "anim":  # the animated cartoon: cast the script's characters, each with its own voice
        from . import anim
        anim_info, anim_lines = anim.prepare(sents, script_text, step, brand_voice(b))
        sents = anim_lines
    story_info = {}
    if LOOK in STORY_LOOKS:  # stick figures, clay 3D, whiteboard, kinetic type, text messages: drawn, no pictures needed
        story_info, sents = story.prepare(sents, LOOK, brand_voice(b))
    tone = BRAND_TONE.get(store.style_key(b))
    if tone and not audio:  # the brand's narrator: pace and depth
        sents = [dict(x, **{k: v for k, v in tone.items() if k not in x}) for x in sents]
    json.dump({slug: {"title": title, "sentences": sents}}, open(stories_path, "w"), indent=1, ensure_ascii=False)

    tj, checks = make_voice(slug, audio[0] if audio else None, stories_path, step, brand_voice(b))
    imgs = prep_images(images, step)
    briefed = image_brief(folder)
    for im in imgs:  # the owner's image brief: what each picture is and when it belongs
        stem = os.path.splitext(os.path.basename(im["src"]))[0].lower()
        desc = briefed.get(stem) or next((v for k, v in briefed.items() if _norm_name(k) == _norm_name(stem)
                                          or len(_norm_name(k)) > 6 and (_norm_name(k) in _norm_name(stem) or _norm_name(stem) in _norm_name(k))), "")
        if desc:
            im["about"] = desc + (" (" + im["about"] + ")" if im.get("about") else "")
    if briefed:
        step("Image brief: %d pictures described" % len(briefed))
    # the look belongs to the brand (no style files or switches): grittech = the website's matte, DCC = bold captions,
    # Legendopedia = matte documentary; anything else = matte
    want = LOOK or "matte"
    if want == "free":  # Auto: the script decides between Clean motion, Bold captions and Playful shapes
        want = choose_style(title, script_text, sents, step)
    free = False
    from . import reference
    ref = reference.study(folder, request, step)
    if ref and not wide:  # his reference picture: Greenday designs every scene in its language (the brand look steps aside)
        want, free = "matte", True  # free mode: each scene designed for its line, in the reference's language
        step("Designing the scenes in your reference's style")
    vstyle = want
    track = []
    logo = brand_logo(b)
    from . import legend as _legend, saga as _saga
    _legend.EMBLEM = _saga.EMBLEM = logo or "legend/emblem.jpg"  # the brand's logo closes the gold styles (none = no emblem)
    step("Style: %s" % STYLE_NAMES[vstyle])
    if vstyle == "shapes" and imgs:
        step("Playful shapes is all cartoon, so the photos aren't used in this one")
    vimgs = [] if vstyle == "shapes" else imgs
    use_gemini = store.settings().get("video_planner") == "gemini" and gemini.has_key()
    try:
        accent, scenes, raw, track, vimgs = _plan_look(vstyle, free, title, tj, vimgs, step, long, use_gemini, toon_lines, toon_set,
                                                      anim_lines, anim_info, story_info, notes, fmt)
    except Exception as e:  # the plan must never stop the video: Kinetic type needs nothing but the words
        if vstyle == "kinetic":
            raise
        step("The %s plan didn't work (%s); making it in Kinetic Type so you still get your video" % (STYLE_NAMES.get(vstyle, vstyle), str(e)[:80]))
        vstyle, vimgs, track = "kinetic", [], []
        accent, scenes = story.plan(tj, story_info or {}, "kinetic", PROJECT, step)
        raw = None
    if vstyle not in FIXED_LOOKS:
        accent, scenes = validate(raw, tj, vimgs, vstyle)
    llm.unload()  # free Qwen's memory before the render
    chapters = chapter_starts(fmt.get("chapters") or [], tj.get("sentences") or [])
    if chapters and vstyle in ("grit", "legend", "build"):
        apply_chapters(scenes, chapters, vstyle)
    scenes = calm_scenes(scenes, tj, step)
    auto = os.path.join(PROJECT, "src", "videos", "auto")
    from . import scenes as scene_designer
    look = reference.look(ref, scene_designer.look_for((b or {}).get("id"), accent))
    custom = store.custom_style(run_look or (b or {}).get("video_style"))
    if custom and not ref:  # the owner's own look: their colours and font on top of the preset
        cols = direction_colours(custom.get("direction")) if custom.get("direction") else custom
        look.update({k: cols[k] for k in ("bg", "ink", "accent", "font") if cols.get(k)})
        if cols.get("accent"):
            accent = cols["accent"]
    gen_images = [{"name": os.path.splitext(os.path.basename(i["src"]))[0].lower(), "src": i["src"]} for i in vimgs]
    json.dump({"slug": slug, "title": title, "voice": "%s.wav" % slug, "accent": accent, "style": vstyle, "scenes": scenes,
               "look": {k: look[k] for k in ("bg", "ink", "sub", "accent", "font")}, "images": gen_images,
               "brand": (b or {}).get("name", ""), "url": (b or {}).get("website", ""), "logo": logo, "width": SIZES.get(fmt.get("aspect") or "9:16", (1080, 1920))[0], "height": SIZES.get(fmt.get("aspect") or "9:16", (1080, 1920))[1],
               "track": track if vstyle == "build" else [],
               "toon": {"set": toon_set, "cast": list(dict.fromkeys(x["who"] for x in toon_lines)),
                        "laugh": os.path.isfile(os.path.join(PROJECT, "public", "toon", "laugh.wav"))} if vstyle == "toon" else None,
               "anim": anim_info if vstyle == "anim" else None,
               "story": {"look": vstyle, "title": title, "people": story_info.get("people") or [], "me": story_info.get("me") or ""}
               if vstyle in STORY_LOOKS else None,
               "fmt": {"look": vstyle, "title": title, "g": CTX.get("fmt_g") or {}, "set": look_settings(b, vstyle, custom),
                       "env": formats.envelope(os.path.join(PROJECT, "public", "voice", "%s.wav" % slug))}
               if vstyle in FORMAT_LOOKS else None},
              open(os.path.join(auto, "episode.json"), "w"), indent=1, ensure_ascii=False)
    shutil.copy(os.path.join(PROJECT, "out", slug, "voice.timings.json"), os.path.join(auto, "voice.timings.json"))
    designed = []
    try:  # Greenday designs each scene from the style library (drawn scenes stay as the safety net)
        if vstyle in FIXED_LOOKS:  # these looks are fixed by their own scene sets: nothing to design
            raise RuntimeError("brand look")
        ensure_style_library(step)
        designed, design_notes = scene_designer.design(PROJECT, _env(), slug, title, script_text, scenes, tj, gen_images, look,
                                                       (b or {}).get("name", "GRIT"), step, os.path.join(folder, ".greenday"))
        for line in design_notes:
            step(line)
    except Exception as e:
        scene_designer.reset(PROJECT, slug)
        if vstyle not in FIXED_LOOKS:
            step("Scene design skipped (%s); using the drawn scenes" % str(e)[:100])

    raw = render(slug, step, tj.get("duration", 60))
    final = os.path.join(folder, "%s.mp4" % slug)
    master(raw, final, step, tj.get("duration", 60))
    extras = []
    if fmt:
        try:
            extras = youtube_extras(folder, final, chapters, tj, step)
        except Exception as e:
            step("Couldn't make the chapters/thumbnail (%s)" % str(e)[:60])
    try:  # keep what's needed to fix this reel later ("replace the image at 0:12 with punch")
        from . import editor
        editor.save_package(PROJECT, folder, slug)
    except Exception as e:
        step("Couldn't keep the edit notes (%s)" % str(e)[:60])
    notes = review(final, tj["duration"], step)

    # paperwork next to the video
    notes_dir = os.path.join(folder, ".greenday")  # Greenday's own notes stay out of sight
    os.makedirs(notes_dir, exist_ok=True)
    with open(os.path.join(notes_dir, "script.md"), "w") as f:
        f.write("# %s\n\n" % title + "\n".join("%d. [%s] %s" % (i, s["beat"], s["say"]) for i, s in enumerate(sents)))
    with open(os.path.join(notes_dir, "storyboard.md"), "w") as f:
        f.write("# Storyboard: %s\n\nStyle %s · accent %s · %d scenes · %.0f s\n\n" % (title, STYLE_NAMES[vstyle], accent, len(scenes), tj["duration"]))
        for sc in scenes:
            f.write("- **%s** (%s) s%d%s: %s\n" % (sc["id"], ("%s/%s" % (sc["style"], sc["kind"])) if sc.get("style") else sc["kind"], sc["s"], (" @ '%s'" % sc["w"]) if sc.get("w") else "",
                                                 " / ".join(sc.get("title") or [sc.get("name") or sc.get("label") or ""])))
    out_dir = None if DATE_DIR.match(os.path.basename(os.path.dirname(folder.rstrip("/")))) else videos_dir(b)  # a reel: its own folder
    if out_dir and os.path.isdir(store.STUDIO_DIR):
        os.makedirs(out_dir, exist_ok=True)
        shutil.copy(final, os.path.join(out_dir, os.path.basename(final)))

    report = ["🎬 **%s** is ready: %s, %d scenes%s." % (title, ("%d:%02d minutes" % divmod(int(tj["duration"]), 60)) if tj["duration"] >= 90
                                                      else "%.0f seconds" % tj["duration"], len(scenes),
                                                      (", %s" % {"16:9": "horizontal 16:9", "1:1": "square 1:1", "4:5": "portrait 4:5"}.get(
                                                          fmt.get("aspect"), "vertical 9:16")) if fmt else ""),
              "Saved in %s%s." % (folder, (" and GRIT Studio › %s › 05 Videos" % b["folder"]) if out_dir and os.path.isdir(store.STUDIO_DIR) else ""),
              "Voice: %s." % ("your voice-over, timed to the script" if audio else ("free AI voices, one per cast member" if vstyle in ("toon", "anim") else "free AI voice (%s); add your own recording to replace it" % (brand_voice(b) or VOICE))),
              "Style: %s%s." % (STYLE_NAMES[vstyle], " (Free mode picked it from the script; mixed scenes: %d)" % sum(1 for x in scenes if x.get("style")) if free else ""),
              ("Images: none used (Playful shapes is all cartoon)." if vstyle == "shapes" and imgs else "Images: %d used." % len(imgs)) if imgs else ("Images: none (this brand is all product mockups and motion graphics)." if vstyle == "build" else
                  "Images: none (the cartoon cast acts it out)." if vstyle in ("toon", "anim") else
                  "Images: none needed (%s is drawn: figures, icons and type)." % STYLE_NAMES[vstyle] if vstyle in STORY_LOOKS else "No images in the folder, so it's all motion graphics. Add photos for a stronger video.")]
    if used_studio:
        report.append("Script: none in the folder, so I used the newest %s script from GRIT Studio." % brand_name())
    if checks:
        report.append("⚠️ Voice timing to double-check: " + "; ".join(checks[:3]))
    report.append(("👀 Frame check flagged: " + " | ".join(notes)) if notes else "👀 Frame check: no visual problems spotted.")
    report += extras
    report.append("Facts: check names, dates and numbers on screen before posting.")
    return "\n".join(report)


def _plan_look(vstyle, free, title, tj, vimgs, step, long, use_gemini, toon_lines, toon_set, anim_lines, anim_info, story_info, notes, fmt):
    """The look's own scene plan. Returns (accent, scenes, raw, track, vimgs); raw is set for the looks validate() finishes."""
    accent, scenes, raw, track = None, None, None, []
    if vstyle in STORY_LOOKS:
        from . import story
        vimgs = []  # drawn: icons, figures and type
        accent, scenes = story.plan(tj, story_info, vstyle, PROJECT, step)
    elif vstyle in FORMAT_LOOKS:  # ready-made designs: the model only fills in the words
        vimgs = vimgs if formats.wants_pictures(vstyle) else []
        accent, scenes, CTX["fmt_g"] = formats.plan(tj, vstyle, PROJECT, step, vimgs, title)
    elif vstyle == "grit":
        from . import grit
        accent, scenes = grit.plan(title, tj, vimgs, PROJECT, _env(), step, 3.2 if long else None)
    elif vstyle == "build":
        from . import build
        vimgs = []  # the builder community is explained with software visuals and logos, never stock photos
        accent, scenes, track = build.plan(title, tj, vimgs, PROJECT, _env(), step, 6.5)
    elif vstyle == "toon":
        from . import toon
        vimgs = []  # the cartoon cast acts everything out: no photos
        accent, scenes = toon.plan(tj, toon_lines, toon_set)
    elif vstyle == "anim":
        from . import anim
        vimgs = []  # everything is drawn: the cast, the places and the props
        accent, scenes = anim.plan(tj, anim_lines, anim_info or {"cast": []}, step)
    elif vstyle == "saga":
        from . import saga
        accent, scenes = saga.plan(title, tj, vimgs, PROJECT, step,
                                   chapter_starts(fmt.get("chapters") or [], tj.get("sentences") or []))
    elif vstyle == "legend":
        from . import legend
        accent, scenes = legend.plan(title, tj, vimgs, PROJECT, _env(), step, 3.2 if long else None)
    elif vstyle == "matte" and not free:
        raw = plan(title, tj, vimgs, step) if use_gemini else plan_local(title, tj, vimgs, step)
    else:
        raw = plan_styled(vstyle, title, tj, vimgs, step, notes, free)
    return accent, scenes, raw, track, vimgs
