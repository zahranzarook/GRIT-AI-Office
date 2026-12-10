"""fx — Greenday's toolkit for OPEN edits (any plain-English video job, no preset rules).

The OPEN editor writes a short Python script that uses these functions; every function takes file paths and returns
the path of a NEW file in the work folder (nothing in the owner's folder is overwritten). ffmpeg does the work; the
background cut-out uses the same Robust Video Matting model as the viral edit.

    from core import fx
    head = fx.cutout("talk.mp4")                         # person only, transparent background (.mov)
    out = fx.overlay("z.mp4", head, pos="bottom", scale=0.5)
    out = fx.text(out, "THE LEGEND", start=0, end=3)     # brand font and colours when a brand look is chosen
    fx.save(out, "Final.mp4")                             # copies into the owner's folder
"""
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
from core import store, zedit  # noqa: E402

WORK = os.environ.get("FX_WORK") or os.path.join(os.getcwd(), ".greenday", "open")
FOLDER = os.environ.get("FX_FOLDER") or os.getcwd()
os.makedirs(WORK, exist_ok=True)
BRAND = json.loads(os.environ.get("FX_BRAND") or "{}")  # {"name", "colors": [..], "font": path, "accent"}
_n = [0]

FONTS = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
         "/Library/Fonts/Arial Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]


def _font(path=None):
    for f in [path, BRAND.get("font")] + FONTS:
        if f and os.path.exists(f):
            return f
    return ""


def _out(ext="mp4", name="step"):
    _n[0] += 1
    return os.path.join(WORK, "%02d_%s.%s" % (_n[0], re.sub(r"\W+", "_", name)[:20], ext))


def path(name):
    """A file in the owner's folder by (part of) its name: path('talk') → .../talking head.mp4."""
    if os.path.isabs(name) and os.path.exists(name):
        return name
    full = os.path.join(FOLDER, name)
    if os.path.exists(full):
        return full
    low = name.lower()
    for f in sorted(os.listdir(FOLDER)):
        if low in f.lower():
            return os.path.join(FOLDER, f)
    raise FileNotFoundError("No file like '%s' in the folder" % name)


def ff(*args, timeout=7200):
    """Run ffmpeg with these arguments (no 'ffmpeg' at the start)."""
    cmd = [zedit._ff(), "-hide_banner", "-loglevel", "error", "-y"] + [str(a) for a in args]
    p = subprocess.run(cmd, env=zedit._v()._env(), capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError("ffmpeg failed: %s" % (p.stderr or p.stdout)[-600:])
    return p


def probe(p):
    """{'duration', 'w', 'h', 'audio'} of a video, picture or sound file."""
    return zedit.probe(path(p))


def log(text):
    print("STEP: " + str(text), flush=True)


ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k"]


def trim(video, start=0, end=None):
    """Keep start..end seconds."""
    o = _out(name="trim")
    ff("-ss", start, *(["-to", end] if end is not None else []), "-i", path(video), *ENC, o)
    return o


def fit(video, w=1080, h=1920, mode="cover"):
    """Resize to w×h: 'cover' (crop to fill), 'contain' (black bars) or 'blur' (blurred copy behind)."""
    v, o = path(video), _out(name="fit")
    if mode == "contain":
        vf = "scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1" % (w, h, w, h)
        ff("-i", v, "-vf", vf, *ENC, o)
    elif mode == "blur":
        fc = ("[0:v]scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,boxblur=30:3[bg];"
              "[0:v]scale=%d:%d:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1" % (w, h, w, h, w, h))
        ff("-i", v, "-filter_complex", fc, *ENC, o)
    else:
        ff("-i", v, "-vf", "scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d,setsar=1" % (w, h, w, h), *ENC, o)
    return o


def image_clip(image, seconds=4, w=1080, h=1920, zoom=True):
    """A still picture as a video clip, with a slow zoom."""
    o = _out(name="image")
    frames = int(seconds * 30)
    vf = ("scale=%d:%d:force_original_aspect_ratio=increase,crop=%d:%d," % (w * 2, h * 2, w * 2, h * 2) +
          ("zoompan=z='min(zoom+0.0006,1.15)':d=%d:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=%dx%d:fps=30" % (frames, w, h)
           if zoom else "scale=%d:%d,fps=30" % (w, h)))
    ff("-loop", "1", "-i", path(image), "-t", seconds, "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
       "-pix_fmt", "yuv420p", o)
    return o


def concat(videos, w=None, h=None):
    """Join clips one after another (they're made the same size first)."""
    vs = [path(v) for v in videos]
    info = probe(vs[0])
    w, h = w or info["w"] or 1080, h or info["h"] or 1920
    parts, maps = [], ""
    for i, v in enumerate(vs):
        a = probe(v)["audio"]
        parts += ["-i", v]
        maps += "[%d:v]scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30[v%d];" % (i, w, h, w, h, i)
        maps += ("[%d:a]aresample=48000[a%d];" % (i, i)) if a else ("anullsrc=r=48000:cl=stereo,atrim=0:%.3f[a%d];" % (probe(v)["duration"], i))
    o = _out(name="concat")
    fc = maps + "".join("[v%d][a%d]" % (i, i) for i in range(len(vs))) + "concat=n=%d:v=1:a=1[v][a]" % len(vs)
    ff(*parts, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", *ENC, o)
    return o


def add_audio(video, audio, volume=1.0, keep_original=True, original_volume=1.0):
    """Put a voice-over or music on a video (mixed with its own sound, or replacing it)."""
    v, a, o = path(video), path(audio), _out(name="audio")
    if keep_original and probe(v)["audio"]:
        fc = "[0:a]volume=%s[x];[1:a]volume=%s[y];[x][y]amix=inputs=2:duration=first:normalize=0[a]" % (original_volume, volume)
    else:
        fc = "[1:a]volume=%s,apad[a]" % volume
    ff("-i", v, "-i", a, "-filter_complex", fc, "-map", "0:v", "-map", "[a]", "-shortest", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", o)
    return o


def speed(video, factor=1.0):
    v, o = path(video), _out(name="speed")
    at = []
    f = factor
    while f > 2:
        at.append("atempo=2.0"); f /= 2
    while f < 0.5:
        at.append("atempo=0.5"); f /= 0.5
    at.append("atempo=%.4f" % f)
    if probe(v)["audio"]:
        ff("-i", v, "-filter_complex", "[0:v]setpts=PTS/%s[v];[0:a]%s[a]" % (factor, ",".join(at)), "-map", "[v]", "-map", "[a]", *ENC, o)
    else:
        ff("-i", v, "-vf", "setpts=PTS/%s" % factor, *ENC, o)
    return o


def _object_alpha(v, iw, ih, total, alpha, env):
    """Background removal for anything that isn't a person (a laptop, a product, a car...): rembg's general model,
    frame by frame."""
    import numpy as np
    zedit._need(("rembg", "rembg"), ("PIL", "pillow"))
    from rembg import new_session, remove
    from PIL import Image
    sess = new_session("isnet-general-use")
    reader = subprocess.Popen([zedit._ff(), "-loglevel", "error", "-i", v, "-vf", "scale=%d:%d,fps=30" % (iw, ih), "-f", "rawvideo",
                               "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, env=env)
    writer = subprocess.Popen([zedit._ff(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "%dx%d" % (iw, ih),
                               "-r", "30", "-i", "-", "-c:v", "ffv1", alpha], stdin=subprocess.PIPE, env=env)
    n, t0 = 0, time.time()
    while True:
        buf = reader.stdout.read(iw * ih * 3)
        if len(buf) < iw * ih * 3:
            break
        img = Image.fromarray(np.frombuffer(buf, np.uint8).reshape(ih, iw, 3))
        m = remove(img, session=sess, only_mask=True)
        writer.stdin.write(np.asarray(m.convert("L").resize((iw, ih)), np.uint8).tobytes())
        n += 1
        if n % 30 == 0:
            el = time.time() - t0
            log("Removing the background %d%% (about %d min left)" % (100 * n // total, max(0, (total - n) * el / n / 60)))
    writer.stdin.close(); writer.wait(); reader.wait()


def cutout(video, subject="person", max_side=720):
    """The subject only, background removed → a .mov with a transparent background. subject="person" (people,
    talking heads: fast video model) or "object" (a laptop, phone, product, car, anything else)."""
    import numpy as np
    zedit._need(("numpy", "numpy"), ("cv2", "opencv-python-headless"), ("onnxruntime", "onnxruntime"))
    import onnxruntime as ort
    v = path(video)
    info = probe(v)
    model = os.path.join(store.DATA_DIR, "models", "rvm_mobilenetv3_fp32.onnx")
    if not os.path.exists(model):
        log("Downloading the background-removal model (15 MB, once)")
        os.makedirs(os.path.dirname(model), exist_ok=True)
        req = urllib.request.Request(zedit.RVM_URL, headers={"User-Agent": "GRIT-Assistant"})
        open(model + ".part", "wb").write(urllib.request.urlopen(req, timeout=600).read())
        os.replace(model + ".part", model)
    W, H = info["w"] or 1080, info["h"] or 1920
    k = min(1.0, max_side / float(max(W, H)))
    iw, ih = int(W * k) // 2 * 2, int(H * k) // 2 * 2
    alpha = _out("mkv", "alpha")
    env = zedit._v()._env()
    total = max(1, int(info["duration"] * 30))
    if subject != "person":
        _object_alpha(v, iw, ih, total, alpha, env)
        return _merge_alpha(v, alpha, W, H)
    sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
    reader = subprocess.Popen([zedit._ff(), "-loglevel", "error", "-i", v, "-vf", "scale=%d:%d,fps=30" % (iw, ih), "-f", "rawvideo",
                               "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, env=env)
    writer = subprocess.Popen([zedit._ff(), "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "%dx%d" % (iw, ih),
                               "-r", "30", "-i", "-", "-c:v", "ffv1", alpha], stdin=subprocess.PIPE, env=env)
    rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
    ratio = np.array([0.4], np.float32)
    total, n, t0 = max(1, int(info["duration"] * 30)), 0, time.time()
    while True:
        buf = reader.stdout.read(iw * ih * 3)
        if len(buf) < iw * ih * 3:
            break
        src = np.frombuffer(buf, np.uint8).reshape(ih, iw, 3).astype(np.float32).transpose(2, 0, 1)[None] / 255.0
        _, pha, *rec = sess.run(None, {"src": src, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": ratio})
        writer.stdin.write((np.clip(pha[0, 0], 0, 1) * 255).astype(np.uint8).tobytes())
        n += 1
        if n % 90 == 0:
            el = time.time() - t0
            log("Removing the background %d%% (about %d min left)" % (100 * n // total, max(0, (total - n) * el / n / 60)))
    writer.stdin.close(); writer.wait(); reader.wait()
    return _merge_alpha(v, alpha, W, H)


def _merge_alpha(v, alpha, W, H):
    o = _out("mov", "cutout")
    ff("-i", v, "-i", alpha, "-filter_complex",
       "[0:v]fps=30,scale=%d:%d,format=rgba[c];[1:v]scale=%d:%d,format=gray[m];[c][m]alphamerge[o]" % (W, H, W, H),
       "-map", "[o]", "-map", "0:a?", "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-c:a", "aac", o)
    return o


POS = {"bottom": ("(W-w)/2", "H-h"), "bottom-left": ("0", "H-h"), "bottom-right": ("W-w", "H-h"), "center": ("(W-w)/2", "(H-h)/2"),
       "top": ("(W-w)/2", "0"), "left": ("0", "(H-h)/2"), "right": ("W-w", "(H-h)/2"), "top-left": ("0", "0"), "top-right": ("W-w", "0")}


def overlay(base, top, pos="bottom", scale=0.5, start=0, end=None, x=None, y=None, audio="both", shadow=True):
    """Put one video/picture (e.g. a cut-out talking head) on top of another. scale = width as a share of the base
    width. pos: bottom, bottom-left, bottom-right, center, top, left, right, top-left, top-right (or x/y in pixels).
    audio: 'base', 'top' or 'both'."""
    b, t, o = path(base), path(top), _out(name="overlay")
    bi = probe(b)
    W = bi["w"] or 1080
    px, py = (str(x), str(y)) if x is not None and y is not None else POS.get(pos, POS["bottom"])
    en = ":enable='between(t,%s,%s)'" % (start, end if end is not None else 1e6)
    loop = ["-loop", "1"] if t.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) else []
    sh = ("[t]split[t1][t2];[t2]colorchannelmixer=rr=0:gg=0:bb=0:aa=0.45,boxblur=18:2[s];[0:v][s]overlay=%s+14:%s+18%s[b1];[b1][t1]"
          % (px, py, en)) if shadow else "[0:v][t]"
    fc = ("[1:v]format=rgba,scale=%d:-2,setpts=PTS-STARTPTS+%s/TB[t];" % (int(W * scale) // 2 * 2, start) + sh +
          "overlay=%s:%s:shortest=0:eof_action=pass%s[v]" % (px, py, en))
    amap = []
    ta = probe(t)["audio"] and not loop
    if audio == "both" and bi["audio"] and ta:
        fc += ";[1:a]adelay=%d|%d[d];[0:a][d]amix=inputs=2:duration=first:normalize=0[a]" % (start * 1000, start * 1000)
        amap = ["-map", "[a]"]
    elif audio == "top" and ta:
        fc += ";[1:a]adelay=%d|%d,apad[a]" % (start * 1000, start * 1000)
        amap = ["-map", "[a]"]
    elif bi["audio"]:
        amap = ["-map", "0:a"]
    ff("-i", b, *loop, "-i", t, "-filter_complex", fc, "-map", "[v]", *amap, "-t", bi["duration"] or 1e6, *ENC, o)
    return o


def text(video, words, start=0, end=None, pos="top", size=72, color=None, box=True, font=None):
    """Write text on the video (brand font and colours when a brand look is chosen)."""
    v, o = path(video), _out(name="text")
    tf = _out("txt", "words")
    open(tf, "w", encoding="utf-8").write(str(words))
    color = color or BRAND.get("text") or "white"
    boxc = (BRAND.get("box") or "black@0.55") if box else None
    y = {"top": "h*0.12", "center": "(h-text_h)/2", "bottom": "h*0.78"}.get(pos, pos)
    fnt = _font(font)
    dt = ("drawtext=%stextfile='%s':fontsize=%d:fontcolor=%s:x=(w-text_w)/2:y=%s:line_spacing=10%s:enable='between(t,%s,%s)'"
          % (("fontfile='%s':" % fnt) if fnt else "", tf, size, color, y,
             (":box=1:boxcolor=%s:boxborderw=24" % boxc) if boxc else ":borderw=4:bordercolor=black", start, end if end is not None else 1e6))
    ff("-i", v, "-vf", dt, *ENC, o)
    return o


def fade(video, fade_in=0.5, fade_out=0.8):
    v, o = path(video), _out(name="fade")
    d = probe(v)["duration"]
    vf = "fade=t=in:st=0:d=%s,fade=t=out:st=%s:d=%s" % (fade_in, max(0, d - fade_out), fade_out)
    af = "afade=t=in:st=0:d=%s,afade=t=out:st=%s:d=%s" % (fade_in, max(0, d - fade_out), fade_out)
    ff("-i", v, "-vf", vf, *(["-af", af] if probe(v)["audio"] else []), *ENC, o)
    return o


def brand_motion(audio, brand="buildai", script=None, own_pictures=True, size=None):
    """The brand's full animated video (its motion graphics, captions and look) built around this voice-over, with the
    voice untouched and the exact same length. brand: buildai (Claude | Codex | Antigravity | Grok Build), grittech,
    legendopedia, dcc. script: the exact words spoken (optional; otherwise Greenday listens)."""
    from core import video
    a = path(audio)
    folder = os.path.join(WORK, "motion_%d" % int(time.time()))
    os.makedirs(folder)
    ext = os.path.splitext(a)[1].lower()
    voice = os.path.join(folder, "voice" + (ext if ext in (".mp3", ".wav", ".m4a", ".aac") else ".wav"))
    if ext in (".mp3", ".wav", ".m4a", ".aac"):
        shutil.copy(a, voice)
    else:  # the sound of a video
        ff("-i", a, "-vn", "-ac", "1", "-ar", "48000", voice)
    if script:
        open(os.path.join(folder, "Voice-over script.txt"), "w", encoding="utf-8").write("VOICE-OVER\n" + script.strip() + "\n")
    log("Building the %s motion graphics around the voice" % brand)
    size = size or os.environ.get("FX_SIZE") or ""  # the size the owner asked for in this edit (16:9, 9:16, 1:1, 4:5)
    video.make_episode(folder, log, None, brand, own_pictures, request=size)
    outs = [os.path.join(folder, f) for f in os.listdir(folder) if f.endswith(".mp4")]
    if not outs:
        raise RuntimeError("The brand animation didn't render")
    return max(outs, key=os.path.getmtime)


def _ass_time(t):
    t = max(0.0, float(t))
    return "%d:%02d:%05.2f" % (int(t // 3600), int(t % 3600 // 60), t % 60)


def captions(video, audio=None, langs=("en",), pos="middle", size=64, lines=None):
    """Burn exact captions of what is said: langs ('en' English) shown together, phrase by phrase,
    timed to the voice. lines = [{"start", "end", "en"}] to give the words yourself; otherwise Greenday listens to
    the audio (Gemini) and writes them word for word, spelling carefully."""
    import base64
    from core import gemini
    v = path(video)
    if not lines:
        src = path(audio) if audio else v
        mp3 = _out("mp3", "listen")
        ff("-i", src, "-vn", "-ac", "1", "-ar", "24000", "-b:a", "64k", mp3)
        ask = ("Transcribe this voice recording EXACTLY, word for word, in short phrases of 2-6 words with precise start and "
               "end times in seconds. For each phrase give %s, exactly as spoken; spell names, brands and tech terms correctly (Claude, "
               "Codex, Antigravity, Grok, Ollama, Qwen, LLM, RAM, GPU...). Return JSON {\"lines\": [{\"start\": 0.0, "
               "\"end\": 1.2, \"en\": \"...\"}]} covering the whole recording without gaps or overlaps."
               % " and ".join({"en": '"en" (English)'}.get(l, '"%s"' % l) for l in langs))
        raw = gemini.generate(ask, 0.1, json_mode=True, images=[("audio/mp3", base64.b64encode(open(mp3, "rb").read()).decode())])
        lines = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip())).get("lines") or []
        json.dump(lines, open(os.path.join(WORK, "captions.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    info = probe(v)
    W, H = info["w"] or 1080, info["h"] or 1920
    align, mv = {"top": (8, int(H * 0.08)), "middle": (5, 0), "bottom": (2, int(H * 0.08))}.get(pos, (5, 0))
    accent = (BRAND.get("ass") or "&H006EF2CE")
    fonts = {"en": "Arial Black"}
    head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: %d\nPlayResY: %d\nWrapStyle: 0\n\n[V4+ Styles]\n"
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
            "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
            % (W, H))
    for i, l in enumerate(langs):
        head += ("Style: %s,%s,%d,&H00FFFFFF,%s,&H00000000,&H96000000,1,0,0,0,100,100,0,0,1,6,3,%d,60,60,%d,1\n"
                 % (l, fonts.get(l, "Arial Black"), size if i == 0 else int(size * 0.8), accent, align, mv))
    ev = "\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    for x in lines:
        s, e = float(x.get("start", 0)), float(x.get("end", 0))
        if e <= s:
            continue
        parts = [str(x.get(l) or "").replace("\n", " ").strip() for l in langs]
        parts = [p for p in parts if p]
        if not parts:
            continue
        pop = "{\\fad(80,60)\\t(0,120,\\fscx106\\fscy106)\\t(120,220,\\fscx100\\fscy100)}"
        txt = pop + "\\N".join(("{\\r%s}" % langs[i] if i else "") + p for i, p in enumerate(parts))
        ev += "Dialogue: 0,%s,%s,%s,,0,0,0,,%s\n" % (_ass_time(s), _ass_time(e), langs[0], txt)
    ass = _out("ass", "captions")
    open(ass, "w", encoding="utf-8").write(head + ev)
    o = _out(name="captioned")
    ff("-i", v, "-vf", "subtitles='%s'" % ass.replace("'", "\\'").replace(":", "\\:"), *ENC, o)
    return o


def solid(color="white", seconds=5, w=1080, h=1920):
    """A plain background video of one colour (any ffmpeg colour name or #RRGGBB)."""
    o = _out(name="solid")
    ff("-f", "lavfi", "-i", "color=c=%s:s=%dx%d:r=30:d=%.3f" % (str(color).replace("#", "0x"), w, h, float(seconds)),
       "-c:v", "libx264", "-pix_fmt", "yuv420p", o)
    return o


def loop(video, seconds):
    """Repeat a video until it is `seconds` long."""
    o = _out(name="loop")
    ff("-stream_loop", "-1", "-i", path(video), "-t", "%.3f" % float(seconds), *ENC, o)
    return o


def sfx(name="ting"):
    """A modern tech sound effect file: ting, ting_double, ting_high, ting_low, whoosh, whoosh_big, click, impact."""
    from core import zedit, video as v
    d = os.path.join(v.PROJECT, "public", "sfx_z")
    if not os.path.exists(os.path.join(d, "ting_double.wav")):
        zedit.make_sfx(d)
    p = os.path.join(d, "%s.wav" % name)
    if not os.path.exists(p):
        raise ValueError("No sound called %s" % name)
    return p


def viral_reel(instructions=""):
    """the owner's viral talking-head reel, the high-quality way: his cut-out bottom-middle on a clean stage, pauses cut,
    the folder's screen recordings, pictures and clips as animated cards on top, captions, matching icons, modern tech
    sounds, no music. instructions: his words (sizes, what to show where). Returns the finished video."""
    from core import zedit
    zedit.run(instructions, log, FOLDER)
    outs = [os.path.join(FOLDER, f) for f in os.listdir(FOLDER) if f.endswith(" - edited.mp4")]
    if not outs:
        raise RuntimeError("The viral reel didn't render")
    return max(outs, key=os.path.getmtime)


def save(video, name="OPEN edit.mp4"):
    """The finished video, copied into the owner's folder (never overwriting: a number is added)."""
    dest = os.path.join(FOLDER, name if name.lower().endswith((".mp4", ".mov")) else name + ".mp4")
    base, ext = os.path.splitext(dest)
    k = 2
    while os.path.exists(dest):
        dest = "%s %d%s" % (base, k, ext)
        k += 1
    shutil.copy(path(video), dest)
    print("SAVED: " + dest, flush=True)
    return dest
