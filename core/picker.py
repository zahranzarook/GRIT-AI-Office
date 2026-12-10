"""Greenday's picture desk: finds the best free stock photo for every picture in a reel.

For each picture: search several queries across Unsplash and Pixabay (free keys in Settings), Pexels (old keys only),
Openverse and Wikimedia Commons → Gemini looks
at the candidates side by side and picks the one that shows the idea best and fits the brand's look (or rejects them all
and the next queries are tried) → the winner is downloaded, colour-graded to the brand, and its credit is kept.
Pictures used in the last 60 days are never picked again, so feeds don't repeat."""
import base64
import io
import json
import os
import re
import time

from . import gemini, stock, store

LOOKS = {
    "grittech": "dark, moody, modern; deep charcoal and muted greens; clean minimal tech or business settings in the UAE / "
                "Gulf where relevant; soft low-key light; no cheesy smiling-stock poses",
    "dcc": "bold, punchy, high contrast, vivid; news and pop-culture feel; expressive faces and clear action",
    "legendopedia": "cinematic, dramatic, low-key and warm; strong subjects (faces, hands, crowds, arenas, monuments); "
                    "archival feel when historical; dark backgrounds preferred; no modern items in historical scenes",
}
GRADES = {  # saturation, contrast, brightness, tint colour, tint amount
    "grittech": (0.55, 1.10, 0.86, (23, 34, 24), 0.16),
    "dcc": (1.12, 1.14, 1.0, None, 0.0),
    "legendopedia": (0.7, 1.12, 0.92, (52, 36, 12), 0.12),
}
USED_FILE = "used_pictures"
REUSE_DAYS = 60


def _used():
    data = store.load(USED_FILE, {})
    cutoff = time.time() - REUSE_DAYS * 86400
    return {u: t for u, t in data.items() if t > cutoff}


def _mark_used(url):
    data = _used()
    data[url] = time.time()
    store.save(USED_FILE, data)


_LIMITED = {}


def _limited(name):
    return time.time() - _LIMITED.get(name, 0) < 3600


def candidates(queries, want_tall=True, limit=12):
    """Pictures from every source for these searches, best sources first, no repeats."""
    st = store.settings()
    uk, pk, xk = [(st.get(k) or "").strip() for k in ("unsplash_key", "pixabay_key", "pexels_key")]
    used, seen, out = _used(), set(), []
    for q in queries:
        for fn in ((lambda: stock.unsplash(q, uk)) if uk and not _limited("unsplash") else None,
                   (lambda: stock.pixabay(q, pk)) if pk else None,
                   (lambda: stock.pexels(q, xk)) if xk else None,
                   lambda: stock.openverse(q, want_tall), lambda: stock.commons_search(q, 6),
                   (lambda: stock.openverse(q, False)) if want_tall else None):
            if not fn:
                continue
            try:
                hits = fn()
            except Exception as e:
                if "403" in str(e) or "429" in str(e):  # Unsplash's demo limit (50 an hour): skip it for a while
                    _LIMITED["unsplash"] = time.time()
                continue
            for h in hits:
                if not h.get("url") or h["url"] in seen or h["url"] in used:
                    continue
                seen.add(h["url"])
                h["query"] = q
                out.append(h)
            if len(out) >= limit:
                return out[:limit]
    return out[:limit]


def _thumb(h):
    try:
        data = stock._get(h.get("thumb") or h["url"], timeout=20)
        from PIL import Image
        im = Image.open(io.BytesIO(data)).convert("RGB")
        h["w"], h["h"] = im.size
        im.thumbnail((384, 384))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=70)
        return base64.b64encode(buf.getvalue()).decode()
    except ImportError:
        return base64.b64encode(stock._get(h.get("thumb") or h["url"], timeout=20)).decode()
    except Exception:
        return None


def judge(cands, need, brand_id, chosen_before):
    """Gemini looks at the candidates and picks the best one (index) or 0 when none is good enough."""
    pics, keep = [], []
    for h in cands:
        b = _thumb(h)
        if b:
            pics.append(("image/jpeg", b))
            keep.append(h)
    if not keep:
        return None, "no picture could be downloaded"
    if not gemini.get_key():  # no eyes (only Gemini can look at pictures): the first tall one, else the first
        tall = [h for h in keep if (h.get("w", 0) >= h.get("h", 1)) == stock.WIDE]
        return (tall or keep)[0], "first match (no Gemini key to compare)"
    prompt = (
        "You are the photo editor of a %s. %d candidate photos follow, numbered 1-%d in order.\n"
        "The picture must show: %s\nBrand look: %s\n%s"
        "Pick the ONE photo that shows it most clearly and fits the look. Reject any photo with visible text, captions, "
        "watermarks, logos or brand names, collages, screenshots, illustrations or AI-looking art, blurry or tiny subjects, "
        "or anything misleading for the topic. Prefer a clear single subject, %s, and "
        "natural light. If none is good enough, answer 0.\nReturn JSON: {\"best\": <number or 0>, \"why\": \"one short line\"}"
        % ("horizontal 16:9 YouTube video" if stock.WIDE else "vertical social video", len(keep), len(keep), need,
           LOOKS.get(store.style_key(brand_id) or brand_id, "natural, clean, consistent"),
           ("Already chosen for this video (stay consistent with them): %s\n" % "; ".join(chosen_before[-4:])) if chosen_before else "",
           "a wide landscape photo" if stock.WIDE else "vertical or croppable to vertical"))
    try:
        raw = gemini.generate(prompt, 0.2, json_mode=True, images=pics, lite=True)
        data = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        n = int(data.get("best") or 0)
        return (keep[n - 1] if 1 <= n <= len(keep) else None), str(data.get("why", ""))[:160]
    except Exception as e:
        tall = [h for h in keep if h.get("h", 0) >= h.get("w", 1)]
        return (tall or keep)[0], "Gemini couldn't compare (%s), took the first match" % str(e)[:60]


def grade(path, brand_id):
    """Colour-grade a picture to the brand so every reel looks like one channel."""
    g = GRADES.get(store.style_key(brand_id) or brand_id)
    if not g:
        return
    try:
        from PIL import Image, ImageEnhance
    except ImportError:
        return
    sat, con, bri, tint, amount = g
    im = Image.open(path).convert("RGB")
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Contrast(im).enhance(con)
    im = ImageEnhance.Brightness(im).enhance(bri)
    if tint and amount:
        im = Image.blend(im, Image.new("RGB", im.size, tint), amount)
    im.save(path, "JPEG", quality=90)


def find(folder, rows, brand_id, step):
    """rows: [(keyword, need, [queries])]. Saves keyword.jpg for each one found; returns (found keywords, notes)."""
    found, notes, chosen = [], [], []
    for kw, need, queries in rows:
        queries = [q for q in queries if q] or [stock.search_words(kw, need)]
        pick, why = None, ""
        for i in range(0, len(queries), 2):  # two searches at a time; ask Gemini; widen if nothing fits
            step("Finding a photo for “%s”" % kw)
            cands = candidates(queries[i:i + 2])
            if not cands:
                continue
            pick, why = judge(cands, need, brand_id, chosen)
            if pick:
                break
        if not pick:
            notes.append("%s: nothing good enough (%s)" % (kw, why or "no results"))
            continue
        try:
            path = stock.save(pick, os.path.join(folder, kw + ".jpg"))
            originals = os.path.join(folder, ".greenday", "originals")
            os.makedirs(originals, exist_ok=True)
            import shutil
            shutil.copy(path, os.path.join(originals, kw + ".jpg"))
            grade(path, brand_id)
            stock.remember(folder, kw, pick)
            _mark_used(pick["url"])
            chosen.append("%s (%s)" % (need[:60], pick.get("query", "")))
            found.append(kw)
        except Exception as e:
            notes.append("%s: download failed (%s)" % (kw, str(e)[:60]))
    return found, notes


def person(folder, kw, name, brand_id, step):
    """A real, freely licensed photo of a named person (Wikipedia's own photo first)."""
    step("Finding a real photo of %s" % name)
    hit = stock.person(name)
    if not hit:
        return False
    stock.save(hit, os.path.join(folder, kw + ".jpg"))
    stock.remember(folder, kw, hit)
    return True
