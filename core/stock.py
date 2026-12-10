"""Real pictures from free libraries, with their credits.

- Real people (politicians, celebrities, historical figures): the photo Wikipedia uses for them, if it is freely licensed
  on Wikimedia Commons; else a Commons search. No key needed.
- Everything else, when Flow/Gemini can't make a picture: Pexels (free key, in Settings) or Openverse (no key), both
  filtered to licences that allow commercial use and editing.
Every picture's credit is kept in .greenday/credits.json and added to the reel's Caption & titles file."""
import io
import json
import os
import re
import urllib.parse
import urllib.request

UA = "GRIT-Assistant/1.0 (https://grittech.io; content studio)"
FREE_LICENCE = re.compile(r"public domain|^pd|cc0|cc[ -]by(-sa)?[ -]?\d|cc[ -]by(-sa)?$|attribution|no restrictions", re.I)
NOT_FREE = re.compile(r"\bnc\b|non-?commercial|\bnd\b|no-?deriv|fair use|non-free", re.I)


def _get(url, headers=None, timeout=30):
    req = urllib.request.Request(url, headers=dict({"User-Agent": UA}, **(headers or {})))
    return urllib.request.urlopen(req, timeout=timeout).read()


def _json(url, headers=None):
    return json.loads(_get(url, headers).decode("utf-8"))


def _strip_html(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s or "")).strip()


def _free(meta):
    lic = _strip_html((meta.get("LicenseShortName") or {}).get("value", ""))
    usage = _strip_html((meta.get("UsageTerms") or {}).get("value", ""))
    restrict = _strip_html((meta.get("Restrictions") or {}).get("value", ""))
    text = " ".join([lic, usage])
    return bool(FREE_LICENCE.search(text)) and not NOT_FREE.search(text + " " + restrict), lic or usage


def _commons_info(titles):
    """imageinfo for Commons file titles → [{url, credit, licence, width, height, title}] (free licences only)."""
    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": "|".join(titles[:20]), "prop": "imageinfo",
                                "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1600})
    data = _json("https://commons.wikimedia.org/w/api.php?" + q)
    out = []
    for page in (data.get("query") or {}).get("pages", {}).values():
        info = (page.get("imageinfo") or [None])[0]
        if not info or not str(info.get("mime", "")).startswith("image/") or info.get("mime") == "image/svg+xml":
            continue
        meta = info.get("extmetadata") or {}
        ok, lic = _free(meta)
        if not ok:
            continue
        artist = _strip_html((meta.get("Artist") or {}).get("value", "")) or "Unknown author"
        full = info.get("thumburl") or info.get("url")
        out.append({"url": full, "thumb": re.sub(r"/\d+px-", "/400px-", full) if "px-" in (full or "") else full,
                    "source": "Wikimedia Commons", "page": info.get("descriptionurl", ""),
                    "credit": "%s, %s, via Wikimedia Commons" % (artist[:80], lic), "licence": lic,
                    "width": info.get("width", 0), "height": info.get("height", 0), "title": page.get("title", "")})
    return out


def person(name):
    """The best free photo of a named person: Wikipedia's lead image, else a Commons search."""
    q = urllib.parse.urlencode({"action": "query", "format": "json", "redirects": 1, "prop": "pageimages",
                                "piprop": "name", "titles": name})
    try:
        pages = (_json("https://en.wikipedia.org/w/api.php?" + q).get("query") or {}).get("pages", {})
        files = ["File:" + p["pageimage"] for p in pages.values() if p.get("pageimage")]
        if files:
            got = _commons_info(files)  # a non-free (fair use) lead image isn't on Commons, so it drops out here
            if got:
                return got[0]
    except Exception:
        pass
    return (commons_search(name + " portrait") or commons_search(name) or [None])[0]


def commons_search(query, n=8):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "list": "search", "srnamespace": 6, "srlimit": n,
                                "srsearch": query + " filetype:bitmap"})
    try:
        hits = (_json("https://commons.wikimedia.org/w/api.php?" + q).get("query") or {}).get("search", [])
        got = _commons_info([h["title"] for h in hits])
    except Exception:
        return []
    order = {h["title"]: i for i, h in enumerate(hits)}
    return sorted([g for g in got if min(g["width"], g["height"]) >= 500], key=lambda g: order.get(g["title"], 99))


WIDE = False  # True while pictures are found for a horizontal 16:9 video


def pexels(query, key):
    q = urllib.parse.urlencode({"query": query, "orientation": "landscape" if WIDE else "portrait", "per_page": 8})
    data = _json("https://api.pexels.com/v1/search?" + q, {"Authorization": key})
    return [{"url": p["src"].get("large2x") or p["src"]["original"], "thumb": p["src"].get("medium") or p["src"].get("small"),
             "width": p.get("width", 0), "height": p.get("height", 0), "source": "Pexels", "page": p.get("url", ""),
             "credit": "Photo by %s on Pexels" % p.get("photographer", "a Pexels photographer"), "licence": "Pexels License"}
            for p in data.get("photos", [])]


def pixabay(query, key):
    """Pixabay: free key (instant at pixabay.com/api/docs), commercial use, no attribution required (we credit anyway)."""
    q = urllib.parse.urlencode({"key": key, "q": query[:100], "image_type": "photo", "orientation": "horizontal" if WIDE else "vertical",
                                "safesearch": "true", "per_page": 10})
    data = _json("https://pixabay.com/api/?" + q)
    return [{"url": h.get("largeImageURL") or h.get("webformatURL"), "thumb": h.get("webformatURL") or h.get("previewURL"),
             "width": h.get("imageWidth", 0), "height": h.get("imageHeight", 0), "source": "Pixabay",
             "page": h.get("pageURL", ""), "credit": "Photo by %s on Pixabay" % (h.get("user") or "a Pixabay photographer"),
             "licence": "Pixabay Content License"} for h in data.get("hits", [])]


def unsplash(query, key):
    """Unsplash: free key (unsplash.com/developers, demo = 50 searches an hour), credit required."""
    q = urllib.parse.urlencode({"query": query, "per_page": 10, "orientation": "landscape" if WIDE else "portrait", "content_filter": "high"})
    data = _json("https://api.unsplash.com/search/photos?" + q, {"Authorization": "Client-ID " + key})
    out = []
    for p in data.get("results", []):
        u = p.get("urls") or {}
        name = (p.get("user") or {}).get("name") or "an Unsplash photographer"
        out.append({"url": u.get("regular") or u.get("full"), "thumb": u.get("small") or u.get("thumb"),
                    "width": p.get("width", 0), "height": p.get("height", 0), "source": "Unsplash",
                    "page": (p.get("links") or {}).get("html", ""), "credit": "Photo by %s on Unsplash" % name,
                    "licence": "Unsplash License", "track": (p.get("links") or {}).get("download_location", ""),
                    "track_key": key})
    return out


def openverse(query, tall=True):
    params = {"q": query, "license_type": "commercial,modification", "page_size": 8, "mature": "false"}
    if tall:
        params["aspect_ratio"] = "tall"
    q = urllib.parse.urlencode(params)
    data = _json("https://api.openverse.org/v1/images/?" + q)
    out = []
    for r in data.get("results", []):
        lic = ("CC %s %s" % (r.get("license", ""), r.get("license_version", ""))).replace("CC pdm", "Public domain").strip()
        if NOT_FREE.search(lic):
            continue
        out.append({"url": r.get("url"), "thumb": r.get("thumbnail") or r.get("url"), "width": r.get("width") or 0,
                    "height": r.get("height") or 0, "source": "Openverse", "page": r.get("foreign_landing_url", ""),
                    "credit": "%s by %s, %s (%s)" % (r.get("title") or "Photo", r.get("creator") or "unknown", lic.upper(),
                                                     r.get("source", "openverse")), "licence": lic})
    return out


def save(hit, path):
    """Download and save as JPEG (max 2000 px). Returns the path."""
    data = _get(hit["url"], timeout=60)
    if hit.get("track"):  # Unsplash asks apps to report each download
        try:
            _get(hit["track"], {"Authorization": "Client-ID " + hit.get("track_key", "")}, timeout=15)
        except Exception:
            pass
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(data)).convert("RGB")
        im.thumbnail((2000, 2000))
        im.save(path, "JPEG", quality=90)
    except ImportError:
        open(path, "wb").write(data)
    return path


def search_words(keyword, prompt):
    """A short stock-photo search from an image prompt: the keyword + the first few concrete words."""
    stop = set("a an the of in on at with and or for to from by vertical realistic cinematic photo image light mood "
               "lighting no text logos style shot close up wide soft warm cool dramatic natural scene detailed 9:16".split())
    words = [w for w in re.findall(r"[a-zA-Z]+", prompt.lower()) if w not in stop and len(w) > 2]
    return " ".join(dict.fromkeys([keyword] + words[:4]))


def remember(folder, kw, hit):
    d = os.path.join(folder, ".greenday")
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "credits.json")
    try:
        credits = json.load(open(p))
    except Exception:
        credits = {}
    credits[kw] = {"credit": hit["credit"], "page": hit.get("page", ""), "licence": hit.get("licence", "")}
    json.dump(credits, open(p, "w"), indent=1, ensure_ascii=False)


def credits(folder):
    try:
        return json.load(open(os.path.join(folder, ".greenday", "credits.json")))
    except Exception:
        return {}
