"""Greenday's "the owner viral edit": turns the owner's own talking-head video (plus any screen recordings, pictures, clips or
final outputs) into a 9:16 keynote-style reel, fully on the Mac.

Drop the files in GRIT Studio › My Edits › <any folder> (or a video straight into My Edits) and ask Greenday:
"edit my video" (optionally naming the folder). Steps:
  1. jump cuts: silences out (never cutting the last word), voice cleaned up
  2. background removal (Robust Video Matting, runs on the Mac's CPU; cached)
  3. what is said (its English meaning): Gemini listens to the audio; Groq Whisper as the backup
  4. the plan: per sentence, a caption + gradient keyword + icon tiles, or the screen recording / picture / clips he
     refers to, step pills for tutorials, and the final reveal of the output
  5. Remotion renders the white stage + content + sounds; GRIT lays his cut-out over it (bottom-middle, soft shadows)
  6. loudness master → "<name> - edited.mp4" in the same folder, plus the edit plan and captions
"""
import base64
import glob
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

from . import gemini, groq, llm, store

FPS = 30
W, H = 1080, 1920
EDITS_DIR = os.path.join(store.STUDIO_DIR, "My Edits")
VIDEO_EXT = (".mp4", ".mov", ".m4v", ".mkv", ".webm")
IMAGE_EXT = (".jpg", ".jpeg", ".png", ".webp")
RVM_URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"
GLYPHS = ("check close plus minus arrowRight arrowLeft arrowUp arrowDown chevronRight play pause search link copy code terminal "
          "lock unlock star heart bolt globe chat user mail bell sliders home download upload image video mic speaker chart "
          "trendUp dollar calendar clock shield warning info sparkles chip folder file eye pin bag bank phone pulse quote menu "
          "flag display").split()
GRADIENTS = ["blue", "green", "orange", "purple", "pink", "dark"]
REF = {"brief": None}  # the design reference studied for this edit (core/reference.py)
SPEAKER = {"crop": (330 / 1920, 1630 / 1920), "scale": 0.70, "punch": 1.07, "height": None}  # height: share of the frame he asked for


# ───────────── helpers ─────────────

def _v():
    from . import video
    return video


def _ff():
    return _v()._which("ffmpeg") or "ffmpeg"


def _run(cmd, label, timeout=3600):
    p = subprocess.run(cmd, env=_v()._env(), capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError("%s failed: %s" % (label, (p.stderr or p.stdout)[-400:]))
    return p


def _need(*mods):
    """Install Python packages on first use (numpy, OpenCV, onnxruntime)."""
    missing = []
    for mod, pkg in mods:
        try:
            __import__(mod)
        except ImportError:
            missing.append(pkg)
    if missing:
        from . import runtime
        if runtime.ms_store():  # the Store version ships its packages and installs none
            raise RuntimeError(runtime.STORE_NOTE)
        user = [] if (os.environ.get("PIP_TARGET") or sys.prefix != getattr(sys, "base_prefix", sys.prefix)) else ["--user"]  # GRIT runs in its own venv
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet"] + user + missing, check=False, timeout=1800)


def probe(path):
    """duration (s), width, height, has_audio — from ffmpeg's banner (ffprobe isn't always installed)."""
    p = subprocess.run([_ff(), "-hide_banner", "-i", path], env=_v()._env(), capture_output=True, text=True)
    err = p.stderr
    d = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    dur = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)) if d else 0.0
    m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", err)
    w, h = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    rot = re.search(r"rotat(?:e|ion)\s*[:=]\s*(-?\d+)", err)
    if rot and abs(int(rot.group(1))) in (90, 270):
        w, h = h, w
    return {"duration": dur, "w": w, "h": h, "audio": "Audio:" in err, "alpha": bool(re.search(r"alpha_mode\s*:\s*1", err, re.I))}


def _fixed(v, folder):
    """A video with no length in its header (AuraCut / browser WebM): copied once into .greenday/fixed so it has one."""
    if v["duration"] > 0:
        return v
    d = os.path.join(folder, ".greenday", "fixed")
    os.makedirs(d, exist_ok=True)
    out = os.path.join(d, os.path.splitext(v["name"])[0] + ".mkv")
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(v["path"]):
        _run([_ff(), "-loglevel", "error", "-y", "-i", v["path"], "-c", "copy", out], "reading %s" % v["name"])
    return dict(v, **{k: x for k, x in probe(out).items() if k != "alpha"}, path=out)


# ───────────── which folder, which files ─────────────

def find_job(text="", folder=None):
    if folder and os.path.isdir(folder):  # a folder chosen elsewhere (OPEN, a brand folder, a named folder)
        return folder.rstrip("/")
    os.makedirs(EDITS_DIR, exist_ok=True)
    for f in os.listdir(EDITS_DIR):  # a video dropped straight into My Edits gets its own folder
        p = os.path.join(EDITS_DIR, f)
        if os.path.isfile(p) and f.lower().endswith(VIDEO_EXT) and not f.startswith("."):
            d = os.path.join(EDITS_DIR, os.path.splitext(f)[0])
            os.makedirs(d, exist_ok=True)
            shutil.move(p, os.path.join(d, f))
    folders = [os.path.join(EDITS_DIR, d) for d in os.listdir(EDITS_DIR)
               if os.path.isdir(os.path.join(EDITS_DIR, d)) and not d.startswith(".")]
    low = (text or "").lower()
    named = [d for d in folders if os.path.basename(d).lower() in low and len(os.path.basename(d)) > 2]
    if named:
        return named[0]
    anywhere = _v().find_folder(text) if text else None  # a folder he names anywhere in GRIT Studio
    if anywhere:
        return anywhere
    todo = [d for d in folders if not glob.glob(os.path.join(d, "* - edited.mp4"))
            and any(f.lower().endswith(VIDEO_EXT) for f in os.listdir(d))]
    todo.sort(key=os.path.getmtime, reverse=True)
    if todo:
        return todo[0]
    done = [d for d in folders if glob.glob(os.path.join(d, "* - edited.mp4"))]
    if done:  # nothing new: a fix to the latest edit
        return max(done, key=lambda d: max(os.path.getmtime(m) for m in glob.glob(os.path.join(d, "* - edited.mp4"))))
    raise RuntimeError("Nothing to edit. Put your video in GRIT Studio › My Edits (its own folder, with any screen "
                       "recordings, pictures or clips), then ask again.")


def classify(folder):
    """The talking-head video, screen recordings, clips/outputs and pictures in the folder."""
    vids, imgs = [], []
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if f.startswith(".") or not os.path.isfile(p) or f.endswith(" - edited.mp4"):
            continue
        if f.lower().endswith(VIDEO_EXT):
            if is_reference(f):  # a reference video is for the style, never shown
                continue
            v = dict(probe(p), path=p, name=f)
            if not v["w"] or os.path.getsize(p) < 10000:  # a broken or empty file (e.g. left by a failed edit)
                continue
            vids.append(_fixed(v, folder))
        elif f.lower().endswith(IMAGE_EXT) and not is_reference(f):
            imgs.append({"path": p, "name": f})
    if not vids:
        raise RuntimeError("No video in %s." % os.path.basename(folder))
    tagged = lambda v, words: any(w in v["name"].lower() for w in words)
    heads = [v for v in vids if tagged(v, ("me", "talk", "face", "head", "main", "selfie", "camera", "cam"))
             and not tagged(v, ("screen", "record"))]
    portrait = [v for v in vids if v["h"] > v["w"] and v["audio"]]
    head = (heads or sorted(portrait, key=lambda v: -v["duration"]) or sorted(vids, key=lambda v: -v["duration"]))[0]
    others = [v for v in vids if v is not head]
    screens = [v for v in others if tagged(v, ("screen", "record", "rec", "capture", "tutorial")) or v["w"] > v["h"]]
    finals = [v for v in others if v not in screens and tagged(v, ("final", "output", "result", "reveal"))]
    clips = [v for v in others if v not in screens and v not in finals]
    return {"head": head, "screens": screens, "clips": clips, "finals": finals, "images": imgs}


# ───────────── 1. jump cuts ─────────────

def silences(path, dur):
    p = subprocess.run([_ff(), "-hide_banner", "-i", path, "-vn", "-af", "silencedetect=n=-35dB:d=0.45", "-f", "null", "-"],
                       env=_v()._env(), capture_output=True, text=True)
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", p.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", p.stderr)]
    sil = []
    for i, s in enumerate(starts):
        sil.append((max(0.0, s), ends[i] if i < len(ends) else dur))
    return sil


def keep_segments(sil, dur):
    """Speech between silences: [silence_end - 0.10, next silence_start + 0.12], frame-quantised."""
    edges, t = [], 0.0
    for s, e in sil:
        if s > t:
            edges.append((t, s))
        t = e
    if t < dur:
        edges.append((t, dur))
    segs = []
    for a, b in edges:
        a, b = max(0.0, a - 0.10), min(dur, b + 0.12)
        if b - a < 0.25:
            continue
        a, b = round(a * FPS) / FPS, round(b * FPS) / FPS
        if segs and a <= segs[-1][1] + 1.0 / FPS:
            segs[-1] = (segs[-1][0], b)
        else:
            segs.append((a, b))
    return segs or [(0.0, dur)]


def is_reference(name):
    """A picture named reference… / ref… / style… / inspiration… is a design reference, not content."""
    from . import reference
    return reference.is_reference(name)


def cut_video(head, segs, work, step):
    """One CFR 1080x1920 video of the kept speech + the cleaned-up voice (cached while the source doesn't change)."""
    cut, voice, sig = os.path.join(work, "cut.mp4"), os.path.join(work, "voice.wav"), os.path.join(work, "cut.json")
    stamp = {"src": head["path"], "mtime": os.path.getmtime(head["path"]), "segs": segs, "alpha": bool(head.get("alpha"))}
    try:
        if json.load(open(sig)) == json.loads(json.dumps(stamp)) and os.path.exists(cut) and os.path.exists(voice):
            return cut, voice
    except Exception:
        pass
    step("Cutting out the pauses (%d pieces)" % len(segs))
    parts, vf, af = [], [], []
    for i, (a, b) in enumerate(segs):
        vf.append("[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,fps=%d,scale=%d:%d:force_original_aspect_ratio=increase,"
                  "crop=%d:%d,setsar=1[v%d]" % (a, b, FPS, W, H, W, H, i))
        af.append("[0:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st=%.3f:d=0.008[a%d]"
                  % (a, b, max(0, b - a - 0.008), i))
        parts.append("[v%d][a%d]" % (i, i))
    graph = ";".join(vf + af) + ";" + "".join(parts) + "concat=n=%d:v=1:a=1[v][a];[a]highpass=f=80,lowpass=f=14000," \
        "acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=4[ac]" % len(segs)
    if head.get("alpha"):  # its own cut-out (AuraCut etc.): the same cuts on its transparency, no matting needed
        graph += ";" + ";".join("[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,fps=%d,format=yuva420p,alphaextract,"
                                "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1[m%d]" % (a, b, FPS, W, H, W, H, i)
                                for i, (a, b) in enumerate(segs))
        graph += ";" + "".join("[m%d]" % i for i in range(len(segs))) + "concat=n=%d:v=1:a=0[mm]" % len(segs)
    gfile = os.path.join(work, "cut.graph")
    open(gfile, "w").write(graph)
    cut = os.path.join(work, "cut.mp4")
    dec = ["-c:v", "libvpx-vp9"] if head.get("alpha") and "vp9" in _codec(head["path"]) else []  # the decoder that keeps VP9 transparency
    extra = ["-map", "[mm]", "-c:v", "ffv1", "-pix_fmt", "gray", os.path.join(work, "alpha_src.mkv")] if head.get("alpha") else []
    _run([_ff(), "-loglevel", "error", "-y"] + dec + ["-i", head["path"], "-filter_complex_script", gfile, "-map", "[v]", "-map", "[ac]",
          "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000",
          "-ac", "2", os.path.join(work, "cut.mkv")] + extra, "cutting")
    os.replace(os.path.join(work, "cut.mkv"), cut)
    voice = os.path.join(work, "voice.wav")
    _run([_ff(), "-loglevel", "error", "-y", "-i", cut, "-vn", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", voice], "voice")
    json.dump(stamp, open(sig, "w"))
    return cut, voice


def _codec(path):
    p = subprocess.run([_ff(), "-hide_banner", "-i", path], env=_v()._env(), capture_output=True, text=True)
    m = re.search(r"Video:\s*(\w+)", p.stderr)
    return m.group(1).lower() if m else ""


# ───────────── 2. background removal ─────────────

def alpha_matte(cut, work, step):
    """Robust Video Matting → a grey alpha video (cached next to the cut)."""
    out = os.path.join(work, "alpha.mkv")
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(cut):
        return out
    _need(("numpy", "numpy"), ("cv2", "opencv-python-headless"), ("onnxruntime", "onnxruntime"))
    import numpy as np
    import onnxruntime as ort
    model = os.path.join(store.DATA_DIR, "models", "rvm_mobilenetv3_fp32.onnx")
    if not os.path.exists(model):
        step("Downloading the background-removal model (15 MB, once)")
        os.makedirs(os.path.dirname(model), exist_ok=True)
        req = urllib.request.Request(RVM_URL, headers={"User-Agent": "GRIT-Assistant"})
        open(model + ".part", "wb").write(urllib.request.urlopen(req, timeout=600).read())
        os.replace(model + ".part", model)
    sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
    iw, ih = 720, 1280  # matte at 720p, scaled up for the composite (sharp enough, ~2x faster)
    reader = subprocess.Popen([_ff(), "-loglevel", "error", "-i", cut, "-vf", "scale=%d:%d" % (iw, ih), "-f", "rawvideo",
                               "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, env=_v()._env())
    writer = subprocess.Popen([_ff(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "%dx%d" % (iw, ih),
                               "-r", str(FPS), "-i", "-", "-c:v", "ffv1", out + ".part.mkv"], stdin=subprocess.PIPE,
                              env=_v()._env())
    rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
    ratio = np.array([0.4], np.float32)
    total = max(1, int(probe(cut)["duration"] * FPS))
    n, t0 = 0, time.time()
    while True:
        buf = reader.stdout.read(iw * ih * 3)
        if len(buf) < iw * ih * 3:
            break
        src = np.frombuffer(buf, np.uint8).reshape(ih, iw, 3).astype(np.float32).transpose(2, 0, 1)[None] / 255.0
        fgr, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3],
                                         "downsample_ratio": ratio})
        writer.stdin.write((np.clip(pha[0, 0], 0, 1) * 255).astype(np.uint8).tobytes())
        n += 1
        if n % 60 == 0:
            el = time.time() - t0
            step("Removing the background %d%% (about %d min left)" % (100 * n // total, max(0, (total - n) * el / n / 60)))
    writer.stdin.close()
    writer.wait()
    reader.wait()
    os.replace(out + ".part.mkv", out)
    return out


# ───────────── 3. what he says ─────────────

def _mp3(voice, work):
    p = os.path.join(work, "listen.mp3")
    _run([_ff(), "-loglevel", "error", "-y", "-i", voice, "-ac", "1", "-ar", "16000", "-b:a", "32k", p], "audio for listening")
    return p


def understand(voice, segs_cut, media, work, step):
    """Per speech piece: the English meaning + what goes on screen. Gemini listens; Groq Whisper
    translates as the backup; otherwise ask the owner for the English lines."""
    listen = _mp3(voice, work)
    pieces = "\n".join("%d: %.2f-%.2f s" % (i, a, b) for i, (a, b) in enumerate(segs_cut))
    menu = describe_media(media)
    rules = (
        "You are editing the owner's talking-head reel. The screen shows ENGLISH words and icons only. For every speech piece decide what appears in the top "
        "half (he is always at the bottom):\n"
        "Style: a modern tech explainer. Make every sentence VISUAL with something real and useful:\n"
        "- \"caption\": a short English caption (max 6 words) + one keyword (1-2 words, shown huge in a gradient) + 0-3 "
        "tiles. A tile is either {\"logo\": \"<product/company name>\", \"label\"} — use logos whenever he names an app, "
        "tool, platform or company (ChatGPT, Claude, Gemini, YouTube, TikTok, Canva, CapCut, Notion, Google, Apple ...) — "
        "or {\"glyph\", \"label\", \"gradient\"} for abstract ideas.\n"
        "- \"photo\": a real photo found online, when he talks about a person, place, device, event or object, or a "
        "trend that is best shown as a picture. Give \"show\" (what the photo must show, one concrete line), \"search\" "
        "(3 short stock-photo searches, 2-4 plain words each) or \"person\" (full name of a real, named person), plus a "
        "short \"caption\" and \"keyword\" shown above it.\n"
        "Mix them: about a third photos, logos wherever a product is named, captions for the rest; never the same kind "
        "more than three pieces in a row.\n"
        "- \"screen\": the screen recording he is walking through (name it; give \"start\" = second in the recording where "
        "this part begins, if you can tell). Tutorials: add \"step\" (\"STEP 1\") + \"stepLabel\" (2-3 words).\n"
        "- \"image\": a picture he refers to. \"tiles\": the clips/videos he points to (\"check these videos\").\n"
        "- \"final\": the finished output, at the very end only, when the tutorial ends on it.\n"
        "Keep a piece on the same screen recording across consecutive pieces while he keeps explaining it.\n"
        "glyph must be one of: %s. gradient one of: %s.\n"
        "MEDIA IN THE FOLDER:\n%s\n\nSPEECH PIECES (seconds in the audio):\n%s\n\n"
        "Return JSON {\"title\": \"short English title\", \"pieces\": [{\"i\": n, \"english\": \"what he says, in English\", "
        "\"type\": \"caption|photo|screen|image|tiles|final\", \"caption\": \"\", \"keyword\": \"\", \"gradient\": \"\", "
        "\"icons\": [], \"show\": \"\", \"search\": [], \"person\": \"\", \"media\": \"file name or [names] for tiles\", "
        "\"start\": 0, \"step\": \"\", \"stepLabel\": \"\"}]}"
        % (" ".join(GLYPHS), ", ".join(GRADIENTS), menu, pieces))
    from . import reference
    rules += reference.note(REF["brief"])  # his reference picture: its layout, elements and feel shape the choices
    why = []  # the real reasons, shown if everything fails
    if not gemini.get_key():
        why.append("Gemini: no key found in the Mac's Keychain (Settings › Gemini, paste the key and Save again)")
    else:
        audio = [("audio/mp3", base64.b64encode(open(listen, "rb").read()).decode())]
        for lite in (False, True):  # Flash first; Flash-Lite when Flash is busy or its free daily limit is used up
            step("Listening to what you say (Gemini%s)" % (" Flash-Lite" if lite else ""))
            try:
                raw = gemini.generate(rules + "\n\nThe audio of the speech is attached.", 0.3, json_mode=True, images=audio, lite=lite)
                return _parse_plan(raw)
            except Exception as e:
                why.append("Gemini%s: %s" % (" Lite" if lite else "", str(e)[:160]))
                step("Gemini couldn't listen (%s)" % str(e)[:120])
    if not groq.has_key():
        why.append("Groq: no key")
    if groq.has_key():
        step("Translating what you say (Groq Whisper)")
        try:
            segs = groq.translate_audio(listen)
            text = "\n".join("%.2f-%.2f: %s" % (s["start"], s["end"], s["text"]) for s in segs)
            raw = gemini.generate(rules + "\n\nWHAT HE SAYS (English translation with times):\n" + text, 0.3, json_mode=True) \
                if gemini.has_key() else groq.generate(rules + "\n\nWHAT HE SAYS:\n" + text, 0.3, json_mode=True)
            return _parse_plan(raw)
        except Exception as e:
            why.append("Groq: %s" % str(e)[:160])
            step("Groq couldn't translate (%s)" % str(e)[:120])
    raise RuntimeError("I couldn't understand the speech. " + " | ".join(why))


def revise(plan, ask, segs_cut, media, step):
    """Change only what the owner asks in the existing plan."""
    step("Changing: %s" % ask[:60])
    prompt = ("Here is the edit plan of a reel (one entry per speech piece, with its time on the edited video). Apply ONLY "
              "this change and return the whole plan JSON in the same format, everything else identical.\nCHANGE: %s\n"
              "Times: '0:12' = 12 s; a piece is chosen if the time falls inside it.\nglyphs: %s\ngradients: %s\n"
              "MEDIA:\n%s\n\nPIECE TIMES:\n%s\n\nPLAN:\n%s" + __import__("core.reference", fromlist=["note"]).note(REF["brief"]) +
              ""
              % (ask, " ".join(GLYPHS), ", ".join(GRADIENTS), describe_media(media),
                 "\n".join("%d: %.1f-%.1f s" % (i, a, b) for i, (a, b) in enumerate(segs_cut)), json.dumps(plan, ensure_ascii=False)))
    raw = gemini.generate(prompt, 0.2, json_mode=True) if gemini.has_key() else \
        llm.chat([{"role": "user", "content": prompt}], schema={"type": "object"}, temperature=0)
    return _parse_plan(raw)


def _parse_plan(raw):
    data = raw if isinstance(raw, dict) else json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
    if not isinstance(data.get("pieces"), list) or not data["pieces"]:
        raise RuntimeError("the plan came back empty")
    return data


def describe_media(media):
    lines = []
    for v in media["screens"]:
        lines.append("screen recording: %s (%.0f s)" % (v["name"], v["duration"]))
    for v in media["clips"]:
        lines.append("clip: %s (%.0f s)" % (v["name"], v["duration"]))
    for v in media["finals"]:
        lines.append("final output: %s (%.0f s)" % (v["name"], v["duration"]))
    for i in media["images"]:
        lines.append("picture: %s" % i["name"])
    return "\n".join(lines) or "(only the talking-head video)"


# ───────────── 4. the plan → zedit.json ─────────────

SFX_FILES = ("ting", "ting_low", "ting_high", "ting_double", "whoosh", "whoosh_big", "click", "impact")


def make_sfx(dest):
    """Modern tech sounds, synthesised (48 kHz): tings, whooshes, a click and a soft impact. Never pops or whistles."""
    _need(("numpy", "numpy"))
    import numpy as np
    import wave
    os.makedirs(dest, exist_ok=True)
    sr = 48000
    rng = np.random.default_rng(7)

    def save(name, x):
        x = x / max(1e-6, np.abs(x).max()) * 0.9
        y = (np.clip(x, -1, 1) * 32767).astype(np.int16)
        with wave.open(os.path.join(dest, name + ".wav"), "w") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes(y.tobytes())

    def ting(f0, dur=0.9):
        t = np.arange(int(sr * dur)) / sr
        att = np.minimum(1, t / 0.003)
        x = (np.sin(2 * np.pi * f0 * t) * np.exp(-7 * t) + 0.35 * np.sin(2 * np.pi * f0 * 2.76 * t) * np.exp(-14 * t)
             + 0.15 * np.sin(2 * np.pi * f0 * 5.4 * t) * np.exp(-22 * t))
        x[:int(sr * 0.004)] += rng.normal(0, 0.15, int(sr * 0.004))
        return x * att

    def whoosh(dur, big=False):
        n = int(sr * dur)
        t = np.arange(n) / sr
        noise = rng.normal(0, 1, n)
        cut = 400 + 5200 * np.sin(np.pi * t / dur) ** 2
        y, a = np.zeros(n), 0.0
        for i in range(n):
            k = 1 - math.exp(-2 * math.pi * cut[i] / sr)
            a += k * (noise[i] - a)
            y[i] = a
        env = np.sin(np.pi * t / dur) ** 2
        y = y * env
        if big:
            y += 0.6 * np.sin(2 * np.pi * (90 - 50 * t / dur) * t) * env
        return y

    save("ting", ting(2093))
    save("ting_low", ting(1568))
    save("ting_high", ting(2637))
    a, b = ting(2093, 0.25), ting(3136, 0.8)
    dbl = np.zeros(int(sr * 0.95))
    dbl[:len(a)] += a
    dbl[int(sr * 0.09):int(sr * 0.09) + len(b)] += b
    save("ting_double", dbl)
    save("whoosh", whoosh(0.55))
    save("whoosh_big", whoosh(0.9, True))
    t = np.arange(int(sr * 0.12)) / sr
    clk = np.sin(2 * np.pi * 3200 * t) * np.exp(-90 * t)
    clk[int(sr * 0.035):] += (np.sin(2 * np.pi * 2400 * t) * np.exp(-90 * t))[:len(clk) - int(sr * 0.035)]
    clk[:200] += rng.normal(0, 0.3, 200)
    save("click", clk)
    t = np.arange(int(sr * 0.6)) / sr
    imp = np.sin(2 * np.pi * (120 * np.exp(-4 * t) + 40) * t) * np.exp(-6 * t)
    imp[:int(sr * 0.05)] += rng.normal(0, 0.4, int(sr * 0.05)) * np.exp(-np.arange(int(sr * 0.05)) / 600)
    save("impact", imp)


def _media_copy(path, project, key, max_w=1920, step=None):
    """Copy a video/picture into public/zedit (big recordings are scaled down for a fast render)."""
    dest_dir = os.path.join(project, "public", "zedit")
    os.makedirs(dest_dir, exist_ok=True)
    stem = re.sub(r"[^\w-]+", "-", key).strip("-").lower()[:40] or "media"
    if path.lower().endswith(IMAGE_EXT):
        out = os.path.join(dest_dir, stem + ".jpg")
        _run([_ff(), "-loglevel", "error", "-y", "-i", path, "-vf", "scale='min(1600,iw)':-2", "-q:v", "3", out], "picture")
        return "zedit/" + os.path.basename(out)
    out = os.path.join(dest_dir, stem + ".mp4")
    if not (os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(path)):
        if step:
            step("Preparing %s" % os.path.basename(path))
        _run([_ff(), "-loglevel", "error", "-y", "-i", path, "-vf", "scale='min(%d,iw)':-2,fps=%d" % (max_w, FPS), "-c:v", "libx264",
              "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", out], "media")
    return "zedit/" + os.path.basename(out)


_LOGOS = {}


def logo_for(name, project, step):
    from . import logos
    key = name.lower().strip()
    if key not in _LOGOS:
        try:
            _LOGOS[key] = logos.place(project, name, os.path.join(project, "public", "zedit", "logos"), _v()._env(), step)
        except Exception:
            _LOGOS[key] = None
    return _LOGOS[key]


def find_photo(p, i, found_dir, step):
    """The best free photo for this piece (Gemini compares candidates), saved in .greenday/found."""
    from . import picker
    os.makedirs(found_dir, exist_ok=True)
    kw = "piece-%d" % i
    for ext in (".jpg", ".png"):
        if os.path.exists(os.path.join(found_dir, kw + ext)):
            return os.path.join(found_dir, kw + ext)
    try:
        if p.get("person"):
            if picker.person(found_dir, kw, str(p["person"]), "", step):
                return os.path.join(found_dir, kw + ".jpg")
        search = p.get("search") or []
        search = [str(q) for q in (search if isinstance(search, list) else [search]) if str(q).strip()][:4]
        need = str(p.get("show") or p.get("caption") or p.get("english") or "")
        got, _ = picker.find(found_dir, [(kw, need, search)], "", step)
        if got:
            return os.path.join(found_dir, kw + ".jpg")
    except Exception as e:
        step("No photo for piece %d (%s)" % (i + 1, str(e)[:50]))
    return None


def build(plan, segs_cut, media, project, total, step, found_dir=None):
    """zedit.json: scenes on the cut timeline, step pills, sounds; plus the frames where the speaker is hidden."""
    found_dir = found_dir or os.path.join(project, "out", "zedit-found")
    by_name = {v["name"].lower(): v for v in media["screens"] + media["clips"] + media["finals"]}
    by_name.update({i["name"].lower(): i for i in media["images"]})

    def look(name):
        n = str(name or "").lower().strip()
        if not n:
            return None
        if n in by_name:
            return by_name[n]
        hit = [k for k in by_name if n in k or os.path.splitext(k)[0] in n]
        return by_name[hit[0]] if hit else None

    pieces = {int(p.get("i", -1)): p for p in plan.get("pieces", []) if isinstance(p, dict)}
    scenes, sfx, hidden, rec_pos, cache = [], [], [], {}, {}
    tings = ["ting", "ting_high", "ting_low"]
    prev = None
    for i, (a, b) in enumerate(segs_cut):
        p = pieces.get(i, {"type": "caption", "caption": "", "keyword": ""})
        typ = p.get("type") if p.get("type") in ("caption", "photo", "screen", "image", "tiles", "final") else "caption"
        f0, f1 = int(round(a * FPS)), int(round(b * FPS))
        sc = {"from": f0, "dur": max(8, f1 - f0), "type": typ, "gradient": p.get("gradient") if p.get("gradient") in GRADIENTS else
              GRADIENTS[i % 5]}
        if p.get("step"):
            sc["step"] = str(p["step"])[:12].upper()
            sc["stepLabel"] = str(p.get("stepLabel") or "")[:24]
        if typ == "screen":
            m = look(p.get("media")) or (media["screens"][0] if media["screens"] else None)
            if not m:
                typ = sc["type"] = "caption"
            else:
                key = m["name"]
                if key not in cache:
                    cache[key] = _media_copy(m["path"], project, "rec-" + os.path.splitext(key)[0], 1920, step)
                start = float(p.get("start") or rec_pos.get(key, 0.0))
                start = min(max(0.0, start), max(0.0, m["duration"] - 1))
                sc.update({"src": cache[key], "start": round(start, 2), "w": m["w"], "h": m["h"]})
                rec_pos[key] = start + (b - a)
        if typ == "image":
            m = look(p.get("media")) or (media["images"][0] if media["images"] else None)
            if not m:
                typ = sc["type"] = "caption"
            else:
                sc["src"] = cache.setdefault(m["name"], _media_copy(m["path"], project, "img-" + os.path.splitext(m["name"])[0]))
                sc["w"], sc["h"] = 1080, 1080
        if typ == "photo":  # a real photo found for what he's talking about
            path = find_photo(p, i, found_dir, step)
            if not path:
                typ = sc["type"] = "caption"
            else:
                sc.update({"type": "image", "src": _media_copy(path, project, "photo-%d" % i), "w": 1080, "h": 1080})
                if p.get("keyword") or p.get("caption"):
                    sc["step"] = str(p.get("keyword") or "")[:16].upper() or "•"
                    sc["stepLabel"] = str(p.get("caption") or "")[:30]
                typ = "image"
        if typ == "tiles":
            names = p.get("media") if isinstance(p.get("media"), list) else [p.get("media")]
            ms = [x for x in (look(n) for n in names) if x] or media["clips"][:3]
            if not ms:
                typ = sc["type"] = "caption"
            else:
                sc["srcs"] = [cache.setdefault(m["name"], _media_copy(m["path"], project, "clip-" + os.path.splitext(m["name"])[0],
                                                                       1080, step)) for m in ms[:3]]
                sc["start"] = 5
        if typ == "final":
            m = look(p.get("media")) or (media["finals"][0] if media["finals"] else None)
            if not m:
                typ = sc["type"] = "caption"
            else:
                sc["src"] = _media_copy(m["path"], project, "final-" + os.path.splitext(m["name"])[0], 1080, step)
                sc["dur"] = int(m["duration"] * FPS)
                hidden.append((f0, f0 + sc["dur"]))
        if typ == "caption":
            icons = []
            for ic in (p.get("icons") or [])[:3]:
                if not isinstance(ic, dict) or not (ic.get("label") or ic.get("logo")):
                    continue
                tile = {"label": str(ic.get("label") or ic.get("logo"))[:14]}
                if ic.get("logo"):
                    lg = logo_for(str(ic["logo"]), project, step)
                    if lg:
                        tile.update({"logo": lg["logo"], "hex": lg["hex"], "mask": lg["mask"]})
                        icons.append(tile)
                        continue
                tile.update({"glyph": ic.get("glyph") if ic.get("glyph") in GLYPHS else "sparkles",
                             "gradient": ic.get("gradient") if ic.get("gradient") in GRADIENTS else GRADIENTS[(i + len(icons)) % 5]})
                icons.append(tile)
            sc.update({"caption": str(p.get("caption") or "")[:60], "keyword": str(p.get("keyword") or "")[:18], "icons": icons})
            if not sc["caption"] and not sc["keyword"] and not icons:
                sc["keyword"] = (str(p.get("english") or "").split() or ["…"])[0][:18]
        # merge with the previous scene when it's the same screen recording / picture (no re-entrance)
        if prev and typ in ("screen", "image") and prev["type"] == typ and prev.get("src") == sc.get("src") \
                and prev.get("step") == sc.get("step"):
            prev["dur"] = f1 - prev["from"]
            continue
        # sounds: whoosh into each new scene, tings on what pops in
        sfx.append({"frame": f0 - 3, "file": "whoosh", "volume": 0.3})
        if typ == "caption":
            sfx.append({"frame": f0 + 6, "file": tings[i % 3], "volume": 0.22})
            for k in range(len(sc.get("icons", []))):
                sfx.append({"frame": f0 + 12 + 6 * k, "file": tings[(i + k + 1) % 3], "volume": 0.2})
        elif typ in ("screen", "image"):
            sfx.append({"frame": f0 + 10, "file": "ting_double", "volume": 0.24})
        elif typ == "tiles":
            for k in range(len(sc["srcs"])):
                sfx.append({"frame": f0 + 4 * k + 6, "file": tings[k % 3], "volume": 0.22})
        elif typ == "final":
            sfx += [{"frame": f0 - 2, "file": "click", "volume": 0.5}, {"frame": f0, "file": "whoosh_big", "volume": 0.4},
                    {"frame": f0 + 12, "file": "impact", "volume": 0.3}]
        if prev and prev["type"] != "final":  # end each scene where the next one starts (no gaps)
            prev["dur"] = max(8, f0 - prev["from"])
        scenes.append(sc)
        prev = sc
    if scenes and scenes[-1]["type"] != "final":
        scenes[-1]["dur"] = max(8, total - scenes[-1]["from"])
    end = max([total] + [s["from"] + s["dur"] for s in scenes])
    from . import reference
    data = {"duration": end, "scenes": scenes, "sfx": [c for c in sfx if 0 <= c["frame"] < end],
            "theme": reference.theme(REF["brief"])}  # None = the usual clean white stage
    json.dump(data, open(os.path.join(project, "src", "videos", "zedit", "zedit.json"), "w"), indent=1)
    return data, hidden


# ───────────── 5. composite the speaker over the render ─────────────

def composite(stage, cut, alpha, voice, segs_cut, hidden, total, out, step):
    _need(("numpy", "numpy"), ("cv2", "opencv-python-headless"))
    import numpy as np
    import cv2
    env = _v()._env()
    rd = lambda p, fmt, s, extra=(): subprocess.Popen([_ff(), "-loglevel", "error", "-i", p] + list(extra) + ["-f", "rawvideo",
                                                       "-pix_fmt", fmt, "-s", s, "-"], stdout=subprocess.PIPE, env=env)
    r_stage = rd(stage, "rgb24", "%dx%d" % (W, H))
    r_cut = rd(cut, "rgb24", "%dx%d" % (W, H))
    r_alpha = rd(alpha, "gray", "%dx%d" % (W, H))
    enc = subprocess.Popen([_ff(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
                            "-i", "-", "-i", stage, "-i", voice, "-filter_complex",
                            "[1:a]volume=1.0[s];[2:a]volume=1.0,apad[v];[v][s]amix=inputs=2:duration=longest:normalize=0[a]",
                            "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-c:a", "pcm_s16le", "-shortest", out], stdin=subprocess.PIPE, env=env)
    y0, y1 = int(SPEAKER["crop"][0] * H), int(SPEAKER["crop"][1] * H)
    ch = y1 - y0
    tint = np.array([0.10, 0.12, 0.18], np.float32)
    seg_of = np.zeros(total + 1, np.int32)
    for k, (a, b) in enumerate(segs_cut):
        seg_of[int(a * FPS):int(b * FPS) + 1] = k
    zero_rgb, zero_a = np.zeros((H, W, 3), np.uint8), np.zeros((H, W), np.uint8)
    have_cut = True
    for f in range(total):
        sb = r_stage.stdout.read(W * H * 3)
        if len(sb) < W * H * 3:
            break
        canvas = np.frombuffer(sb, np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0
        if have_cut:
            cb, ab = r_cut.stdout.read(W * H * 3), r_alpha.stdout.read(W * H)
            if len(cb) < W * H * 3 or len(ab) < W * H:
                have_cut = False
        vis = 1.0
        for a, b in hidden:
            if a - 8 <= f < b:
                vis = min(vis, max(0.0, (a - f) / 8.0))
        if have_cut and vis > 0:
            src = np.frombuffer(cb, np.uint8).reshape(H, W, 3)[y0:y1]
            al = np.frombuffer(ab, np.uint8).reshape(H, W)[y0:y1]
            seg = int(seg_of[min(f, total)])
            base = (SPEAKER["height"] * H / ch) if SPEAKER.get("height") else SPEAKER["scale"]
            sc = base * (SPEAKER["punch"] if seg % 2 else 1.0)
            sw, sh = int(W * sc), int(ch * sc)
            rgb = cv2.resize(src, (sw, sh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
            am = cv2.resize(al, (sw, sh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
            ramp = np.clip(np.minimum(np.arange(sw), sw - 1 - np.arange(sw)) / (0.10 * sw), 0, 1).astype(np.float32)
            am *= ramp[None, :] * vis  # soft sides so the cut edges never look hard
            ent = min(1.0, f / 12.0)
            ent = 1 - (1 - ent) ** 3
            x = (W - sw) // 2
            y = H - sh + int((1 - ent) * 260)
            # shadows: alpha at 1/4 res, blurred, darkening the stage
            small = cv2.resize(am, (sw // 4, sh // 4), interpolation=cv2.INTER_AREA)
            for sigma, dx, dy, op in ((40, 22, 26, 0.42), (10, 6, 8, 0.16)):
                bl = cv2.GaussianBlur(small, (0, 0), sigma / 4.0)
                bl = cv2.resize(bl, (sw, sh), interpolation=cv2.INTER_LINEAR) * op
                xs, ys = x + dx, y + dy
                xa, ya, xb, yb = max(0, xs), max(0, ys), min(W, xs + sw), min(H, ys + sh)
                if xb > xa and yb > ya:
                    m = bl[ya - ys:yb - ys, xa - xs:xb - xs, None]
                    canvas[ya:yb, xa:xb] = canvas[ya:yb, xa:xb] * (1 - m) + tint * m
            xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + sw), min(H, y + sh)
            if xb > xa and yb > ya:
                m = am[ya - y:yb - y, xa - x:xb - x, None]
                canvas[ya:yb, xa:xb] = canvas[ya:yb, xa:xb] * (1 - m) + rgb[ya - y:yb - y, xa - x:xb - x] * m
        enc.stdin.write((np.clip(canvas, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        if f % 150 == 0:
            step("Putting you in the frame %d%%" % (100 * f // max(1, total)))
    enc.stdin.close()
    enc.wait()
    for r in (r_stage, r_cut, r_alpha):
        r.kill()
    if enc.returncode != 0 or not os.path.exists(out):
        raise RuntimeError("compositing failed")
    return out


# ───────────── the whole job ─────────────

def render_stage(project, work, step):
    step("Rendering the graphics (this takes a few minutes)")
    out = os.path.join(work, "stage.mp4")
    cmd = ["npx", "remotion", "render", "src/index.ts", "ZEdit", out, "--crf=16", "--concurrency=2"]
    if os.environ.get("GRIT_BROWSER"):
        cmd.append("--browser-executable=" + os.environ["GRIT_BROWSER"])
    log = open(os.path.join(work, "render.log"), "w")
    p = subprocess.Popen(cmd, cwd=project, env=_v()._env(), stdout=log, stderr=subprocess.STDOUT)
    last = 0
    while p.poll() is None:
        time.sleep(5)
        if time.time() - last > 30:
            last = time.time()
            m = re.findall(r"Rendered (\d+)/(\d+)", open(log.name).read()[-400:])
            if m:
                step("Rendering the graphics %d%%" % (100 * int(m[-1][0]) // int(m[-1][1])))
    log.close()
    if p.returncode != 0 or not os.path.exists(out):
        raise RuntimeError("Render failed: " + open(log.name).read()[-400:].replace("\n", " "))
    return out


def captions(plan, title):
    prompt = ("Write social posting copy for the owner's personal channel reel (AI & content creation). The reel says:\n%s\n\n"
              "Return Markdown with: ## YOUTUBE TITLE, ## YOUTUBE DESCRIPTION, "
              "## INSTAGRAM & FACEBOOK CAPTION, ## TIKTOK CAPTION, ## HASHTAGS (10)."
              % "\n".join("- " + str(p.get("english", "")) for p in plan.get("pieces", [])))
    try:
        return gemini.generate(prompt, 0.6) if gemini.has_key() else llm.chat([{"role": "user", "content": prompt}])
    except Exception:
        return "## TITLE\n%s\n" % title


def speaker_height(text):
    """'keep the talking head around 30% of the video' → 0.30 (None when he gives no size)."""
    m = re.search(r"(\d{2})\s*%", text or "")
    if m and re.search(r"talking|head|speaker|me\b|face|space|bottom|size", text, re.I) and 15 <= int(m.group(1)) <= 70:
        return int(m.group(1)) / 100.0
    return None


def run(text="", step=None, folder=None):
    v = _v()
    step = step or (lambda s: None)
    folder = find_job(text, folder)
    SPEAKER["height"] = speaker_height(text)
    from . import reference
    REF["brief"] = reference.study(folder, text, step)
    _LOGOS.clear()
    step("Editing %s" % os.path.basename(folder))
    v.ensure_project(step)
    project = v.PROJECT
    media = classify(folder)
    head = media["head"]
    if not head["audio"]:
        raise RuntimeError("%s has no sound, so I can't follow what you say." % head["name"])
    work = os.path.join(folder, ".greenday")
    os.makedirs(work, exist_ok=True)
    step("Your video: %s (%.0f s)%s" % (head["name"], head["duration"], "".join(
        ", %d %s" % (len(media[k]), k) for k in ("screens", "clips", "finals", "images") if media[k])))

    segs = keep_segments(silences(head["path"], head["duration"]), head["duration"])
    cut, voice = cut_video(head, segs, work, step)
    segs_cut, t = [], 0.0
    for a, b in segs:
        segs_cut.append((round(t, 3), round(t + (b - a), 3)))
        t += b - a
    speech_end = t
    alpha = None
    if head.get("alpha") and os.path.exists(os.path.join(work, "alpha_src.mkv")) and \
            os.path.getmtime(os.path.join(work, "alpha_src.mkv")) >= os.path.getmtime(cut) - 120:
        alpha = os.path.join(work, "alpha_src.mkv")
        step("Using your video's own cut-out (no background removal needed)")
    if not alpha:
        alpha = alpha_matte(cut, work, step)

    plan_path = os.path.join(work, "plan.json")
    old = None
    try:
        old = json.load(open(plan_path))
        if old.get("cut") != os.path.getmtime(cut):
            old = None
    except Exception:
        pass
    ask = re.sub(r"(?i)\b(viral\s+edit|edit my video|my video)\b[:,]?", "", text or "").strip()
    ask = ask.replace(os.path.basename(folder), "").strip(" :,-")
    if old and ask and re.search(r"\b(at|show|change|replace|use|put|remove|swap|make)\b", ask, re.I):
        plan = revise(old["plan"], ask, segs_cut, media, step)  # a fix: only what was asked changes
    elif old and not ask:
        plan = old["plan"]  # same video again (e.g. a new pass after adding pictures): keep what was understood
    else:
        plan = understand(voice, segs_cut, media, work, step)
    json.dump({"cut": os.path.getmtime(cut), "plan": plan}, open(plan_path, "w"), indent=1, ensure_ascii=False)
    total = int(math.ceil((speech_end + 0.2) * FPS))  # his last word finishes, then a short beat
    llm.unload()
    sfx_dir = os.path.join(project, "public", "sfx_z")
    if not os.path.exists(os.path.join(sfx_dir, "ting_double.wav")):
        make_sfx(sfx_dir)
    data, hidden = build(plan, segs_cut, media, project, total, step, os.path.join(work, "found"))
    stage = render_stage(project, work, step)
    total = data["duration"]
    raw = os.path.join(work, "composite.mkv")
    composite(stage, cut, alpha, voice, segs_cut, hidden, total, raw, step)
    title = str(plan.get("title") or os.path.basename(folder))[:60]
    final = os.path.join(folder, "%s - edited.mp4" % re.sub(r"[^\w &'!,.-]+", "", title).strip() or "Reel")
    for old in glob.glob(os.path.join(folder, "* - edited.mp4")):
        shutil.move(old, os.path.join(work, "previous - edited.mp4"))
    v.master(raw, final, step)

    with open(os.path.join(work, "edit plan.md"), "w") as f:
        f.write("# %s\n\n| time | you say | on screen |\n|---|---|---|\n" % title)
        for i, (a, b) in enumerate(segs_cut):
            p = next((x for x in plan.get("pieces", []) if x.get("i") == i), {})
            show = p.get("type", "caption")
            what = {"caption": "%s / %s%s" % (p.get("caption", ""), p.get("keyword", ""), "".join(
                " [%s]" % (ic.get("logo") or ic.get("label", "")) for ic in (p.get("icons") or []) if isinstance(ic, dict))),
                    "photo": p.get("person") or p.get("show", ""), "screen": p.get("media", "recording"),
                    "image": p.get("media", ""), "tiles": p.get("media", ""), "final": p.get("media", "")}.get(show, "")
            f.write("| %d:%04.1f | %s | %s: %s |\n" % (a // 60, a % 60, str(p.get("english", "")).replace("|", "/"), show, what))
    try:
        from . import word
        from . import stock
        cr = stock.credits(os.path.join(work, "found"))
        logo_cr = [v["credit"] for v in _LOGOS.values() if v and v.get("credit")]
        extra = ("\n\n## IMAGE CREDITS\n" + "\n".join(["- " + c["credit"] for c in cr.values()] + ["- " + c for c in logo_cr])) \
            if (cr or logo_cr) else ""
        path = word.save_docx(folder, title, captions(plan, title) + extra, "Captions & titles · the owner edit")
        os.replace(path, os.path.join(folder, "Caption & titles.docx"))
    except Exception:
        pass
    shutil.rmtree(os.path.join(project, "public", "zedit"), ignore_errors=True)
    kept = sum(b - a for a, b in segs)
    return ("🎬 **%s** is ready: %.0f s (cut from %.0f s, %d pauses removed).\nSaved in My Edits › %s as “%s”.\n"
            "What I understood and showed is in .greenday/edit plan.md. To change a part, ask e.g. "
            "“edit my video: at 0:12 show the screen recording” (only that part changes)." % (title, total / FPS, head["duration"], max(0, len(segs) - 1),
                                                                     os.path.basename(folder), os.path.basename(final)))


def wants(text):
    return bool(re.search(r"\b(my video|my edit|talking head|edit my|viral edit)\b", text or "", re.I))
