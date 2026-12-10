"""OPEN: Greenday's pure video editor. No brands, no house style, no rules: it does what the owner asks with what is in
the folder, the way Claude would if he sent everything over.

  1. intake      every file, by what it really is (talking head / cut-out / screen recording / clip / voice / music /
                 picture / notes / reference); he can name roles in the request ("use X as background")
  2. understand  IF there is speech: pauses cut (unless he says keep them), what is said per piece;
                 IF pictures/clips: Gemini looks at each one; IF notes: read; IF a reference: refscan measures its cuts,
                 zooms and sound hits and Gemini watches/listens for captions, transitions, motion, music and SFX
  3. plan        Gemini writes a timeline (layers, boxes, entrances, zooms, captions, sound effects) from his brief, the
                 media, the speech and the reference. Saved as plan.md; he says "go" (or changes something) first.
  4. render      Remotion composition "Studio" renders the timeline at any size; the speaker is a transparent video
                 layer (own alpha or background removal) — then loudness master → "<title> - OPEN.mp4" in the folder.
Work files: <folder>/.greenday/studio/."""
import base64
import glob
import json
import math
import os
import re
import shutil
import subprocess
import time

FPS = 30
SIZES = {"9:16": (1080, 1920), "16:9": (1920, 1080), "1:1": (1080, 1080), "4:5": (1080, 1350)}
VID = (".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi")
AUD = (".mp3", ".wav", ".m4a", ".aac", ".aiff", ".aif", ".caf", ".ogg", ".flac")
IMG = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".gif")
DOC = (".txt", ".md", ".docx")
SFX = {"whoosh": "whoosh", "swipe": "whoosh", "whip": "whoosh", "riser": "whoosh_big", "whoosh_big": "whoosh_big",
       "pop": "ting_high", "ting": "ting", "ding": "ting", "ting_double": "ting_double", "ting_low": "ting_low", "ting_high": "ting_high",
       "click": "click", "typing": "click", "camera": "click", "glitch": "click",
       "impact": "impact", "boom": "impact", "bass drop": "impact", "hit": "impact"}
GLYPHS = ("check close plus minus arrowRight arrowLeft arrowUp arrowDown chevronRight play pause search link copy code terminal "
          "lock unlock star heart bolt globe chat user mail bell sliders home download upload image video mic speaker chart "
          "trendUp dollar calendar clock shield warning info sparkles chip folder file eye pin bag bank phone pulse quote menu "
          "flag").split()  # exactly the icon set's names (shared/matte/Icons.tsx)


def _z():
    from . import zedit
    return zedit


def _v():
    from . import video
    return video


def _ff():
    return _v()._which("ffmpeg") or "ffmpeg"


def _run(cmd, label, timeout=7200):
    p = subprocess.run(cmd, env=_v()._env(), capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError("%s failed: %s" % (label, (p.stderr or p.stdout)[-400:]))
    return p


def _gem():
    from . import gemini
    return gemini


# ───────────── 1. intake ─────────────

def _doc_text(path):
    if path.lower().endswith(".docx"):
        import zipfile
        import xml.etree.ElementTree as ET
        try:
            root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
            paras = []
            for p in root.iter():
                if p.tag.endswith("}p"):
                    t = "".join(x.text or "" for x in p.iter() if x.tag.endswith("}t"))
                    if t.strip():
                        paras.append(t.strip())
            return "\n".join(paras)
        except Exception:
            return ""
    try:
        return open(path, errors="ignore").read()
    except Exception:
        return ""


def intake(folder, ask, work):
    """Every usable file in the folder with what it is."""
    from . import reference
    z = _z()
    items, low = [], (ask or "").lower()
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if f.startswith(".") or not os.path.isfile(p) or f.endswith(" - OPEN.mp4") or f.endswith(" - edited.mp4"):
            continue
        ext = os.path.splitext(f)[1].lower()
        stem = os.path.splitext(f)[0].lower()
        named_ref = reference.is_reference(f) or (len(stem) > 3 and re.search(r"%s[^.]{0,40}\b(as|for)\s+(a\s+|the\s+)?(reference|style|inspiration)" % re.escape(stem), low))
        it = {"name": f, "path": p}
        if ext in VID:
            info = z.probe(p)
            if not info["w"] or os.path.getsize(p) < 10000:
                continue  # broken or empty
            it.update(info, kind="video")
            it = z._fixed(it, folder) if it["duration"] <= 0 else it
        elif ext in AUD:
            it.update(z.probe(p), kind="audio")
        elif ext in IMG:
            it.update(kind="image")
        elif ext in DOC:
            if "brief" in stem or "script" in stem or "notes" in stem or "voice" in stem or ext != ".docx" or True:
                it.update(kind="doc", text=_doc_text(p)[:12000])
        else:
            continue
        if named_ref and it["kind"] in ("video", "image"):
            it["role"] = "reference"
        items.append(it)
    _roles(items, low)
    return items


def _roles(items, low):
    vids = [i for i in items if i["kind"] == "video" and i.get("role") != "reference"]
    tag = lambda i, words: any(w in i["name"].lower() for w in words)
    said = lambda i: len(os.path.splitext(i["name"])[0]) > 3 and os.path.splitext(i["name"])[0].lower() in low
    head = None
    for i in vids:  # he named it as the talking head
        if said(i) and re.search(re.escape(os.path.splitext(i["name"])[0].lower()) + r"[^.]{0,60}(talking|head|speaker|me\b|face|presenter|main)", low):
            head = i
    if not head:
        cand = [i for i in vids if i["audio"] and (i.get("alpha") or tag(i, ("me", "talk", "face", "head", "main", "selfie", "cam", "auracut", "outlined", "cutout", "speaker")))
                and not tag(i, ("screen", "record", "broll", "b-roll"))]
        cand = cand or [i for i in vids if i["audio"] and i["h"] > i["w"] and not tag(i, ("screen", "record"))]
        if cand:
            head = max(cand, key=lambda i: (bool(i.get("alpha")), i["duration"]))
    for i in vids:
        if i is head:
            i["role"] = "head"
        elif tag(i, ("screen", "record", "capture", "tutorial", "demo")) or (i["w"] > i["h"] * 1.3 and not i["audio"]):
            i["role"] = "screen"
        elif tag(i, ("final", "output", "result", "reveal")):
            i["role"] = "final"
        else:
            i["role"] = "clip"
        if said(i) and re.search(re.escape(os.path.splitext(i["name"])[0].lower()) + r"[^.]{0,40}background", low):
            i["role"] = "background"
    auds = [i for i in items if i["kind"] == "audio"]
    for i in auds:
        i["role"] = "music" if tag(i, ("music", "bgm", "song", "beat", "track", "instrumental")) or re.search(
            re.escape(os.path.splitext(i["name"])[0].lower()) + r"[^.]{0,30}(music|background)", low) else "voice"
    for i in items:
        if i["kind"] == "image" and i.get("role") != "reference":
            i["role"] = "background" if said(i) and re.search(re.escape(os.path.splitext(i["name"])[0].lower()) + r"[^.]{0,40}background", low) else "picture"
        if i["kind"] == "doc":
            i["role"] = "notes"


# ───────────── 2. understand ─────────────

def keep_pauses(ask):
    return bool(re.search(r"\b(keep|don'?t cut|do not cut|no jump ?cuts?|leave)\b[^.]{0,20}\b(pauses?|silence|gaps|as it is|original)", ask or "", re.I))


def speech_cut(src, work, keep, step, alpha=False):
    """The speech with pauses cut (or not): cut video (when src is a video), its alpha, and the voice wav.
    Returns (pieces in edited time, cut video or None, alpha or None, voice wav)."""
    z = _z()
    info = z.probe(src)
    dur = info["duration"]
    segs = [(0.0, dur)] if keep else z.keep_segments(z.silences(src, dur), dur)
    stamp = {"src": src, "m": os.path.getmtime(src), "segs": segs, "alpha": alpha}
    sig = os.path.join(work, "cut.json")
    is_video = bool(info["w"])
    cut, alp, voice = os.path.join(work, "cut.mp4"), os.path.join(work, "cut_alpha.mkv"), os.path.join(work, "voice.wav")
    try:
        if json.load(open(sig)) == json.loads(json.dumps(stamp)) and os.path.exists(voice):
            return _pieces(src, segs, work, step), (cut if is_video else None), (alp if alpha and os.path.exists(alp) else None), voice
    except Exception:
        pass
    step("Cutting out the pauses (%d pieces)" % len(segs) if not keep else "Keeping the speech as recorded")
    vf, af, cat = [], [], []
    long_side = 1920
    for i, (a, b) in enumerate(segs):
        if is_video:
            vf.append("[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,fps=%d,scale='if(gt(iw,ih),min(%d,iw),-2)':'if(gt(iw,ih),-2,min(%d,ih))',setsar=1[v%d]"
                      % (a, b, FPS, long_side, long_side, i))
            if alpha:
                vf.append("[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS,fps=%d,format=yuva420p,alphaextract,"
                          "scale='if(gt(iw,ih),min(%d,iw),-2)':'if(gt(iw,ih),-2,min(%d,ih))'[m%d]" % (a, b, FPS, long_side, long_side, i))
        af.append("[0:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st=%.3f:d=0.008[a%d]"
                  % (a, b, max(0, b - a - 0.008), i))
    n = len(segs)
    graph = ";".join(vf + af)
    if is_video:
        graph += ";" + "".join("[v%d][a%d]" % (i, i) for i in range(n)) + "concat=n=%d:v=1:a=1[v][a]" % n
        if alpha:
            graph += ";" + "".join("[m%d]" % i for i in range(n)) + "concat=n=%d:v=1:a=0[mm]" % n
    else:
        graph += ";" + "".join("[a%d]" % i for i in range(n)) + "concat=n=%d:v=0:a=1[a]" % n
    graph += ";[a]highpass=f=80,lowpass=f=14000,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=4[ac]"
    gfile = os.path.join(work, "cut.graph")
    open(gfile, "w").write(graph)
    dec = ["-c:v", "libvpx-vp9"] if alpha and "vp9" in z._codec(src) else []
    cmd = [_ff(), "-loglevel", "error", "-y"] + dec + ["-i", src, "-filter_complex_script", gfile]
    if is_video:
        cmd += ["-map", "[v]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", cut]
        if alpha:
            cmd += ["-map", "[mm]", "-c:v", "ffv1", "-pix_fmt", "gray", alp]
    cmd += ["-map", "[ac]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", voice]
    _run(cmd, "cutting")
    json.dump(stamp, open(sig, "w"))
    return _pieces(src, segs, work, step), (cut if is_video else None), (alp if alpha else None), voice


def _pieces(src, segs, work, step):
    out, t = [], 0.0
    for i, (a, b) in enumerate(segs):
        out.append({"i": i, "t0": round(t, 3), "t1": round(t + (b - a), 3)})
        t += b - a
    return out


def transcribe(voice, pieces, work, step):
    """What is said in each piece: the words as spoken + English. Gemini listens; Groq Whisper as the backup."""
    from . import groq
    cache = os.path.join(work, "speech.json")
    key = [voice, os.path.getmtime(voice), len(pieces)]
    try:
        c = json.load(open(cache))
        if c["key"] == key:
            return c["pieces"]
    except Exception:
        pass
    mp3 = os.path.join(work, "listen.mp3")
    _run([_ff(), "-loglevel", "error", "-y", "-i", voice, "-ac", "1", "-ar", "16000", "-b:a", "32k", mp3], "audio")
    times = "\n".join("%d: %.2f-%.2f s" % (p["i"], p["t0"], p["t1"]) for p in pieces)
    prompt = ("Listen to this speech. For every piece below (times in the audio) write "
              "exactly what is said and its English meaning. Return JSON {\"pieces\": [{\"i\": n, \"said\": \"as spoken\", "
              "\"english\": \"English\"}]}.\nPIECES:\n" + times)
    why = []
    g = _gem()
    if g.get_key():
        for lite in (False, True):
            step("Listening to the speech (Gemini%s)" % (" Flash-Lite" if lite else ""))
            try:
                raw = g.generate(prompt, 0.2, json_mode=True, lite=lite,
                                 images=[("audio/mp3", base64.b64encode(open(mp3, "rb").read()).decode())])
                got = json.loads(raw[raw.find("{"): raw.rfind("}") + 1]).get("pieces") or []
                by = {int(x.get("i", -1)): x for x in got if isinstance(x, dict)}
                res = [dict(p, said=str(by.get(p["i"], {}).get("said", "")), english=str(by.get(p["i"], {}).get("english", ""))) for p in pieces]
                if sum(1 for r in res if r["english"]) >= len(res) * 0.5:
                    json.dump({"key": key, "pieces": res}, open(cache, "w"), indent=1, ensure_ascii=False)
                    return res
                why.append("Gemini returned too little text")
            except Exception as e:
                why.append("Gemini: %s" % str(e)[:150])
                step("Gemini couldn't listen (%s)" % str(e)[:120])
    else:
        why.append("Gemini: no key found in the Keychain")
    if groq.has_key():
        step("Translating the speech (Groq Whisper)")
        try:
            segs = groq.translate_audio(mp3)
            res = []
            for p in pieces:
                txt = " ".join(s["text"] for s in segs if s["end"] > p["t0"] + 0.05 and s["start"] < p["t1"] - 0.05)
                res.append(dict(p, said=txt, english=txt))
            json.dump({"key": key, "pieces": res}, open(cache, "w"), indent=1, ensure_ascii=False)
            return res
        except Exception as e:
            why.append("Groq: %s" % str(e)[:150])
    else:
        why.append("Groq: no key")
    raise RuntimeError("I couldn't understand the speech. " + " | ".join(why))


def look_at(items, work, step):
    """Gemini describes every picture and clip (cached): what it shows, any readable text, the best moment."""
    g = _gem()
    cache_p = os.path.join(work, "looked.json")
    try:
        cache = json.load(open(cache_p))
    except Exception:
        cache = {}
    todo = [i for i in items if i["kind"] in ("image", "video") and i.get("role") not in ("head", "reference")]
    if not g.get_key():
        for i in todo:
            i["about"] = cache.get(i["name"], {}).get("about", "")
        return
    for i in todo:
        k = "%s|%s" % (i["name"], os.path.getmtime(i["path"]))
        if cache.get(i["name"], {}).get("k") == k:
            i["about"] = cache[i["name"]]["about"]
            continue
        step("Looking at %s" % i["name"])
        pics, marks = [], []
        tmp = os.path.join(work, "look")
        os.makedirs(tmp, exist_ok=True)
        if i["kind"] == "image":
            jp = os.path.join(tmp, "img.jpg")
            _run([_ff(), "-loglevel", "error", "-y", "-i", i["path"], "-vf", "scale='min(1024,iw)':-2", "-frames:v", "1", jp], "picture")
            pics.append(("image/jpeg", base64.b64encode(open(jp, "rb").read()).decode()))
        else:
            d = i["duration"] or 1
            for k2 in range(6):
                t = d * (k2 + 0.5) / 6
                jp = os.path.join(tmp, "v%d.jpg" % k2)
                _run([_ff(), "-loglevel", "error", "-y", "-ss", "%.2f" % t, "-i", i["path"], "-frames:v", "1", "-vf", "scale=640:-2", jp], "frame")
                if os.path.exists(jp):
                    pics.append(("image/jpeg", base64.b64encode(open(jp, "rb").read()).decode()))
                    marks.append("%.1f s" % t)
        prompt = ("Describe this %s for a video editor in 2-4 short sentences: what it shows, any readable text or headings, "
                  "and %s. Plain text." % ("picture" if i["kind"] == "image" else "clip (frames at %s)" % ", ".join(marks),
                                           "what part of it is most useful" if i["kind"] == "image" else "which seconds show what"))
        try:
            i["about"] = g.generate(prompt, 0.2, images=pics, lite=True).strip()[:600]
        except Exception as e:
            i["about"] = ""
            step("Couldn't look at %s (%s)" % (i["name"], str(e)[:80]))
        cache[i["name"]] = {"k": k, "about": i["about"]}
    json.dump(cache, open(cache_p, "w"), indent=1, ensure_ascii=False)


def study_references(items, folder, ask, work, step):
    from . import refscan, reference
    out = []
    for i in items:
        if i.get("role") != "reference":
            continue
        cache = os.path.join(work, "ref_%s.json" % re.sub(r"\W+", "_", i["name"]))
        k = [i["name"], os.path.getmtime(i["path"])]
        try:
            c = json.load(open(cache))
            if c["k"] == k:
                out.append(c["text"])
                continue
        except Exception:
            pass
        if i["kind"] == "video":
            prof = refscan.study(i["path"], step)
            text = refscan.instructions(prof)
            i["profile"] = prof
        else:
            text = reference.note(reference.study(folder, i["name"] + " as reference", step))
        json.dump({"k": k, "text": text}, open(cache, "w"), indent=1, ensure_ascii=False)
        out.append(text)
    return "\n\n".join(t for t in out if t)


# ───────────── 3. plan ─────────────

PLAN_PROMPT = """You are a top short-form video editor. the owner sent you everything below and told you what he wants. Do EXACTLY
what he asks; where he says nothing, make the choices a great editor would, guided by his reference if there is one. No house
style, no brand rules. Never invent facts, prices or captions he didn't say; on-screen text comes from his speech, his
notes or what is visible in his media.

HIS REQUEST (highest priority, follow every detail: sizes, positions, what goes where, what to avoid):
%s

OUTPUT: %s (%dx%d), 30 fps. Total length: %s.

FILES (name · role · details · what it shows):
%s

%s

%s

Plan the whole video as a timeline. Positions are boxes [x, y, w, h] as fractions of the frame (0-1, from the top-left).
Return JSON:
{"title": "short title",
 "notes": "3-6 sentences: what you understood and the main choices (mention anything you could not do)",
 "background": {"color": "#hex"} or {"media": "file name", "blur": 0-40, "dim": 0-0.8, "start": seconds},
 "speaker": {"show": true|false, "cutout": true|false (background removed), "box": [x,y,w,h], "fit": "contain"|"cover",
             "shadow": true|false, "front": false (true = over the graphics),
             "zooms": [{"t": seconds, "scale": 1.0-1.4, "len": seconds (0.15 = a punch, 1-4 = slow)}]},
 "layers": [{"t0": s, "t1": s, "type": "media"|"text"|"icons"|"emoji",
             "media": "file name", "start": seconds into that file, "volume": 0-1 (0 unless its sound is wanted),
             "box": [x,y,w,h], "fit": "contain"|"cover", "radius": 0-0.08, "shadow": true|false, "frame": "none"|"card"|"window"|"phone",
             "in": "pop"|"fade"|"slide_up"|"slide_down"|"slide_left"|"slide_right"|"zoom"|"tilt"|"none",
             "out": "fade"|"pop"|"slide_down"|"slide_up"|"slide_left"|"slide_right"|"zoom"|"none",
             "zoom": {"from": 1.0, "to": 1.15} (slow zoom over the layer) or null,
             "text": "text", "style": {"size": 0.02-0.12 (of the frame height), "color": "#hex", "weight": 400-900,
                      "font": "sans|rounded|serif|mono|condensed", "case": "normal|upper", "box": "#hex or empty",
                      "highlight": "#hex or empty", "align": "center|left"},
             "icons": [{"glyph": one of GLYPHS, "label": "1-2 words", "color": "#hex"}],
             "emoji": "one emoji", "front": true|false}],
 "captions": {"on": true|false, "y": 0-1 (centre), "size": 0.02-0.08, "words": 1-8, "color": "#hex", "highlight": "#hex or empty",
              "box": "#hex or empty", "stroke": "#hex or empty", "case": "normal|upper", "font": "sans|rounded|serif|mono|condensed",
              "weight": 400-900, "animation": "pop|karaoke|fade|none"},
 "sfx": [{"t": seconds, "type": "whoosh|whoosh_big|pop|ting|ting_double|click|impact", "volume": 0.1-0.8}],
 "music": null or {"media": "file name", "volume": 0.05-0.4}}
GLYPHS: %s
Rules of craft (a weak plan is rejected):
- CAPTIONS ALREADY SHOW EVERY SPOKEN WORD. Never put the transcript or whole sentences in a text layer. A text layer is
  a short headline or keyword only: 1-5 words, the idea of that moment ("ONE ECOSYSTEM", "Free courses").
- The video is never visually still: above the speaker there is always something, and a NEW visual (a media card, an icon
  row, a keyword, an emoji, a different part of the screen recording) appears at least every %.1f seconds.
- No layer lasts longer than 8 seconds. Long material is split into several layers.
- Reuse the media: show the screen recording many times, each time at the "start" second whose content matches what is
  being said; show each picture when it is talked about; zoom slowly into the part that matters.
- Lists and features → an icon row (3-4 icons with 1-2 word labels). Numbers → a big keyword. Emotions → an emoji.
- Land each visual on the words (SPEECH times). Add a sound effect on each new visual (whoosh for media, pop/ting for icons
  and keywords, impact for the big moments) and a speaker punch-in zoom at each new section.
- Layers never cover the speaker's face unless asked; text keeps a 5%% margin from the frame edge; all times inside the
  video length; match the reference's rhythm, zooms, captions and sound effects when there is one; no music unless he
  gave a music file."""


def _files_txt(items):
    lines = []
    for i in items:
        det = []
        if i["kind"] in ("video", "audio") and i.get("duration"):
            det.append("%.1f s" % i["duration"])
        if i.get("w"):
            det.append("%dx%d" % (i["w"], i["h"]))
        if i.get("audio") and i["kind"] == "video":
            det.append("has sound")
        if i.get("alpha"):
            det.append("transparent background (already cut out)")
        about = (" · " + i["about"]) if i.get("about") else ""
        if i["kind"] == "doc":
            about = " · text:\n" + (i.get("text") or "")[:3000]
        lines.append("- %s · %s · %s%s" % (i["name"], i.get("role", i["kind"]), ", ".join(det), about))
    return "\n".join(lines) or "(none)"


def plan(ask, items, speech, ref_text, size, total, work, step):
    w, h = SIZES[size]
    sp = ("SPEECH (edited timeline; seconds; what is said · English):\n" +
          "\n".join("%d: %.2f-%.2f · %s · %s" % (p["i"], p["t0"], p["t1"], p.get("said", ""), p.get("english", "")) for p in speech)) \
        if speech else "SPEECH: none (no voice in the folder)."
    length = "%.1f s (the edited speech)" % total if total else "your choice from the request and the media (say it in notes)"
    m = re.search(r"a shot lasts ([\d.]+) s on average", ref_text or "")
    every = max(1.5, min(5.0, float(m.group(1)))) if m else 3.0  # the reference's rhythm, else a new visual every ~3 s
    prompt = PLAN_PROMPT % (ask or "(no instructions: make the best edit of this material)", size, w, h, length, _files_txt(items),
                            sp, ref_text or "REFERENCE: none.", " ".join(GLYPHS), every)
    step("Planning the edit")
    tl = _ask_plan(prompt, step)
    probs = check(tl, total, every)
    if probs:  # one more go with the problems spelled out
        step("Improving the plan (%s)" % probs[0][:80])
        better = _ask_plan(prompt + "\n\nYOUR LAST PLAN WAS REJECTED:\n- " + "\n- ".join(probs) +
                           "\nWrite the whole plan again and fix all of these.", step)
        if len(check(better, total, every)) < len(probs):
            tl = better
    return tl


def _ask_plan(prompt, step):
    g = _gem()
    from . import rules
    with rules.quiet():  # OPEN: no standing rules, no brand
        if g.get_key():
            for lite in (False, True):
                try:
                    raw = g.generate(prompt, 0.4, json_mode=True, lite=lite)
                    return json.loads(raw[raw.find("{"): raw.rfind("}") + 1])
                except Exception as e:
                    step("Planning with Gemini failed (%s)" % str(e)[:100])
        from . import groq
        if groq.has_key():
            raw = groq.generate(prompt, 0.4, json_mode=True)
            return json.loads(raw[raw.find("{"): raw.rfind("}") + 1])
    raise RuntimeError("Planning needs Gemini or Groq (connect one in Settings).")


def check(tl, total, every):
    """What makes a plan weak: transcript pasted as text, long static layers, empty stretches, too few visuals."""
    probs, layers = [], [l for l in (tl.get("layers") or []) if isinstance(l, dict)]
    long_text = [l for l in layers if l.get("type") == "text" and len(str(l.get("text") or "").split()) > 6]
    if long_text:
        probs.append("%d text layers are sentences (e.g. \"%s\"); captions already show the speech, so text layers must be 1-5 word headlines"
                     % (len(long_text), str(long_text[0].get("text"))[:60]))
    longs = [l for l in layers if float(l.get("t1") or 0) - float(l.get("t0") or 0) > 9]
    if longs:
        probs.append("%d layers last longer than 8 s; split them" % len(longs))
    if total:
        need = int(total / (every * 1.6))
        vis = [l for l in layers if l.get("type") in ("media", "icons", "emoji", "text")]
        if len(vis) < need:
            probs.append("only %d visuals for a %.0f s video; it needs at least %d (a new one every ~%.0f s)" % (len(vis), total, need, every))
        spans = sorted((float(l.get("t0") or 0), float(l.get("t1") or 0)) for l in vis if float(l.get("t1") or 0) - float(l.get("t0") or 0) <= 9)
        t, gaps = 0.0, []
        for a, b in spans:
            if a - t > every * 2:
                gaps.append("%.0f-%.0f s" % (t, a))
            t = max(t, b)
        if total - t > every * 2:
            gaps.append("%.0f-%.0f s" % (t, total))
        if gaps:
            probs.append("nothing new on screen at %s" % ", ".join(gaps[:6]))
    return probs


def revise(old, change, items, speech, step):
    step("Changing the plan: %s" % change[:80])
    g = _gem()
    prompt = ("This is the timeline JSON of a video edit. Apply ONLY this change from the owner and return the whole JSON in the "
              "same format, everything else identical.\nCHANGE: %s\n\nFILES:\n%s\n\nSPEECH:\n%s\n\nTIMELINE:\n%s"
              % (change, _files_txt(items), "\n".join("%d: %.2f-%.2f %s" % (p["i"], p["t0"], p["t1"], p.get("english", "")) for p in speech),
                 json.dumps(old, ensure_ascii=False)))
    from . import rules
    with rules.quiet():
        raw = g.generate(prompt, 0.2, json_mode=True)
    return json.loads(raw[raw.find("{"): raw.rfind("}") + 1])


# ───────────── layout + render data ─────────────

def _box(b, default):
    try:
        x, y, w, h = [max(0.0, min(1.0, float(v))) for v in b][:4]
        if w > 0.02 and h > 0.02:
            return [x, y, min(w, 1 - x) if x + w > 1.0001 else w, min(h, 1 - y) if y + h > 1.0001 else h]
    except Exception:
        pass
    return default


def _hex(c, d=""):
    return c if isinstance(c, str) and re.match(r"^#[0-9A-Fa-f]{6,8}$", c) else d


def _media_pub(item, project, key, step, alpha=None):
    """Copy a file into public/studio (videos re-encoded at 30 fps, long side ≤ 1920; a cut-out → transparent WebM)."""
    d = os.path.join(project, "public", "studio")
    os.makedirs(d, exist_ok=True)
    stem = re.sub(r"[^\w-]+", "-", key).strip("-").lower()[:40] or "m"
    src = item if isinstance(item, str) else item["path"]
    if src.lower().endswith(IMG):
        out = os.path.join(d, stem + ".png")
        _run([_ff(), "-loglevel", "error", "-y", "-i", src, "-vf", "scale='min(2000,iw)':-2", "-frames:v", "1", out], "picture")
        return "studio/" + os.path.basename(out)
    if alpha:  # colour + matte → a transparent WebM Remotion can layer
        out = os.path.join(d, stem + ".webm")
        if not (os.path.exists(out) and os.path.getmtime(out) > max(os.path.getmtime(src), os.path.getmtime(alpha))):
            step("Preparing your cut-out")
            _run([_ff(), "-loglevel", "error", "-y", "-i", src, "-i", alpha, "-filter_complex",
                  "[1:v]scale=w=%s:h=%s,format=gray[a];[0:v][a]alphamerge,format=yuva420p[o]" % ("iw", "ih"),
                  "-map", "[o]", "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-deadline", "realtime", "-cpu-used", "8",
                  "-row-mt", "1", "-b:v", "8M", "-auto-alt-ref", "0", "-an", out], "cut-out")
        return "studio/" + os.path.basename(out)
    out = os.path.join(d, stem + ".mp4")
    if not (os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(src)):
        step("Preparing %s" % os.path.basename(src))
        _run([_ff(), "-loglevel", "error", "-y", "-i", src, "-vf", "scale='if(gt(iw,ih),min(1920,iw),-2)':'if(gt(iw,ih),-2,min(1920,ih))',fps=%d" % FPS,
              "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", out], "media")
    return "studio/" + os.path.basename(out)


def _words(speech, cap_words):
    """Caption groups with word times (proportional inside each piece)."""
    out = []
    for p in speech:
        text = (p.get("english") or p.get("said") or "").strip()
        ws = text.split()
        if not ws:
            continue
        dur = p["t1"] - p["t0"]
        total = sum(len(x) + 1 for x in ws)
        acc = 0
        timed = []
        for x in ws:
            timed.append({"w": x, "f": int(round((p["t0"] + dur * acc / total) * FPS))})
            acc += len(x) + 1
        n = max(1, int(cap_words or 3))
        for k in range(0, len(timed), n):
            grp = timed[k:k + n]
            end = timed[k + n]["f"] if k + n < len(timed) else int(round(p["t1"] * FPS))
            out.append({"from": grp[0]["f"], "to": max(grp[0]["f"] + 6, end), "words": grp})
    return out


def build_data(tl, items, speech, size, total, project, work, speaker_src, step):
    """The timeline → studio.json for the Remotion composition (frames + pixels, media copied)."""
    w, h = SIZES[size]
    by = {i["name"]: i for i in items}
    find = lambda n: by.get(n) or next((i for i in items if n and n.lower() in i["name"].lower()), None)
    total_f = int(math.ceil((total or float(tl.get("duration") or 30)) * FPS)) + 6
    clamp_t = lambda t: max(0, min(total_f - 1, int(round(float(t or 0) * FPS))))
    data = {"w": w, "h": h, "fps": FPS, "duration": total_f, "layers": [], "captions": None, "sfx": [], "audio": [], "speaker": None,
            "background": {"color": "#FFFFFF"}}
    bg = tl.get("background") or {}
    if bg.get("media") and find(bg["media"]):
        m = find(bg["media"])
        data["background"] = {"src": _media_pub(m, project, "bg", step), "image": m["kind"] == "image",
                              "blur": max(0, min(40, float(bg.get("blur") or 0))), "dim": max(0, min(0.8, float(bg.get("dim") or 0))),
                              "start": float(bg.get("start") or 0), "color": "#000000"}
    else:
        data["background"] = {"color": _hex(bg.get("color"), "#FFFFFF")}
    spk = tl.get("speaker") or {}
    if speaker_src and spk.get("show", True):
        data["speaker"] = {"src": speaker_src, "box": _box(spk.get("box"), [0.1, 0.55, 0.8, 0.45]), "fit": spk.get("fit") or "contain",
                           "shadow": bool(spk.get("shadow", True)), "front": bool(spk.get("front")),
                           "zooms": [{"f": clamp_t(z.get("t")), "scale": max(0.8, min(1.6, float(z.get("scale") or 1.1))),
                                      "len": max(3, int(float(z.get("len") or 0.2) * FPS))} for z in (spk.get("zooms") or []) if isinstance(z, dict)]}
    for n, L in enumerate(tl.get("layers") or []):
        if not isinstance(L, dict):
            continue
        f0, f1 = clamp_t(L.get("t0")), clamp_t(L.get("t1"))
        f1 = min(f1, f0 + 10 * FPS)  # nothing sits still for more than 10 s
        if f1 - f0 < 4:
            continue
        if (L.get("type") or "text") == "text" and len(str(L.get("text") or "").split()) > 8:
            continue  # a pasted sentence: the captions already show the speech
        lay = {"from": f0, "dur": f1 - f0, "type": L.get("type") or "text", "box": _box(L.get("box"), [0.08, 0.1, 0.84, 0.3]),
               "fit": L.get("fit") or "contain", "radius": max(0, min(0.08, float(L.get("radius") or 0))), "shadow": bool(L.get("shadow")),
               "frame": L.get("frame") or "none", "in": L.get("in") or "fade", "out": L.get("out") or "fade",
               "zoom": L.get("zoom") if isinstance(L.get("zoom"), dict) else None, "front": bool(L.get("front"))}
        if lay["type"] == "media":
            m = find(L.get("media"))
            if not m or m.get("role") == "reference":
                continue
            lay.update(src=_media_pub(m, project, "m%d-%s" % (n, os.path.splitext(m["name"])[0]), step), image=m["kind"] == "image",
                       start=max(0.0, float(L.get("start") or 0)), volume=max(0, min(1, float(L.get("volume") or 0))))
        elif lay["type"] == "icons":
            lay["icons"] = [{"glyph": ic.get("glyph") if ic.get("glyph") in GLYPHS else "sparkles", "label": str(ic.get("label") or "")[:20],
                             "color": _hex(ic.get("color"), "#3B82F6")} for ic in (L.get("icons") or [])[:6] if isinstance(ic, dict)]
            if not lay["icons"]:
                continue
        elif lay["type"] == "emoji":
            lay["emoji"] = str(L.get("emoji") or "✨")[:4]
        else:
            lay["type"] = "text"
            lay["text"] = str(L.get("text") or "").strip()[:200]
            if not lay["text"]:
                continue
        st = L.get("style") or {}
        lay["style"] = {"size": max(0.015, min(0.15, float(st.get("size") or 0.05))), "color": _hex(st.get("color"), "#111111"),
                        "weight": int(st.get("weight") or 800), "font": st.get("font") or "sans", "case": st.get("case") or "normal",
                        "box": _hex(st.get("box")), "highlight": _hex(st.get("highlight")), "align": st.get("align") or "center"}
        data["layers"].append(lay)
    cap = tl.get("captions") or {}
    if cap.get("on") and speech:
        data["captions"] = {"y": max(0.05, min(0.95, float(cap.get("y") or 0.75))), "size": max(0.02, min(0.09, float(cap.get("size") or 0.045))),
                            "color": _hex(cap.get("color"), "#FFFFFF"), "highlight": _hex(cap.get("highlight")), "box": _hex(cap.get("box")),
                            "stroke": _hex(cap.get("stroke")), "case": cap.get("case") or "normal", "font": cap.get("font") or "sans",
                            "weight": int(cap.get("weight") or 800), "animation": cap.get("animation") or "pop",
                            "groups": _words(speech, cap.get("words") or 3)}
    for s in tl.get("sfx") or []:
        if isinstance(s, dict):
            f = SFX.get(str(s.get("type") or "").lower())
            if f:
                data["sfx"].append({"frame": clamp_t(s.get("t")), "file": f, "volume": max(0.05, min(0.9, float(s.get("volume") or 0.3)))})
    mu = tl.get("music")
    if isinstance(mu, dict) and find(mu.get("media")) and find(mu.get("media"))["kind"] == "audio":
        m = find(mu["media"])
        dst = os.path.join(project, "public", "studio", "music" + os.path.splitext(m["path"])[1])
        shutil.copy(m["path"], dst)
        data["audio"].append({"src": "studio/" + os.path.basename(dst), "volume": max(0.02, min(0.6, float(mu.get("volume") or 0.15))), "loop": True})
    return data


def plan_md(tl, data, title):
    L = ["# %s" % title, "", tl.get("notes", ""), "", "| time | what |", "|---|---|"]
    rows = []
    if data.get("speaker"):
        b = data["speaker"]["box"]
        rows.append((0, "Speaker%s at x %.0f%% y %.0f%%, %.0f%% wide × %.0f%% high%s" % (
            " (cut-out)" if (tl.get("speaker") or {}).get("cutout") else "", b[0] * 100, b[1] * 100, b[2] * 100, b[3] * 100,
            ", %d zooms" % len(data["speaker"]["zooms"]) if data["speaker"]["zooms"] else "")))
    for l in data["layers"]:
        what = {"media": lambda: "%s %s" % (l["src"].split("/")[-1], "(%s in)" % l["in"]),
                "text": lambda: "text “%s”" % l.get("text", ""), "icons": lambda: "icons: " + ", ".join(i["label"] or i["glyph"] for i in l["icons"]),
                "emoji": lambda: "emoji " + l.get("emoji", "")}[l["type"]]()
        rows.append((l["from"], "%s → %.1fs · %s" % ("", (l["from"] + l["dur"]) / FPS, what)))
    for f, t in sorted(rows):
        L.append("| %d:%04.1f | %s |" % (f // FPS // 60, f / FPS % 60, t.replace("|", "/")))
    L += ["", "Captions: %s" % ("on" if data.get("captions") else "off"), "Sound effects: %d" % len(data["sfx"]),
          "Music: %s" % ("yes" if data["audio"] else "none"), "Length: %.1f s · %dx%d" % (data["duration"] / FPS, data["w"], data["h"])]
    return "\n".join(L)


def render(project, work, step, est):
    step("Rendering (this takes a few minutes)")
    out = os.path.join(work, "render.mp4")
    cmd = ["npx", "remotion", "render", "src/index.ts", "Studio", out, "--crf=17", "--concurrency=2"]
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
                step("Rendering %d%%" % (100 * int(m[-1][0]) // int(m[-1][1])))
    log.close()
    if p.returncode != 0 or not os.path.exists(out):
        raise RuntimeError("Render failed: " + open(log.name).read()[-500:].replace("\n", " "))
    return out


# ───────────── the job ─────────────

GO = re.compile(r"^\s*(go|ok|okay|yes|render|do it|looks good|go ahead|approved?|start|make it|proceed)\b", re.I)


def run(folder, ask, step):
    folder = folder.rstrip("/")
    from . import store
    store.save("studio_last", {"folder": folder})
    work = os.path.join(folder, ".greenday", "studio")
    os.makedirs(work, exist_ok=True)
    v = _v()
    v.ensure_project(step)
    project = v.PROJECT
    from . import tools
    size = tools.size_asked(ask) or (json.load(open(os.path.join(work, "plan.json"))).get("size") if os.path.exists(os.path.join(work, "plan.json")) else None)
    pj = os.path.join(work, "plan.json")
    state = json.load(open(pj)) if os.path.exists(pj) else None
    straight = not re.search(r"\b(plan first|show (me )?(the )?plan|don'?t render|before (you )?render|just (the )?plan)\b", ask or "", re.I)  # the run window is one-way: do the whole job

    if state and GO.match(ask or "") and len((ask or "").split()) <= 6:  # he approved the plan
        return _render_saved(state, folder, work, project, step)
    if state and ask and state.get("ask") != ask and re.search(r"\b(change|instead|move|make|put|remove|add|use|show|at \d|bigger|smaller|faster|slower|swap|replace)\b", ask, re.I) \
            and not re.search(r"\b(new video|start over|from scratch)\b", ask, re.I):
        items = state["items"]
        state["tl"] = revise(state["tl"], ask, items, state["speech"], step)
        state["data"] = build_data(state["tl"], items, state["speech"], state["size"], state["total"], project, work, state.get("speaker_src"), step)
        json.dump(state, open(pj, "w"), indent=1, ensure_ascii=False)
        md = plan_md(state["tl"], state["data"], state["title"])
        open(os.path.join(work, "plan.md"), "w").write(md)
        if straight:
            return _render_saved(state, folder, work, project, step)
        return "📝 Plan updated.\n\n" + md + "\n\nSay **go** to render, or tell me what to change."

    items = intake(folder, ask, work)
    if not any(i["kind"] in ("video", "image", "audio") and i.get("role") != "reference" for i in items):
        raise RuntimeError("There's no video, picture or audio in %s to edit." % os.path.basename(folder))
    step("Files: " + ", ".join("%s (%s)" % (i["name"], i.get("role", i["kind"])) for i in items))
    shutil.rmtree(os.path.join(project, "public", "studio"), ignore_errors=True)  # a new plan: fresh media folder
    head = next((i for i in items if i.get("role") == "head"), None)
    voice_file = next((i for i in items if i.get("role") == "voice"), None)
    speech, total, speaker_src, cut, alpha, voice = [], 0.0, None, None, None, None
    keep = keep_pauses(ask)
    if head:  # IF there is a talking head: its speech drives the timing
        speech, cut, alpha, voice = speech_cut(head["path"], work, keep, step, alpha=bool(head.get("alpha")))
    elif voice_file:  # IF there is a voice-over: same, without a picture
        speech, cut, alpha, voice = speech_cut(voice_file["path"], work, keep, step)
    if speech:
        total = speech[-1]["t1"] + 0.25
        speech = transcribe(voice, speech, work, step)
    look_at(items, work, step)
    ref_text = study_references(items, folder, ask, work, step)
    size = size or ("9:16" if not head or head["h"] >= head["w"] else "16:9")
    tl = plan(ask, items, speech, ref_text, size, total, work, step)
    if not total:
        total = float(tl.get("duration") or 0) or max([i.get("duration") or 0 for i in items if i["kind"] == "video"] + [15])
    if head and cut:
        wants_cut = (tl.get("speaker") or {}).get("cutout") or alpha
        if wants_cut and not alpha:  # IF a cut-out is needed and the video has no transparency: remove the background
            alpha = _matte(cut, work, step)
        speaker_src = _media_pub(cut, project, "speaker", step, alpha=alpha if wants_cut else None)
    if voice:
        dst = os.path.join(project, "public", "studio")
        os.makedirs(dst, exist_ok=True)
    title = str(tl.get("title") or os.path.basename(folder))[:60]
    state = {"ask": ask, "items": [{k: x for k, x in i.items() if k != "profile"} for i in items], "speech": speech, "size": size, "total": total,
             "tl": tl, "title": title, "voice": voice, "speaker_src": speaker_src}
    state["data"] = build_data(tl, items, speech, size, total, project, work, speaker_src, step)
    json.dump(state, open(pj, "w"), indent=1, ensure_ascii=False)
    md = plan_md(tl, state["data"], title)
    open(os.path.join(work, "plan.md"), "w").write(md)
    if straight:
        return _render_saved(state, folder, work, project, step)
    return ("📝 Here's my plan for **%s** (nothing rendered yet):\n\n%s\n\nSay **go** to render, or tell me what to change "
            "(e.g. \"make the speaker bigger\", \"at 0:12 show the screen recording\")." % (title, md))


def _matte(cut, work, step):
    """Background removal for a speaker without transparency (Robust Video Matting, any aspect ratio)."""
    z = _z()
    out = os.path.join(work, "matte.mkv")
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(cut):
        return out
    old = z.alpha_matte(cut, work, step)  # zedit's matter (writes alpha.mkv at 720x1280)
    info = z.probe(cut)
    _run([_ff(), "-loglevel", "error", "-y", "-i", old, "-vf", "scale=%d:%d" % (info["w"], info["h"]), "-c:v", "ffv1", "-pix_fmt", "gray", out], "matte")
    return out


def _render_saved(state, folder, work, project, step):
    data = state["data"]
    # media referenced by the plan must exist (a restart may have cleared public/studio)
    missing = [p for p in [data.get("speaker", {}) and data["speaker"].get("src")] + [l.get("src") for l in data["layers"]]
               + [data["background"].get("src")] if p and not os.path.exists(os.path.join(project, "public", p))]
    if missing:
        state["data"] = data = build_data(state["tl"], state["items"], state["speech"], state["size"], state["total"], project, work,
                                          state.get("speaker_src") if not state.get("speaker_src") or os.path.exists(os.path.join(project, "public", state["speaker_src"])) else None, step)
    if state.get("voice"):
        dst = os.path.join(project, "public", "studio", "voice.wav")
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(state["voice"], dst)
        data["audio"] = [a for a in data["audio"] if a["src"] != "studio/voice.wav"] + [{"src": "studio/voice.wav", "volume": 1.0}]
    if data["sfx"]:
        sfx_dir = os.path.join(project, "public", "sfx_z")
        if not os.path.exists(os.path.join(sfx_dir, "ting_double.wav")):
            _z().make_sfx(sfx_dir)
    d = os.path.join(project, "src", "videos", "studio")
    os.makedirs(d, exist_ok=True)
    json.dump(data, open(os.path.join(d, "studio.json"), "w"), indent=1, ensure_ascii=False)
    raw = render(project, work, step, data["duration"])
    final = os.path.join(folder, "%s - OPEN.mp4" % (re.sub(r"[^\w &'!,.-]+", "", state["title"]).strip() or "Edit"))
    for old in glob.glob(os.path.join(folder, "* - OPEN.mp4")):
        shutil.move(old, os.path.join(work, "previous - OPEN.mp4"))
    _v().master(raw, final, step)
    return ("🎬 **%s** is ready: %.0f s, %dx%d, %d visuals, %d sound effects%s.\nSaved in %s as “%s” (the plan it followed: "
            ".greenday/studio/plan.md).\nTo change it, send Greenday (OPEN) the folder name and the change, e.g. \"%s: make me "
            "bigger and show the screen recording at 0:12\". He updates the edit and renders again."
            % (state["title"], data["duration"] / FPS, data["w"], data["h"], len(data["layers"]), len(data["sfx"]),
               ", captions on" if data.get("captions") else "", os.path.basename(folder), os.path.basename(final), os.path.basename(folder)))


def has_footage(folder):
    """His own footage (a video with sound that isn't a GRIT render) and not a team reel folder → the pure editor."""
    try:
        files = os.listdir(folder)
    except Exception:
        return False
    if any(f.lower() in ("video brief.docx", "image prompts.txt") for f in files):
        return False
    z = _z()
    for f in files:
        if f.lower().endswith(VID) and not f.startswith(".") and not f.endswith((" - OPEN.mp4", " - edited.mp4")):
            try:
                if z.probe(os.path.join(folder, f))["audio"]:
                    return True
            except Exception:
                pass
    return False


def last_folder(text):
    """'go' / 'make the speaker bigger' without a folder name: the folder of the last plan."""
    from . import store
    d = store.load("studio_last", {})
    p = d.get("folder")
    return p if p and os.path.isdir(p) and (GO.match(text or "") or len((text or "").split()) < 25) else None
