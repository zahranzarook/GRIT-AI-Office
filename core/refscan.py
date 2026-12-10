"""Reference video scanner for the pure editor (OPEN).

Measures what can be measured, and lets Gemini watch and listen for the rest:
  cuts      exact cut times (scene detection) -> shot lengths, cuts per 10 s
  motion    per shot: zoom in / zoom out / pan / static and how fast (optical flow on small frames)
  sound     sound hits (onsets) and whether they land on the cuts; loudness
  Gemini    frames + the audio: caption look and animation, transitions, motion feel, music or not, which sound
            effects and where, layout, overall editing style
Result: a profile dict (numbers + Gemini's notes) and plain-English instructions for the planner."""
import base64
import json
import os
import re
import subprocess
import tempfile


def _tools():
    try:
        from . import video as v
        return v._which("ffmpeg") or "ffmpeg", v._env()
    except Exception:
        return os.environ.get("FFMPEG", "ffmpeg"), dict(os.environ)


def _ff(args, text=True):
    ff, env = _tools()
    return subprocess.run([ff, "-hide_banner"] + args, env=env, capture_output=True, text=text)


def duration(path):
    err = _ff(["-i", path]).stderr
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err)
    d = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0
    if not d:  # header-less WebM
        t = re.findall(r"time=(\d+):(\d+):([\d.]+)", _ff(["-i", path, "-c", "copy", "-f", "null", "-"]).stderr)
        d = int(t[-1][0]) * 3600 + int(t[-1][1]) * 60 + float(t[-1][2]) if t else 0.0
    m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", err)
    w, h = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
    return d, w, h, "Audio:" in err


def cuts(path):
    """Cut / scene-change times. The threshold adapts to the video: a talking-head film needs a big change, a
    motion-graphics reel on a white stage changes with small ones (new card, new text block)."""
    err = _ff(["-i", path, "-an", "-vf", "fps=15,scale=240:-2,select='gte(scene,0)',metadata=print:key=lavfi.scene_score",
               "-f", "null", "-"]).stderr
    ts = [float(x) for x in re.findall(r"pts_time:([\d.]+)", err)]
    sc = [float(x) for x in re.findall(r"lavfi.scene_score=([\d.]+)", err)]
    pairs = list(zip(ts, sc))
    if not pairs:
        return []
    srt = sorted(v for _, v in pairs)
    thr = max(0.06, min(0.30, srt[int(len(srt) * 0.97)]))  # roughly the strongest 3% of changes, within sane limits
    out = []
    for i, (t, v) in enumerate(pairs):
        if v >= thr and v >= max(x for _, x in pairs[max(0, i - 2): i + 3]):  # a local peak, not a slow fade
            if not out or t - out[-1] > 0.35:
                out.append(round(t, 2))
    return out


def motion(path, shots, fps=6):
    """Per shot: zoom % per second (+ in / - out) and pan (% of the frame width per second)."""
    import numpy as np
    import cv2
    ff, env = _tools()
    W, H = 180, 320
    p = subprocess.Popen([ff, "-loglevel", "error", "-i", path, "-an", "-vf", "fps=%d,scale=%d:%d" % (fps, W, H), "-f", "rawvideo",
                          "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE, env=env)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    rx, ry = xs - W / 2, ys - H / 2
    r2 = rx * rx + ry * ry + 1e-3
    prev, i, per = None, 0, [[] for _ in shots]
    bounds = [(a, b) for a, b in shots]
    while True:
        buf = p.stdout.read(W * H)
        if len(buf) < W * H:
            break
        cur = np.frombuffer(buf, np.uint8).reshape(H, W)
        t = i / fps
        k = next((n for n, (a, b) in enumerate(bounds) if a + 0.15 <= t < b - 0.05), None)
        if prev is not None and k is not None:
            fl = cv2.calcOpticalFlowFarneback(prev, cur, None, 0.5, 3, 13, 3, 5, 1.1, 0)
            fx, fy = fl[..., 0], fl[..., 1]
            mask = r2 > (0.08 * W) ** 2
            scale = float(np.median((fx * rx + fy * ry)[mask] / r2[mask]))  # relative size change per frame
            per[k].append((scale, float(np.median(fx)), float(np.median(fy))))
        prev = cur
        i += 1
    p.wait()
    out = []
    for (a, b), v in zip(bounds, per):
        if not v:
            out.append({"from": a, "to": b, "kind": "static", "zoom": 0.0, "pan": 0.0})
            continue
        z = sum(x[0] for x in v) / len(v) * fps * 100  # % per second
        px = sum(x[1] for x in v) / len(v) * fps / W * 100
        py = sum(x[2] for x in v) / len(v) * fps / H * 100
        pan = (px * px + py * py) ** 0.5
        kind = "zoom in" if z > 2.5 else "zoom out" if z < -2.5 else "pan" if pan > 4 else "static"
        out.append({"from": a, "to": b, "kind": kind, "zoom": round(z, 1), "pan": round(pan, 1)})
    return out


def sound(path, cut_times):
    """Sound hits (onsets), how many cuts have one, and loudness."""
    import numpy as np
    ff, env = _tools()
    p = subprocess.run([ff, "-loglevel", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                       env=env, capture_output=True)
    x = np.frombuffer(p.stdout, np.float32)
    if len(x) < 16000:
        return {"audio": False}
    n, hop = 1024, 256
    frames = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    mag = np.abs(np.fft.rfft(frames, axis=1))
    flux = np.maximum(0, np.diff(np.log1p(mag), axis=0)).sum(axis=1)
    flux = (flux - np.median(flux)) / (np.std(flux) + 1e-6)
    peaks = [i for i in range(1, len(flux) - 1) if flux[i] > 3.0 and flux[i] >= flux[i - 1] and flux[i] >= flux[i + 1]]
    times, last = [], -1
    for i in peaks:
        t = (i + 1) * hop / 16000.0
        if t - last > 0.12:
            times.append(round(t, 2))
            last = t
    on_cut = sum(1 for c in cut_times if any(abs(c - t) < 0.12 for t in times))
    lu = re.findall(r"I:\s+(-?[\d.]+) LUFS", _ff(["-i", path, "-vn", "-af", "ebur128", "-f", "null", "-"]).stderr)
    return {"audio": True, "hits": len(times), "hits_per_10s": round(10 * len(times) / (len(x) / 16000.0), 1),
            "cuts_with_sound": on_cut, "loudness": float(lu[-1]) if lu else None}


GEMINI_PROMPT = """You are studying a REFERENCE video so a new video can be edited the same way (same editing language, not a
copy of its content). You get frames from across it, in time order (with their times), and its full audio. Measured:
%s

Return JSON:
{"summary": "4-6 sentences: the editing style in plain words: pace, energy, how the frame is used",
 "layout": "where the main subject, B-roll/cards, captions and graphics sit; what fills the frame",
 "captions": {"present": true|false, "position": "top|upper|middle|lower|bottom", "y": 0.0-1.0 (centre of the caption block as a share of the height),
              "size": "small|medium|large|huge", "font": "sans|rounded|serif|mono|condensed|handwritten", "weight": "regular|bold|black",
              "case": "normal|upper", "color": "#hex", "highlight": "#hex or empty (the colour of the word being spoken/emphasised)",
              "box": "#hex background or empty", "stroke": "#hex outline or empty", "words": 1-8 (words shown at a time),
              "animation": "pop|fade|slide|typewriter|karaoke|none"},
 "transitions": "how shots change (hard cut, whip, zoom, slide, flash...) and how often each",
 "motion": "how things move: punch-in zooms on cuts, slow zoom in/out, shake, pans, how text and graphics enter",
 "graphics": "kinds of on-screen graphics (stickers, emoji, icons, arrows, cards, progress bars, highlights...) and their look",
 "colors": ["#hex", "#hex", "#hex"],
 "music": {"present": true|false, "feel": "", "level": "under the voice|loud|none"},
 "sfx": [{"type": "whoosh|pop|ting|click|impact|riser|swipe|camera|typing|ding|bass drop|glitch|other", "where": "on cuts|on text|on zooms|on key words|..."}],
 "voice": "how the voice is treated (fast cuts between sentences, no pauses, effects)"}"""


def study(path, step=None, gemini=None):
    """The full profile of a reference video."""
    step = step or (lambda s: None)
    step("Watching your reference video: cuts, zooms and sounds")
    d, w, h, has_audio = duration(path)
    ct = [c for c in cuts(path) if 0.2 < c < d - 0.2]
    edges = [0.0] + ct + [d]
    shots = list(zip(edges[:-1], edges[1:]))
    lens = sorted(b - a for a, b in shots)
    prof = {"file": os.path.basename(path), "duration": round(d, 1), "size": [w, h], "cuts": ct,
            "shots": len(shots), "avg_shot": round(d / max(1, len(shots)), 2), "median_shot": round(lens[len(lens) // 2], 2) if lens else d,
            "cuts_per_10s": round(10 * len(ct) / max(1, d), 1)}
    try:
        mv = motion(path, shots)
        prof["motion_shots"] = mv
        kinds = {}
        for m in mv:
            kinds[m["kind"]] = kinds.get(m["kind"], 0) + 1
        prof["motion_mix"] = kinds
        zi = [m["zoom"] for m in mv if m["kind"] == "zoom in"]
        zo = [m["zoom"] for m in mv if m["kind"] == "zoom out"]
        prof["zoom_in_speed"] = round(sum(zi) / len(zi), 1) if zi else 0
        prof["zoom_out_speed"] = round(sum(zo) / len(zo), 1) if zo else 0
    except Exception as e:
        prof["motion_error"] = str(e)[:100]
    if has_audio:
        try:
            prof["sound"] = sound(path, ct)
        except Exception as e:
            prof["sound"] = {"audio": True, "error": str(e)[:100]}
    gemini = gemini if gemini is not None else _gemini()
    if gemini:
        step("Gemini is watching and listening to the reference")
        try:
            prof["seen"] = _ask_gemini(gemini, path, d, ct, prof, has_audio)
        except Exception as e:
            step("Gemini couldn't study the reference (%s); using the measurements only" % str(e)[:100])
    return prof


def _gemini():
    try:
        from . import gemini
        return gemini if gemini.get_key() else None
    except Exception:
        return None


def _ask_gemini(gemini, path, d, ct, prof, has_audio):
    ff, env = _tools()
    marks = []
    for k in range(12):  # frames in the middle of shots where possible (captions and graphics settled)
        marks.append(d * (k + 0.5) / 12)
    parts, lines = [], []
    with tempfile.TemporaryDirectory() as tmp:
        for k, t in enumerate(marks):
            jp = os.path.join(tmp, "f%d.jpg" % k)
            subprocess.run([ff, "-v", "error", "-y", "-ss", "%.2f" % t, "-i", path, "-frames:v", "1", "-vf", "scale=480:-2", "-q:v", "4", jp],
                           env=env, capture_output=True)
            if os.path.exists(jp):
                parts.append(("image/jpeg", base64.b64encode(open(jp, "rb").read()).decode()))
                lines.append("frame %d at %.1f s" % (len(parts), t))
        if has_audio:
            mp3 = os.path.join(tmp, "a.mp3")
            subprocess.run([ff, "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", "16000", "-b:a", "32k", mp3], env=env, capture_output=True)
            if os.path.exists(mp3):
                parts.append(("audio/mp3", base64.b64encode(open(mp3, "rb").read()).decode()))
    measured = json.dumps({k: prof[k] for k in ("duration", "shots", "avg_shot", "cuts_per_10s", "motion_mix", "zoom_in_speed",
                                                "zoom_out_speed", "sound") if k in prof})
    raw = gemini.generate(GEMINI_PROMPT % measured + "\nFRAMES: " + "; ".join(lines), 0.3, json_mode=True, images=parts)
    return json.loads(raw[raw.find("{"): raw.rfind("}") + 1])


def instructions(prof):
    """The profile as editing instructions for the planner."""
    if not prof:
        return ""
    s = prof.get("seen") or {}
    mix = prof.get("motion_mix") or {}
    snd = prof.get("sound") or {}
    lines = ["REFERENCE VIDEO (%s): edit in the same language, never copy its content." % prof.get("file", ""),
             "- Pace: %s cuts per 10 s; a shot lasts %.1f s on average (median %.1f s). Match this rhythm." % (
                 prof.get("cuts_per_10s"), prof.get("avg_shot", 0), prof.get("median_shot", 0)),
             "- Camera motion in its shots: %s; zoom-ins run about %s%%/s, zoom-outs about %s%%/s." % (
                 ", ".join("%s %d" % kv for kv in mix.items()) or "unknown", prof.get("zoom_in_speed"), prof.get("zoom_out_speed"))]
    if snd.get("audio"):
        lines.append("- Sound hits: about %s per 10 s; %d of %d cuts have a sound on them; loudness %s LUFS." % (
            snd.get("hits_per_10s"), snd.get("cuts_with_sound", 0), len(prof.get("cuts", [])), snd.get("loudness")))
    for k in ("summary", "layout", "transitions", "motion", "graphics", "voice"):
        if s.get(k):
            lines.append("- %s: %s" % (k.title(), s[k]))
    if s.get("captions"):
        lines.append("- Captions: %s" % json.dumps(s["captions"]))
    if s.get("music"):
        lines.append("- Music: %s" % json.dumps(s["music"]))
    if s.get("sfx"):
        lines.append("- Sound effects: %s" % "; ".join("%s %s" % (x.get("type", ""), x.get("where", "")) for x in s["sfx"] if isinstance(x, dict)))
    return "\n".join(lines)
