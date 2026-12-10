"""Images for an episode, from the script's IMAGE PROMPTS section.

Every episode folder gets "IMAGE PROMPTS.txt": one line per picture with the file name to save it as (the keyword the
video editor listens for) and a prompt ready to paste into the Gemini app or Google Flow.
If the Gemini key can make images through the API, the pictures are made and saved straight into the folder.
(Google's free API tier usually has no image quota; the Gemini app and Flow do, so the prompts file is the free route.)
"""
import base64
import json
import os
import re

from . import gemini, store

STYLE_TAIL = {
    "matte": "muted desaturated colours, soft natural light, calm documentary photo look, vertical 9:16, no text, no logos, no watermark",
    "captions": "bold contrast, vivid but natural colours, dramatic light, vertical 9:16, no text, no logos, no watermark",
    "free": "realistic, cinematic light, vertical 9:16, no text, no logos, no watermark",
    "shapes": "flat cheerful illustration, simple shapes, pastel colours, vertical 9:16, no text",
}
_state = {"model": None, "off": ""}  # off = why the API can't make images (so we stop trying this session)


def image_prompts(text):
    """[(keyword, prompt_or_FIND)] from the script's IMAGE PROMPTS section."""
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if re.match(r"^\s*#*\s*\**\s*image\s*prompts?\b", l.strip(), re.I)), None)
    if start is None:
        return []
    out = []
    for l in lines[start + 1:]:
        t = l.strip()
        if not t:
            continue
        if re.match(r"^#+\s|^\**[A-Z][A-Z &/-]{3,}\**:?\s*$", t):  # next section
            break
        t = re.sub(r"^[-*•]\s*|^\d+[.)]\s*", "", t).replace("**", "")
        m = re.match(r"^([A-Za-z][\w'-]{1,24})\s*[:—–-]\s*(.{8,})$", t)
        if m:
            out.append((m.group(1).lower(), m.group(2).strip()))
    return out[:10]


def _models(key):
    data = gemini._request("/models?pageSize=200", key, timeout=30)
    names = [m["name"].split("/")[-1] for m in data.get("models", [])
             if "generateContent" in m.get("supportedGenerationMethods", []) and "image" in m["name"] and "imagen" not in m["name"]]
    rank = lambda n: (("lite" in n) * 2 + ("flash" in n), gemini._version(n), "preview" not in n)
    return sorted(names, key=rank, reverse=True)


def make_image(prompt, path, key=None):
    """Make one image with a Gemini image model; raises RuntimeError when the key has no image quota."""
    key = key or gemini.get_key()
    if not key:
        raise RuntimeError("no Gemini key")
    if _state["off"]:
        raise RuntimeError(_state["off"])
    models = [_state["model"]] if _state["model"] else _models(key)
    if not models:
        _state["off"] = "this key has no Gemini image model"
        raise RuntimeError(_state["off"])
    last = None
    for model in models[:3]:
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}],
                "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": "9:16"}}}
        try:
            data = gemini._request("/models/%s:generateContent" % model, key, body, timeout=180)
        except RuntimeError as e:
            last = e
            if "imageConfig" in str(e) or "aspect" in str(e).lower():  # older model: no aspect setting
                body["generationConfig"].pop("imageConfig")
                try:
                    data = gemini._request("/models/%s:generateContent" % model, key, body, timeout=180)
                except RuntimeError as e2:
                    last = e2
                    continue
            else:
                continue
        for part in ((data.get("candidates") or [{}])[0].get("content") or {}).get("parts") or []:
            inline = part.get("inlineData") or part.get("inline_data")
            if inline and inline.get("data"):
                ext = ".png" if "png" in (inline.get("mimeType") or inline.get("mime_type") or "png") else ".jpg"
                path = os.path.splitext(path)[0] + ext
                with open(path, "wb") as f:
                    f.write(base64.b64decode(inline["data"]))
                _state["model"] = model
                return path
        last = RuntimeError("the model returned no picture (it may have declined the prompt)")
    msg = str(last)
    if "limit is used up" in msg or "429" in msg or "quota" in msg.lower():
        _state["off"] = "Google's free API tier has no image quota for this key"
    raise RuntimeError(_state["off"] or msg)


PROMPTS_FILE = "Image prompts.txt"
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".heic")


def split_finds(prompts):
    """[(kw, prompt)] → pictures to make, and real people to find as real photos."""
    rows, finds = [], []
    for kw, p in prompts:
        if p.upper().startswith("FIND"):
            who = re.sub(r"^FIND\s*:?\s*", "", p, flags=re.I)
            finds.append((kw, re.sub(r"\s*(archival|archive|real)?\s*(photo|picture|image)s?\s*$", "", who, flags=re.I).strip()))
        else:
            rows.append((kw, p.rstrip(". ")))
    return rows, finds


def look_for(style):
    return STYLE_TAIL.get(style, STYLE_TAIL["free"]).split(", vertical")[0]


def write_prompts(folder, rows, finds, style="free"):
    """The reel's picture list. rows: [(keyword, what it must show, [stock searches])]; finds: [(keyword, real person)].
    Greenday finds each one as a free stock photo; you can also drop your own picture in with the same name."""
    from . import stock
    rows = [(r[0], r[1], list(r[2]) if len(r) > 2 and r[2] else [stock.search_words(r[0], r[1])]) for r in rows]
    with open(os.path.join(folder, PROMPTS_FILE), "w") as f:
        f.write("PICTURES FOR THIS REEL. Greenday finds each one as a free stock photo (Pexels / Openverse / Wikimedia "
                "Commons), picks the best match, colour-grades it to the brand and saves it here with the name below. "
                "To use your own picture instead, save it in this folder with the same name (for example %s.jpg).\n"
                % (rows[0][0] if rows else "bus"))
        f.write("\n" + "-" * 60 + "\n")
        for i, (kw, need, queries) in enumerate(rows, 1):
            f.write("Picture %d of %d — name: %s\nShow: %s\nSearch: %s\n\n" % (
                i, len(rows), kw, need, " | ".join(queries) if queries else need))
        f.write("-" * 60 + "\n")
        if finds:
            f.write("\nReal people (a real, freely licensed photo from Wikimedia Commons):\n")
            for kw, who in finds:
                f.write("%s.jpg  ←  %s\n" % (kw, who))


def prompts_path(folder):
    for f in os.listdir(folder):
        if f.lower() in (PROMPTS_FILE.lower(), "image prompts.txt"):
            return os.path.join(folder, f)
    return None


def read_prompts(folder):
    p = prompts_path(folder)
    if not p:
        return [], []
    text = open(p, encoding="utf-8", errors="ignore").read()
    rows = [(m.group(1).lower(), m.group(2).strip(), [q.strip() for q in (m.group(3) or "").split("|") if q.strip()])
            for m in re.finditer(r"Picture \d+ of \d+ — name: (\S+)\nShow: (.+)(?:\nSearch: (.+))?", text)]
    rows += [(m.group(1).lower(), m.group(2).strip(), []) for m in re.finditer(r"Image \d+ of \d+ — name: (\S+)\n(.+)", text)]
    finds = [(m.group(1).lower(), m.group(2).strip()) for m in re.finditer(r"^(\S+)\.jpg\s+←\s+(.+)$", text, re.M)]
    return rows, finds


def have(folder, kw):
    return any(f.lower().startswith(kw.lower() + ".") and f.lower().endswith(IMG_EXT) for f in os.listdir(folder))


def folder_fmt(folder):
    """The size/length the owner asked for (saved by Odadjian in .greenday/format.json), {} for a normal reel."""
    try:
        return json.load(open(os.path.join(folder, ".greenday", "format.json")))
    except Exception:
        return {}


def make_missing(folder, style="free", step=None, brand_id=""):
    """Find every picture in the folder's list that isn't there yet: real people from Wikimedia Commons, everything else
    as the best-matching free stock photo (Gemini compares the candidates), graded to the brand. Google Flow / Gemini
    image generation are only used if switched on in Settings. Returns a short report."""
    from . import picker, stock
    step = step or (lambda s: None)
    stock.WIDE = folder_fmt(folder).get("aspect") == "16:9"  # landscape photos for a horizontal video
    rows, finds = read_prompts(folder)
    people, stocked, missed_notes = [], [], []
    for kw, who in finds:
        if not have(folder, kw):
            try:
                if picker.person(folder, kw, who, brand_id, step):
                    people.append(who)
            except Exception:
                pass
    todo = [r for r in rows if not have(folder, r[0])]
    if todo:
        stocked, missed_notes2 = picker.find(folder, todo, brand_id, step)
        missed_notes += missed_notes2
    todo = [r for r in rows if not have(folder, r[0])]
    made = []
    if todo and store.settings().get("flow_images"):  # optional: generate what stock couldn't find
        try:
            from . import flow
            made = flow.make(folder, [(r[0], r[1]) for r in todo], look_for(style), step)
        except Exception as e:
            missed_notes.append("Google Flow: %s" % str(e)[:80])
        todo = [r for r in rows if not have(folder, r[0])]
    if people or stocked:
        add_credits(folder)
    parts = []
    if stocked:
        parts.append("📷 %d stock photo%s picked and graded to the brand." % (len(stocked), "" if len(stocked) == 1 else "s"))
    if people:
        parts.append("📷 Real photos (Wikimedia Commons): %s." % ", ".join(people))
    if made:
        parts.append("🖼 Made %d in Google Flow." % len(made))
    if todo:
        parts.append("⚠️ No good photo for: %s (%s). Drop your own in the folder with that name, or the scene uses a drawing."
                     % (", ".join(r[0] for r in todo), "; ".join(missed_notes)[:200]))
    missing = [who for kw, who in finds if not have(folder, kw)]
    if missing:
        parts.append("📷 No free photo found of: %s." % ", ".join(missing))
    return " ".join(parts)


def add_credits(folder):
    """Add (or refresh) the IMAGE CREDITS section in the reel's Caption & titles file."""
    from . import stock, word
    cr = stock.credits(folder)
    md_path = os.path.join(folder, ".greenday", "captions.md")
    if not cr or not os.path.exists(md_path):
        return
    md = re.sub(r"\n## IMAGE CREDITS\n.*\Z", "", open(md_path, encoding="utf-8").read(), flags=re.S).rstrip()
    md += "\n\n## IMAGE CREDITS\n" + "\n".join("- %s: %s" % (kw, c["credit"]) for kw, c in cr.items()) + "\n"
    title = re.sub(r"^\d+\s*-\s*", "", os.path.basename(folder.rstrip("/")))
    path = word.save_docx(folder, title, md, "Captions & titles")
    os.replace(path, os.path.join(folder, "Caption & titles.docx"))


def prepare(folder, script_text, style="free", make=True, step=None):
    """From a script with an IMAGE PROMPTS section: write the prompts file and (optionally) make the pictures."""
    prompts = image_prompts(script_text)
    if not prompts:
        return ""
    rows, finds = split_finds(prompts)
    write_prompts(folder, rows, finds, style)
    return make_missing(folder, style, step) if make else ""
