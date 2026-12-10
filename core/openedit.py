"""Greenday's OPEN style: any plain-English video job, no preset rules.

the owner says what he wants ("open folder X, take video Y, cut its background and put it on Z like a talking head").
Greenday looks at the files, writes a short Python script with the fx toolkit (or raw ffmpeg), runs it, reads any error
and fixes his script (a few tries), then saves the result into the folder. No script, voice-over or length rules: only
what the owner asked, in the brand look he picked (if any).
"""
import json
import os
import re
import subprocess
import sys
import time

from . import gemini, groq, llm, store, tools, zedit

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = (".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mp3", ".wav", ".m4a", ".aac", ".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif")

# brand looks for text on screen (macOS fonts; fx falls back to Arial)
LOOKS = {
    "legendopedia": {"font": "/System/Library/Fonts/Supplemental/Georgia Bold.ttf", "text": "#E9C46A", "box": "black@0.6",
                     "colors": ["#000000", "#C9A24A", "#7A1424", "#3B1E54"], "feel": "royal black and gold, cinematic, epic"},
    "grittech": {"font": "/System/Library/Fonts/Supplemental/Arial Bold.ttf", "text": "white", "box": "0x111111@0.7",
                 "colors": ["#0B0B0B", "#FFFFFF", "#3DDC84"], "feel": "matte black, white, subtle green; clean and premium"},
    "buildai": {"font": "/System/Library/Fonts/Menlo.ttc", "text": "#E6EDE7", "box": "0x0E120F@0.8",
                "colors": ["#0E120F", "#78977F", "#A2B5A4"], "feel": "dark developer look, muted green"},
    "dcc": {"font": "/System/Library/Fonts/Supplemental/Arial Black.ttf", "text": "#FFD23F", "box": "0x1B1820@0.8",
            "colors": ["#FFD23F", "#E5484D", "#1B1820"], "feel": "bright cartoon comedy, bold outlines"},
}

PROMPT = """You are Greenday, the owner's video editor. the owner gave you a job in his own words. Do EXACTLY what he asked: there
are no house rules, no script or voice-over rules, no length rules. If something is unclear, make the most sensible
choice and say so in a print().

Write ONE Python script that does the job. It runs inside his folder. Use the fx toolkit (preferred) or raw ffmpeg via
fx.ff(...). Every fx function returns the path of a new file; nothing in his folder is changed until fx.save().

fx toolkit (from core import fx):
- fx.viral_reel(instructions) → HIS VIRAL TALKING-HEAD REEL: his cut-out bottom-middle on a white stage, pauses cut,
  the folder's recordings/pictures/clips as animated cards above him, captions, matching icons, modern tech sounds, no
  music. Use it whenever he wants his talking head with motion graphics, cards or a white background; pass his words.
- fx.solid(color="white", seconds=5, w=1080, h=1920) → a plain colour background video
- fx.loop(video, seconds) → repeat a video to that length
- fx.sfx("ting"|"ting_double"|"whoosh"|"whoosh_big"|"click"|"impact") → a modern tech sound effect file
- fx.path(name) → full path of a file in the folder by (part of) its name
- fx.probe(p) → {"duration", "w", "h", "audio"}
- fx.trim(video, start=0, end=None)
- fx.fit(video, w=1080, h=1920, mode="cover"|"contain"|"blur")   (1080x1920 vertical, 1920x1080 horizontal)
- fx.image_clip(image, seconds=4, w=1080, h=1920, zoom=True)
- fx.concat([videos], w=None, h=None)
- fx.add_audio(video, audio, volume=1.0, keep_original=True, original_volume=1.0)
- fx.speed(video, factor)
- fx.cutout(video, subject="person"|"object") → the subject only, background removed (a transparent .mov).
  subject="person" for people / talking heads (about real time x3); "object" for a laptop, phone, product, car or
  anything else (slower). Put a cut-out on a picture: fx.overlay(fx.image_clip(wall, seconds=duration), cut, pos="center", scale=0.8)
- fx.overlay(base, top, pos="bottom"|"bottom-left"|"bottom-right"|"center"|"top"|..., scale=0.5, start=0, end=None,
             x=None, y=None, audio="base"|"top"|"both", shadow=True)   (scale = width as a share of the base width)
- fx.text(video, words, start=0, end=None, pos="top"|"center"|"bottom", size=72, color=None, box=True)
- fx.fade(video, fade_in=0.5, fade_out=0.8)
- fx.brand_motion(audio_or_video, brand="buildai"|"grittech"|"legendopedia"|"dcc", script=None, size=None) → the brand's own animated
  video (its motion graphics, layouts, captions and look; Claude | Codex | Antigravity | Grok Build = "buildai") built
  around that voice, with the voice untouched and exactly the same length. Use it whenever he asks for a brand's style,
  motion graphics or animations behind/around him. Slow (it renders). size: "16:9", "9:16", "1:1" or "4:5"; the size he
  asks for is passed on automatically. script: ONLY the words actually spoken (never titles, durations or headings).
- fx.captions(video, audio=None, langs=("en",), pos="middle"|"top"|"bottom", size=64) → burns exact, word-for-word
  captions timed to the voice, phrase by phrase. Use for any captions request.
NEVER: "pipe:0" or any input you didn't create; "-vf" before "-i"; invented caption text (use fx.captions); noise as
sound effects (use fx.sfx). Prefer fx functions over raw fx.ff.
Typical talking head on a brand animation: bg = fx.brand_motion(talk, brand); head = fx.cutout(talk);
out = fx.overlay(bg, head, pos="bottom", scale=0.9, audio="base")  (keep the full length: never trim unless asked).
- fx.ff(*ffmpeg_args)    (anything else ffmpeg can do; no "ffmpeg" at the start; always write to a new file
                          in fx.WORK, e.g. os.path.join(fx.WORK, "x.mp4"))
- fx.log("what you are doing")    (the owner sees it live)
- fx.save(video, "Name.mp4") → copies the final video into his folder. Call it exactly once at the end.

BRAND LOOK: %s

THE FILES IN THE FOLDER:
%s

THE OWNER'S JOB:
%s

Reply with ONLY the Python code in one ```python block."""


def _files(folder):
    out = []
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if f.startswith(".") or not os.path.isfile(p) or not f.lower().endswith(MEDIA):
            continue
        try:
            i = zedit.probe(p)
            out.append("- %s  (%s%s%s)" % (f, "%.1fs, " % i["duration"] if i["duration"] > 0.2 else "",
                                           "%dx%d" % (i["w"], i["h"]) if i["w"] else "sound",
                                           ", has sound" if i["audio"] and i["w"] else ""))
        except Exception:
            out.append("- %s" % f)
    notes = [f for f in os.listdir(folder) if f.lower().endswith((".txt", ".md", ".docx", ".pages")) and not f.startswith(".")]
    if notes:
        out.append("(notes in the folder: %s)" % ", ".join(notes))
    return "\n".join(out) or "(no media files)"


def _write(prompt):
    """Code from the strongest free model available: Gemini, then Groq's big model, then Qwen on the Mac."""
    if gemini.has_key():
        try:
            return gemini.generate(prompt, 0.2)
        except Exception:
            pass
    if groq.has_key():
        try:
            return groq.chat([{"role": "user", "content": prompt}], 0.2, "high", timeout=240)
        except Exception:
            pass
    return llm.chat([{"role": "user", "content": prompt}], temperature=0.2, timeout=900)


def _code(raw):
    m = re.search(r"```(?:python)?\s*\n(.*?)```", raw or "", re.S)
    return (m.group(1) if m else raw or "").strip()


def wants(text):
    return bool(re.search(r"\bopen\s+(style|mode|edit)\b|\bno\s+rules\b|\bstyle\s*:\s*open\b", text or "", re.I))


def run(folder, ask, brand_id, step):
    """Do the owner's plain-English edit in that folder; returns the saved video's path."""
    folder = folder.rstrip("/")
    look = dict(LOOKS.get(brand_id or "", {}))
    b = store.brand(brand_id) if brand_id else None
    if b:
        look["name"] = b["name"]
    look_txt = ("%s: %s. Use its colours %s for any text, titles or backgrounds you add." %
                (b["name"], look.get("feel", ""), ", ".join(look.get("colors", []))) if b else
                "none chosen: keep any added text simple and clean")
    work = os.path.join(folder, ".greenday", "open")
    os.makedirs(work, exist_ok=True)
    files = _files(folder)
    if zedit.wants(ask) or (re.search(r"white (background|stage|bg)", ask, re.I) and re.search(r"talking|speaker|head|\bme\b", ask, re.I)):
        step("This is your viral talking-head edit: using that editor, with your instructions")  # far better than a one-off script
        return zedit.run(ask, step, folder)
    step("OPEN style: doing exactly what you asked in %s" % os.path.basename(folder).strip())
    ask = re.sub(r"(?im)^\s*(style|brand|images)\s*:.*$", "", ask).strip()
    from . import reference
    prompt = PROMPT % (look_txt, files, ask) + reference.note(reference.study(folder, ask, step))
    env = dict(zedit._v()._env(), FX_FOLDER=folder, FX_WORK=work, FX_BRAND=json.dumps(look), FX_SIZE=tools.size_asked(ask) or "",
               PYTHONPATH=ROOT + os.pathsep + os.environ.get("PYTHONPATH", ""), PYTHONUNBUFFERED="1")
    err, code = "", ""
    for attempt in range(1, 5):
        step("Planning the edit" if attempt == 1 else "Fixing my edit (try %d)" % attempt)
        raw = _write(prompt if not err else prompt + "\n\nYOUR LAST SCRIPT:\n```python\n%s\n```\nIT FAILED WITH:\n%s\n\n"
                     "Fix it. Reply with the whole corrected script only." % (code, err[-2500:]))
        code = _code(raw)
        if "fx" not in code and "ffmpeg" not in code:
            err = "The reply had no script."
            continue
        path = os.path.join(work, "edit_%d.py" % attempt)
        open(path, "w", encoding="utf-8").write("import os, sys\nsys.path.insert(0, %r)\n" % ROOT + code + "\n")
        p = subprocess.Popen([sys.executable, path], cwd=folder, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                             text=True)
        lines, saved = [], None
        for line in p.stdout:
            line = line.rstrip()
            lines.append(line)
            if line.startswith("STEP: "):
                step(line[6:][:140])
            elif line.startswith("SAVED: "):
                saved = line[7:]
            elif line and not line.startswith(" ") and len(lines) < 400 and not line.startswith("Traceback"):
                step(line[:140])
        p.wait()
        if p.returncode == 0 and saved and os.path.exists(saved):
            step("Saved: %s" % os.path.basename(saved))
            return saved
        err = "\n".join(lines[-60:]) or "The script ended without calling fx.save()."
    raise RuntimeError("I couldn't finish that edit after 4 tries. Last problem: %s" % err[-500:])
