"""Greenday fixes a finished reel: "replace the image at 2.39 with punch", "change the title at 0:12 to ...".

Every render keeps a small package in the reel's .greenday/render folder (the scene plan, voice timings, voice, the
designed scenes and the pictures used), so a fix only changes what was asked and re-renders — no new script, voice or
scene design. The previous video is kept as .greenday/previous.mp4."""
import glob
import json
import os
import re
import shutil

from . import gemini, llm, store

IMG_EXT = (".jpg", ".jpeg", ".png", ".webp")
EDIT_WORDS = re.compile(r"\b(replace|swap|change|switch|use|put|remove|delete|drop|fix|edit)\b", re.I)


def _auto(project):
    return os.path.join(project, "src", "videos", "auto")


def pkg_dir(folder):
    return os.path.join(folder, ".greenday", "render")


def save_package(project, folder, slug):
    """After a render: keep what's needed to re-render this reel later."""
    d = pkg_dir(folder)
    if os.path.isdir(d):
        shutil.rmtree(d)
    os.makedirs(os.path.join(d, "gen"))
    os.makedirs(os.path.join(d, "media"))
    auto = _auto(project)
    shutil.copy(os.path.join(auto, "episode.json"), d)
    shutil.copy(os.path.join(auto, "voice.timings.json"), d)
    ep = json.load(open(os.path.join(auto, "episode.json")))
    wav = os.path.join(project, "public", "voice", ep.get("voice") or slug + ".wav")
    if os.path.exists(wav):
        shutil.copy(wav, os.path.join(d, "voice.wav"))
    for f in glob.glob(os.path.join(auto, "gen", "*")):
        shutil.copy(f, os.path.join(d, "gen"))
    srcs = {sc.get("image") for sc in ep.get("scenes", []) if sc.get("image")} | {i["src"] for i in ep.get("images") or []}
    srcs |= set((ep.get("imageFor") or {}).values())
    for src in srcs:
        p = os.path.join(project, "public", src)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(d, "media", os.path.basename(src)))


def has_package(folder):
    return os.path.exists(os.path.join(pkg_dir(folder), "episode.json"))


def restore(project, folder):
    """Put the reel's package back into the video engine. Returns the episode."""
    d, auto = pkg_dir(folder), _auto(project)
    ep = json.load(open(os.path.join(d, "episode.json")))
    shutil.copy(os.path.join(d, "episode.json"), auto)
    shutil.copy(os.path.join(d, "voice.timings.json"), auto)
    os.makedirs(os.path.join(project, "public", "voice"), exist_ok=True)
    if os.path.exists(os.path.join(d, "voice.wav")):
        shutil.copy(os.path.join(d, "voice.wav"), os.path.join(project, "public", "voice", ep["voice"]))
    gdir = os.path.join(auto, "gen")
    for f in glob.glob(os.path.join(gdir, "S_*.tsx")):
        os.remove(f)
    for f in glob.glob(os.path.join(d, "gen", "*")):
        shutil.copy(f, gdir)
    os.makedirs(os.path.join(project, "public", "media"), exist_ok=True)
    for f in glob.glob(os.path.join(d, "media", "*")):
        shutil.copy(f, os.path.join(project, "public", "media", os.path.basename(f)))
    return ep


def folder_images(folder):
    return {os.path.splitext(f)[0].lower(): os.path.join(folder, f) for f in os.listdir(folder)
            if f.lower().endswith(IMG_EXT) and not f.startswith(".")}


def find_image(folder, name):
    """A picture in the reel folder by its name ('punch' → punch.jpg, 'Punch 2.png' ...)."""
    imgs = folder_images(folder)
    n = re.sub(r"\.(jpe?g|png|webp)$", "", name.strip().strip("\"'“”").lower())
    if n in imgs:
        return imgs[n]
    loose = [k for k in imgs if n and (n in k or k in n)]
    return imgs[loose[0]] if len(loose) == 1 else (imgs[sorted(loose, key=len)[0]] if loose else None)


def to_seconds(text, duration):
    """'2.39' / '2:39' / '0:02' / '12s' / '1 min 5' → seconds, reading m.ss as minutes only when that fits the video."""
    t = text.strip().lower()
    m = re.match(r"^(\d+)\s*(?:m(?:in)?\s*)(\d+)", t)
    if m:
        return int(m.group(1)) * 60 + int(m.group(2))
    m = re.match(r"^(\d+):(\d{1,2}(?:\.\d+)?)$", t)
    if m:
        return int(m.group(1)) * 60 + float(m.group(2))
    m = re.match(r"^(\d+)\.(\d{2})$", t)
    if m and int(m.group(1)) * 60 + int(m.group(2)) <= duration + 0.5 and int(m.group(2)) < 60:
        return int(m.group(1)) * 60 + int(m.group(2))
    try:
        return float(re.sub(r"[^\d.]", "", t))
    except ValueError:
        return None


def quick_ops(instruction, duration):
    """The common asks, read without a model: replace/swap the image at <time> with <name>."""
    ops = []
    for m in re.finditer(r"(?:image|picture|photo|pic)?\s*(?:at|@)\s*([\d:.]+\s*(?:s|sec|seconds?|min)?)\s*(?:with|to|by|for)\s+"
                         r"(?:the\s+)?(?:image|picture|photo|pic|file)?\s*(?:titled|named|called)?\s*[\"'“]?([\w][\w .-]*?)[\"'”]?"
                         r"(?=$|[,.;]|\s+and\b|\s+then\b)", instruction, re.I):
        sec = to_seconds(m.group(1), duration)
        if sec is not None:
            ops.append({"op": "image", "at": sec, "image": m.group(2).strip()})
    return ops


def model_ops(instruction, rows, images, duration):
    """Anything else: a model turns the ask into edit operations."""
    prompt = ("You edit a finished vertical video. The user asks for changes; turn them into JSON operations.\n"
              "Video length: %.1f seconds. Times like '2.39' mean minute 2 second 39 only if that fits the length, "
              "otherwise 2.39 seconds.\nOperations:\n"
              "{\"op\": \"image\", \"scene\": \"<scene id>\", \"image\": \"<picture name>\"} = show that picture in the scene\n"
              "{\"op\": \"noimage\", \"scene\": \"<scene id>\"} = take the picture out of the scene\n"
              "{\"op\": \"title\", \"scene\": \"<scene id>\", \"lines\": [\"line 1\", \"line 2\"]} = change the on-screen text\n"
              "Return JSON {\"ops\": [...], \"unclear\": \"what you couldn't map, or empty\"}.\n\nSCENES (id | from-to seconds | "
              "spoken | on screen | picture):\n%s\n\nPICTURES IN THE FOLDER: %s\n\nASK: %s"
              % (duration, "\n".join("%s | %.1f-%.1f | %s | %s | %s" % (r["id"], r["start"], r["end"], r["say"][:90],
                                                                         " / ".join(r["title"]), r["image"] or "-") for r in rows),
                 ", ".join(images) or "(none)", instruction))
    try:
        raw = gemini.generate(prompt, 0.1, json_mode=True, lite=True) if gemini.has_key() else \
            llm.chat([{"role": "user", "content": prompt}], schema={"type": "object", "properties": {
                "ops": {"type": "array", "items": {"type": "object"}}, "unclear": {"type": "string"}}}, temperature=0)
        data = raw if isinstance(raw, dict) else json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        return data.get("ops") or [], data.get("unclear") or ""
    except Exception as e:
        return [], "couldn't read the request (%s)" % str(e)[:80]


def edit(project, env, folder, instruction, step, prep_images, render, master, scene_frames):
    """Apply the ask to the reel in `folder` and re-render it. Returns a short report."""
    if not has_package(folder):
        raise RuntimeError("This reel was made before Greenday kept his render notes, so it can't be edited in place. "
                           "Run Greenday on the folder again to remake it (the new one can be edited).")
    step("Opening %s" % os.path.basename(folder))
    ep = restore(project, folder)
    tj = json.load(open(os.path.join(_auto(project), "voice.timings.json")))
    duration = float(tj.get("duration") or 0)
    cuts = scene_frames(project, env, ep["slug"])
    fps = 30.0
    sents = tj.get("sentences") or []
    by_id = {sc["id"]: sc for sc in ep["scenes"]}
    src_name = {i["src"]: i["name"] for i in ep.get("images") or []}
    rows = []
    for sc in ep["scenes"]:
        c = cuts.get(sc["id"])
        if not c:
            continue
        img = (ep.get("imageFor") or {}).get(sc["id"]) or sc.get("image") or ""
        rows.append({"id": sc["id"], "start": c["from"] / fps, "end": (c["from"] + c["dur"]) / fps,
                     "say": (sents[sc["s"]]["say"] if sc.get("s", 0) < len(sents) else ""),
                     "title": sc.get("title") or [], "image": src_name.get(img, os.path.basename(img))})
    ops, unclear = quick_ops(instruction, duration), ""
    if not ops:
        step("Working out what to change")
        ops, unclear = model_ops(instruction, rows, sorted(folder_images(folder)), duration)
    if not ops:
        raise RuntimeError("I couldn't work out what to change%s. Try: 'replace the image at 0:12 with punch'."
                           % ((" (" + unclear + ")") if unclear else ""))

    gdir = os.path.join(_auto(project), "gen")
    done, problems = [], []
    for op in ops:
        sid = op.get("scene")
        if not sid and op.get("at") is not None:  # a time: the scene playing then
            at = float(op["at"])
            hit = next((r for r in rows if r["start"] <= at < r["end"]), None)
            if not hit:
                problems.append("nothing plays at %.1f s (the video is %.0f s long)" % (at, duration))
                continue
            sid = hit["id"]
        sc = by_id.get(sid)
        if not sc:
            problems.append("no scene %s" % sid)
            continue
        when = next(("%.1f s" % r["start"] for r in rows if r["id"] == sid), sid)
        kind = op.get("op")
        if kind == "image":
            path = find_image(folder, str(op.get("image") or ""))
            if not path:
                problems.append("no picture called “%s” in the reel folder" % op.get("image"))
                continue
            got = prep_images([path], step)
            if not got:
                problems.append("couldn't prepare %s" % os.path.basename(path))
                continue
            info = got[0]
            ep.setdefault("images", [])
            name = os.path.splitext(os.path.basename(path))[0].lower()
            if not any(i["src"] == info["src"] for i in ep["images"]):
                ep["images"].append({"name": name, "src": info["src"]})
            code_path = os.path.join(gdir, "S_%s.tsx" % sid)
            if os.path.exists(code_path) and "img(" in open(code_path).read():
                ep.setdefault("imageFor", {})[sid] = info["src"]  # the designed scene keeps its look, with the new picture
            else:
                if os.path.exists(code_path):
                    os.remove(code_path)  # a designed scene without a picture: show the picture as a photo scene instead
                sc.update({"kind": "image", "image": info["src"], "orientation": info.get("orientation", "landscape")})
                sc.pop("style", None)
            done.append("the picture at %s is now %s" % (when, os.path.basename(path)))
        elif kind == "noimage":
            (ep.get("imageFor") or {}).pop(sid, None)
            if sc.get("kind") == "image":
                sc.update({"kind": "big" if sc.get("title") else "icon", "icon": sc.get("icon") or "sparkles"})
                sc.pop("image", None)
            code_path = os.path.join(gdir, "S_%s.tsx" % sid)
            if os.path.exists(code_path) and "img(" in open(code_path).read():
                ep.setdefault("noImage", []).append(sid)
            done.append("the picture at %s is gone" % when)
        elif kind == "title":
            lines = [str(x)[:28] for x in (op.get("lines") or []) if str(x).strip()][:3]
            if lines:
                sc["title"] = lines
                code_path = os.path.join(gdir, "S_%s.tsx" % sid)
                if os.path.exists(code_path):
                    os.remove(code_path)  # designed scenes have their text in code: use the drawn scene with the new text
                done.append("the text at %s now reads “%s”" % (when, " ".join(lines)))
    if not done:
        raise RuntimeError("Nothing changed: " + "; ".join(problems or [unclear or "the request didn't match a scene"]))

    # rewrite the generated-scene index for the scenes still designed, and the episode
    from . import scenes as designer
    kept = sorted(os.path.basename(f)[2:-4] for f in glob.glob(os.path.join(gdir, "S_*.tsx")))
    designer._write_index(project, ep["slug"], kept)
    json.dump(ep, open(os.path.join(_auto(project), "episode.json"), "w"), indent=1, ensure_ascii=False)

    final = next((f for f in glob.glob(os.path.join(folder, "*.mp4"))), os.path.join(folder, ep["slug"] + ".mp4"))
    if os.path.exists(final):
        shutil.copy(final, os.path.join(folder, ".greenday", "previous.mp4"))
    raw = render(ep["slug"], step)
    master(raw, final, step)
    save_package(project, folder, ep["slug"])
    with open(os.path.join(folder, ".greenday", "edits.md"), "a") as f:
        f.write("- %s → %s\n" % (instruction.strip(), "; ".join(done)))
    return "✂️ Edited **%s**: %s.%s\nThe old version is kept as .greenday/previous.mp4." % (
        os.path.basename(folder), "; ".join(done), (" ⚠️ Skipped: " + "; ".join(problems)) if problems else "")


def looks_like_edit(text):
    return bool(EDIT_WORDS.search(text or "")) and bool(re.search(r"\b(image|picture|photo|pic|title|text|scene|at\s+\d)", text or "", re.I))
