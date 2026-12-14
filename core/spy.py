"""Zane, the competitor spy: every day he reads each competitor's website and YouTube channel and keeps a history.

Websites: page titles, descriptions, headings, buttons, offers and prices, the words they use most, new and removed
pages. He reads politely: one visit a day, robots.txt obeyed, a clear name in every request.
YouTube: new videos, their titles, descriptions and hashtags from the channel's public feed (views too); subscribers,
total views and video tags only when the owner pastes a free YouTube Data API key (kept in the password store).
Nothing logs in anywhere and nothing is posted. What changed becomes the dashboard's timeline; the local model adds a
few ideas, marked as suggestions. Everything stays on this computer under data/spy/.
"""
import collections
import datetime
import html
import json
import os
import re
import threading
import time
import urllib.parse
import urllib.error
import urllib.request
import urllib.robotparser
from html.parser import HTMLParser

from . import store

UA = "Mozilla/5.0 (compatible; GRIT-AI-Office competitor check; once a day)"
SETTING = "spy_competitors"
KEY_USER, KEY_SERVICE = "youtube_key", "GRIT AI Office stock keys"
MAX_PAGES = 12
KEEP_DAYS = 120
LOCK = threading.Lock()
RUNNING = {"on": False, "who": "", "step": ""}
STOP = set("""a about above after again all also am an and any are as at be because been before being below between both
but by can could did do does doing down during each few for from further had has have having he her here hers him his how
i if in into is it its just me more most my no nor not now of off on once only or other our ours out over own same she
should so some such than that the their theirs them then there these they this those through to too under until up very
was we were what when where which while who whom why will with you your yours us get got new one two see use using via
per am pm etc www com http https html page home click here read more learn view all copyright rights reserved menu
privacy policy terms cookie cookies contact login sign log account search cart close open skip content main de la le et
el en del los las un une des aed usd eur gbp sar qar inr lkr dhs""".split())
OFFER = re.compile(r"(?i)(\b\d{1,2}\s?%\s?off\b|\bsave\s+\d+|\bsale\b|\bdiscount|\bdeal\b|\boffer\b|\bpromo|\bcoupon|\bfree\s+"
                   r"(delivery|shipping|trial|gift|consultation)|\bbuy\s+\d+\s+get|\blimited\s+time|\bends\s+(today|soon|on)|"
                   r"\bblack\s+friday|\bramadan|\beid\b|\bchristmas|\bnew\s+year|\bbundle\b|\bbogo\b)")
PRICE = re.compile(r"(?:(?:AED|USD|EUR|GBP|SAR|QAR|INR|LKR|Dhs?|Rs\.?)\s?\d[\d,]*(?:\.\d{1,2})?|[$€£₹]\s?\d[\d,]*(?:\.\d{1,2})?|"
                   r"\d[\d,]*(?:\.\d{1,2})?\s?(?:AED|USD|Dhs?|SAR|QAR))")
CTA = re.compile(r"(?i)^(book|buy|shop|order|get|start|try|join|sign up|subscribe|call|contact|download|claim|reserve|"
                 r"request|enquire|apply|grab|see|explore|discover)\b")


# ── where things live ──

def folder():
    p = os.path.join(store.DATA_DIR, "spy")
    os.makedirs(p, exist_ok=True)
    return p


def competitors():
    from . import db
    return db.get_setting(SETTING, []) or []


def save_competitors(items):
    from . import db
    db.set_settings({SETTING: items})


def history(cid):
    try:
        with open(os.path.join(folder(), "%s.json" % _safe_id(cid)), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"snapshots": [], "events": [], "ideas": [], "posts": []}


def _save_history(cid, h):
    cut = (datetime.date.today() - datetime.timedelta(days=KEEP_DAYS)).isoformat()
    h["snapshots"] = [s for s in h.get("snapshots", []) if s.get("date", "") >= cut][-KEEP_DAYS:]
    for snap in h["snapshots"][:-1]:  # older days keep just each video's views (for the trends), not the whole catalogue
        yt = snap.get("yt") or {}
        if yt.get("videos"):
            yt["views"] = {v["id"]: v.get("views", 0) for v in yt["videos"]}
            yt["latest"] = [v["id"] for v in yt["videos"][:20]]
            del yt["videos"]
    h["events"] = [e for e in h.get("events", []) if e.get("date", "") >= cut][-600:]
    path = os.path.join(folder(), "%s.json" % _safe_id(cid))
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(h, f, ensure_ascii=False)
    os.replace(tmp, path)


def _safe_id(cid):
    return re.sub(r"[^a-z0-9_-]", "", str(cid).lower())[:40] or "x"


def clean(c):
    """A competitor as the owner typed it, tidied: name, website, YouTube and social links (links only, never logins)."""
    out = {"id": _safe_id(c.get("id") or store.new_id("spy")), "name": str(c.get("name") or "").strip()[:60]}
    for k in ("website", "youtube", "instagram", "tiktok", "facebook", "linkedin", "x"):
        v = str(c.get(k) or "").strip()[:300]
        if v and k == "website" and not re.match(r"(?i)^https?://", v):
            v = "https://" + v
        out[k] = v
    out["brand"] = str(c.get("brand") or "")[:60]
    out["notes"] = str(c.get("notes") or "")[:2000]
    if not out["name"]:
        out["name"] = urllib.parse.urlparse(out.get("website") or "").netloc.replace("www.", "") or "Competitor"
    return out


# ── reading a website politely ──

class _Page(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.title, self.desc, self.keywords = "", "", ""
        self.heads, self.buttons, self.links, self.text = [], [], [], []
        self._tag, self._skip, self._buf, self._a = "", 0, [], None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style", "noscript", "svg"):
            self._skip += 1
        elif tag == "meta":
            name = (a.get("name") or a.get("property") or "").lower()
            if name in ("description", "og:description") and not self.desc:
                self.desc = (a.get("content") or "").strip()
            elif name == "keywords":
                self.keywords = (a.get("content") or "").strip()
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
            self._a = []
        if tag in ("title", "h1", "h2", "h3", "button"):
            self._tag, self._buf = tag, []

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "svg") and self._skip:
            self._skip -= 1
        elif tag == self._tag:
            t = " ".join("".join(self._buf).split())
            if t:
                if tag == "title":
                    self.title = self.title or t
                elif tag == "button":
                    self.buttons.append(t)
                else:
                    self.heads.append((tag, t))
            self._tag = ""
        elif tag == "a" and self._a is not None:
            t = " ".join("".join(self._a).split())
            if t and len(t) < 40 and CTA.match(t):
                self.buttons.append(t)
            self._a = None

    def handle_data(self, data):
        if self._skip:
            return
        if self._tag:
            self._buf.append(data)
        if self._a is not None:
            self._a.append(data)
        d = data.strip()
        if d:
            self.text.append(d)


def _get(url, limit=1_500_000, any_type=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en"})
    with urllib.request.urlopen(req, timeout=20) as r:
        kind = r.headers.get("Content-Type") or "text/html"
        if not any_type and "html" not in kind and "xml" not in kind:
            return ""
        return r.read(limit).decode(r.headers.get_content_charset() or "utf-8", "ignore")


def _robots(base):
    rp = urllib.robotparser.RobotFileParser()
    try:
        rp.parse(_get(urllib.parse.urljoin(base, "/robots.txt"), 200_000, any_type=True).splitlines())
    except urllib.error.HTTPError as e:
        rp.parse([] if e.code >= 400 else ["User-agent: *", "Disallow: /"])
    except Exception:
        rp.parse([])  # no robots.txt: everything public is fine to read once a day
    return rp


def _read(url):
    p = _Page()
    p.feed(_get(url))
    text = " ".join(p.text)
    return p, text


IMPORTANT = re.compile(r"(?i)(offer|deal|sale|promo|price|pricing|menu|service|product|shop|store|collection|package|plan|"
                       r"blog|news|event|new|about|course|book)")


def _pick_links(base, links):
    host = urllib.parse.urlparse(base).netloc.replace("www.", "")
    seen, out = set(), []
    for href in links:
        u = urllib.parse.urljoin(base, href.split("#")[0]).rstrip("/")
        pu = urllib.parse.urlparse(u)
        if pu.scheme not in ("http", "https") or pu.netloc.replace("www.", "") != host:
            continue
        if re.search(r"(?i)\.(jpg|jpeg|png|gif|webp|svg|pdf|zip|mp4|mp3|css|js)$", pu.path) or u in seen:
            continue
        seen.add(u)
        out.append(u)
    out.sort(key=lambda u: (0 if IMPORTANT.search(u) else 1, len(u)))
    return out[:MAX_PAGES - 1]


def _words(text, n=40):
    toks = [w for w in re.findall(r"[a-zA-Z][a-zA-Z'-]{2,}", text.lower()) if w not in STOP]
    c = collections.Counter(toks)
    bi = collections.Counter(" ".join(p) for p in zip(toks, toks[1:]) if p[0] != p[1])
    words = [w for w, k in c.most_common(n) if k > 1]
    pairs = [w for w, k in bi.most_common(n // 2) if k > 1]
    return words, pairs


def _sentences_with(rx, text, n=12):
    out = []
    for s in re.split(r"(?<=[.!?])\s+|\s{2,}|\n", text):
        s = " ".join(s.split())
        if 6 < len(s) < 180 and rx.search(s) and s not in out:
            out.append(s)
        if len(out) >= n:
            break
    return out


def check_website(base, step=None):
    step = step or (lambda s: None)
    rp = _robots(base)
    if not rp.can_fetch(UA, base):
        return {"error": "This website asks automated visitors not to read it (robots.txt), so Zane leaves it alone."}
    step("Reading %s" % urllib.parse.urlparse(base).netloc)
    home, text = _read(base)
    pages = {base.rstrip("/"): {"title": home.title, "desc": home.desc}}
    all_text, heads, buttons = [text], list(home.heads), list(home.buttons)
    for u in _pick_links(base, home.links):
        if not rp.can_fetch(UA, u):
            continue
        time.sleep(1.2)  # gentle: one page at a time
        try:
            p, t = _read(u)
        except Exception:
            continue
        pages[u] = {"title": p.title, "desc": p.desc}
        all_text.append(t)
        heads += p.heads
        buttons += p.buttons
    full = "\n".join(all_text)
    words, pairs = _words(" ".join([full] + [h for _t, h in heads] + [home.title, home.desc]))
    prices = []
    for m in PRICE.finditer(full):
        v = " ".join(m.group(0).split()).rstrip(",.")
        if v not in prices:
            prices.append(v)
    return {"pages": pages, "title": home.title, "desc": home.desc, "meta_keywords": home.keywords,
            "headings": _uniq([h for _t, h in heads])[:40], "buttons": _uniq(buttons)[:20],
            "offers": _sentences_with(OFFER, full), "prices": prices[:30], "keywords": words[:30], "phrases": pairs[:15],
            "hashtags": _uniq(re.findall(r"(?<!\w)#[A-Za-z][\w]{2,30}", full))[:20]}


def _uniq(xs):
    out = []
    for x in xs:
        x = " ".join(str(x).split())
        if x and x not in out:
            out.append(x)
    return out


# ── YouTube: the public feed, plus numbers when the owner gave a key ──

def youtube_key():
    from . import tools
    try:
        return tools.keychain_get(KEY_USER, KEY_SERVICE) or ""
    except Exception:
        return ""


def channel_id(link):
    link = (link or "").strip()
    m = re.search(r"(UC[\w-]{22})", link)
    if m:
        return m.group(1)
    handle = link if link.startswith("@") else ""
    m = re.search(r"youtube\.com/(@[\w.-]+|c/[\w.-]+|user/[\w.-]+)", link)
    if m:
        handle = m.group(1)
    if not handle:
        return ""
    page = _get("https://www.youtube.com/" + handle.lstrip("/"), 2_000_000)
    m = re.search(r'"(?:externalId|channelId)":"(UC[\w-]{22})"', page) or re.search(r'channel_id=(UC[\w-]{22})', page)
    return m.group(1) if m else ""


def check_youtube(link, step=None):
    step = step or (lambda s: None)
    cid = channel_id(link)
    if not cid:
        return {"error": "Couldn't find that YouTube channel. Paste the channel's link (youtube.com/@name)."}
    step("Reading their YouTube channel")
    import xml.etree.ElementTree as ET
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}
    root = ET.fromstring(_get("https://www.youtube.com/feeds/videos.xml?channel_id=" + cid))
    videos = []
    for e in root.findall("a:entry", ns):
        g = e.find("m:group", ns)
        desc = (g.findtext("m:description", "", ns) if g is not None else "") or ""
        st = g.find("m:community/m:statistics", ns) if g is not None else None
        videos.append({"id": e.findtext("yt:videoId", "", ns), "title": e.findtext("a:title", "", ns),
                       "published": (e.findtext("a:published", "", ns) or "")[:10], "at": e.findtext("a:published", "", ns) or "", "desc": desc[:600],
                       "views": int(st.get("views", 0)) if st is not None else 0,
                       "hashtags": _uniq(re.findall(r"(?<!\w)#[\w]{2,30}", desc))[:10], "tags": []})
    out = {"channel": cid, "name": root.findtext("a:title", "", ns), "videos": videos[:15], "full": False}
    key = youtube_key()
    if key:
        try:
            out.update(_youtube_api(cid, key, step))
        except Exception as e:
            out["key_error"] = "The YouTube key didn't work (%s)." % str(e)[:80]
    return out


YT_MAX = 200  # latest uploads read with a key: 8 small requests a day per competitor, far inside the free quota


def _yt(path, key, **q):
    q["key"] = key
    return json.loads(_get("https://www.googleapis.com/youtube/v3/%s?%s" % (path, urllib.parse.urlencode(q)), 5_000_000, any_type=True))


def _seconds(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def _youtube_api(cid, key, step):
    """The channel and its latest uploads from the official YouTube Data API (public data only)."""
    step("Reading their YouTube numbers")
    ch = _yt("channels", key, part="snippet,statistics,contentDetails,brandingSettings", id=cid)["items"][0]
    st, sn = ch.get("statistics", {}), ch.get("snippet", {})
    uploads = ch.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads", "")
    ids, token = [], ""
    while uploads and len(ids) < YT_MAX:
        q = {"part": "contentDetails", "playlistId": uploads, "maxResults": 50}
        if token:
            q["pageToken"] = token
        r = _yt("playlistItems", key, **q)
        ids += [it["contentDetails"]["videoId"] for it in r.get("items", [])]
        token = r.get("nextPageToken")
        if not token:
            break
    videos = []
    for i in range(0, len(ids[:YT_MAX]), 50):
        for it in _yt("videos", key, part="snippet,statistics,contentDetails", id=",".join(ids[i:i + 50]), maxResults=50).get("items", []):
            vs, vst, vc = it.get("snippet", {}), it.get("statistics", {}), it.get("contentDetails", {})
            secs = _seconds(vc.get("duration"))
            desc = vs.get("description") or ""
            videos.append({"id": it["id"], "title": vs.get("title", ""), "published": (vs.get("publishedAt") or "")[:10],
                           "at": vs.get("publishedAt") or "", "desc": desc[:600], "views": int(vst.get("viewCount", 0) or 0),
                           "likes": int(vst.get("likeCount", 0) or 0), "comments": int(vst.get("commentCount", 0) or 0),
                           "seconds": secs, "short": 0 < secs <= 60 or (secs <= 180 and "#short" in (desc + " " + vs.get("title", "")).lower()),
                           "tags": (vs.get("tags") or [])[:20], "hashtags": _uniq(re.findall(r"(?<!\w)#[\w]{2,30}", desc + " " + vs.get("title", "")))[:12]})
    videos.sort(key=lambda v: v.get("at", ""), reverse=True)
    brand = ch.get("brandingSettings", {}).get("channel", {})
    return {"full": True, "videos": videos, "name": sn.get("title", ""), "about": (sn.get("description") or "")[:800],
            "country": sn.get("country", ""), "since": (sn.get("publishedAt") or "")[:10],
            "channel_keywords": re.findall(r'"[^"]+"|\S+', brand.get("keywords") or "")[:30],
            "subscribers": int(st.get("subscriberCount", 0) or 0) if not st.get("hiddenSubscriberCount") else None,
            "total_views": int(st.get("viewCount", 0) or 0), "video_count": int(st.get("videoCount", 0) or 0)}


# ── today vs last time → timeline events ──

def _diff(prev, cur, today):
    ev = []
    add = lambda kind, text, detail="": ev.append({"date": today, "kind": kind, "text": text[:220], "detail": detail[:400]})
    w0, w1 = (prev or {}).get("web") or {}, cur.get("web") or {}
    if w1 and not w1.get("error"):
        if not w0:
            add("start", "Started watching their website (%d pages)" % len(w1.get("pages", {})))
        else:
            p0, p1 = w0.get("pages", {}), w1.get("pages", {})
            for u in p1:
                if u not in p0:
                    add("page", "New page: %s" % (p1[u].get("title") or u), u)
            for u in p0:
                if u not in p1:
                    add("page", "Page gone: %s" % (p0[u].get("title") or u), u)
            for u in p1:
                if u in p0 and p1[u].get("title") and p0[u].get("title") and p1[u]["title"] != p0[u]["title"]:
                    add("seo", "Changed a page title to “%s”" % p1[u]["title"], "was: " + p0[u]["title"])
            if w1.get("desc") and w0.get("desc") and w1["desc"] != w0["desc"]:
                add("seo", "New website description: “%s”" % w1["desc"][:160])
            for o in w1.get("offers", []):
                if o not in w0.get("offers", []):
                    add("offer", o)
            for o in w0.get("offers", []):
                if o not in w1.get("offers", []):
                    add("offer_end", "Offer no longer shown: %s" % o)
            new_p = [x for x in w1.get("prices", []) if x not in w0.get("prices", [])]
            gone_p = [x for x in w0.get("prices", []) if x not in w1.get("prices", [])]
            if new_p:
                add("price", "New prices on the site: %s" % ", ".join(new_p[:8]), ("gone: " + ", ".join(gone_p[:8])) if gone_p else "")
            new_k = [k for k in w1.get("keywords", [])[:20] if k not in w0.get("keywords", [])]
            if new_k:
                add("keyword", "Now using more: %s" % ", ".join(new_k[:8]))
            for b in w1.get("buttons", []):
                if b not in w0.get("buttons", []):
                    add("cta", "New button: “%s”" % b)
    y0, y1 = (prev or {}).get("yt") or {}, cur.get("yt") or {}
    if y1 and not y1.get("error"):
        old = {v["id"] for v in y0.get("videos", [])} | set((y0.get("views") or {}).keys())
        if not y0:
            add("start", "Started watching their YouTube channel (%d recent videos)" % len(y1.get("videos", [])))
        else:
            for v in y1.get("videos", []):
                if v["id"] not in old:
                    add("video", "New video: %s" % v["title"], "https://www.youtube.com/watch?v=" + v["id"])
            if y1.get("subscribers") and y0.get("subscribers") and y1["subscribers"] != y0["subscribers"]:
                d = y1["subscribers"] - y0["subscribers"]
                add("growth", "YouTube subscribers %s%s (now %s)" % ("+" if d > 0 else "", "{:,}".format(d), "{:,}".format(y1["subscribers"])))
    for k in ("web", "yt"):
        e = (cur.get(k) or {}).get("error")
        if e and e != ((prev or {}).get(k) or {}).get("error"):
            add("problem", e)
    return ev


def check(c, step=None):
    """One competitor, now: read, compare with the last check, keep the history. Returns the new events."""
    step = step or (lambda s: None)
    h = history(c["id"])
    prev = h["snapshots"][-1] if h.get("snapshots") else None
    today = datetime.date.today().isoformat()
    cur = {"date": today, "at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
    if c.get("website"):
        try:
            cur["web"] = check_website(c["website"], step)
        except Exception as e:
            cur["web"] = {"error": "Couldn't read their website: %s" % (str(e)[:100] or "no answer")}
    if c.get("youtube"):
        try:
            cur["yt"] = check_youtube(c["youtube"], step)
        except Exception as e:
            cur["yt"] = {"error": "Couldn't read their YouTube channel: %s" % (str(e)[:100] or "no answer")}
    events = _diff(prev, cur, today)
    h["snapshots"] = [s for s in h.get("snapshots", []) if s.get("date") != today] + [cur]
    h["events"] = h.get("events", []) + events
    if events or not h.get("ideas"):
        h["ideas"] = ideas(c, cur, h["events"][-25:], step)
    _save_history(c["id"], h)
    return events


def ideas(c, cur, events, step=None):
    """A few things the owner could do in response, from the local model. Empty when no model answers."""
    from . import llm
    (step or (lambda s: None))("Thinking about what you could do")
    web, yt = cur.get("web") or {}, cur.get("yt") or {}
    facts = {"competitor": c["name"], "recent_changes": [e["text"] for e in events][-15:], "offers": web.get("offers", [])[:8],
             "prices": web.get("prices", [])[:10], "top_keywords": web.get("keywords", [])[:15], "headings": web.get("headings", [])[:12],
             "youtube_latest": [v["title"] for v in yt.get("videos", [])][:8],
             "youtube_most_viewed": ["%s (%s views)" % (v["title"], v.get("views", 0)) for v in sorted(yt.get("videos", []), key=lambda v: -v.get("views", 0))[:6]],
             "youtube_tags": [t for v in yt.get("videos", [])[:30] for t in v.get("tags", [])][:20]}
    brand = next((b for b in store.brands() if b.get("id") == c.get("brand")), None) or (store.brands() or [{}])[0]
    prompt = ("You help a small business owner react to a competitor. Their business: %s. Here is what the competitor shows "
              "publicly:\n%s\n\nGive 3 short, practical ideas the owner could act on this week (an offer, a post idea, a keyword "
              "to use, a gap to fill). Only use the facts given. JSON: {\"ideas\": [\"...\", \"...\", \"...\"]}"
              % ((brand.get("about") or brand.get("name") or "")[:300], json.dumps(facts, ensure_ascii=False)[:3500]))
    try:
        out = llm.chat([{"role": "user", "content": prompt}], schema={"type": "object", "properties": {"ideas": {
            "type": "array", "items": {"type": "string"}}}, "required": ["ideas"]}, temperature=0.5, timeout=240)
        got = json.loads(out) if isinstance(out, str) else out
        return [str(x)[:300] for x in (got.get("ideas") or [])][:4]
    except Exception:
        return []


def add_posts(cid, text):
    """Captions the owner pasted from their social posts or ads: kept with the competitor, read for hashtags and offers."""
    h = history(cid)
    for block in [b.strip() for b in re.split(r"\n\s*\n", text or "") if b.strip()][:30]:
        h.setdefault("posts", []).append({"date": datetime.date.today().isoformat(), "text": block[:2200],
                                          "hashtags": _uniq(re.findall(r"(?<!\w)#[\w]{2,30}", block))[:15],
                                          "offer": bool(OFFER.search(block))})
    h["posts"] = h["posts"][-200:]
    _save_history(cid, h)
    return h["posts"]


# ── the dashboard's view of one competitor ──

def view(c):
    h = history(c["id"])
    snaps = h.get("snapshots", [])
    last = snaps[-1] if snaps else {}
    web, yt = last.get("web") or {}, last.get("yt") or {}
    week = (datetime.date.today() - datetime.timedelta(days=7)).isoformat()
    posts = h.get("posts", [])
    tags = collections.Counter(t.lower() for v in yt.get("videos", []) for t in v.get("hashtags", []) + v.get("tags", []))
    tags.update(t.lower() for p in posts for t in p.get("hashtags", []))
    tags.update(t.lower() for t in web.get("hashtags", []))
    videos = yt.get("videos", [])
    per_week = round(len([v for v in videos if v.get("published", "") >= (datetime.date.today() - datetime.timedelta(days=28)).isoformat()]) / 4, 1)
    evs = sorted(enumerate(h.get("events", [])), key=lambda x: (x[1].get("date", ""), x[0]), reverse=True)
    return {"competitor": c, "checked": last.get("at", ""), "events": [e for _i, e in evs][:80],
            "new_this_week": len([e for e in h.get("events", []) if e.get("date", "") >= week and e["kind"] not in ("start", "problem")]),
            "offers": web.get("offers", []), "prices": web.get("prices", []), "keywords": web.get("keywords", []),
            "phrases": web.get("phrases", []), "headings": web.get("headings", [])[:15], "buttons": web.get("buttons", []),
            "title": web.get("title", ""), "desc": web.get("desc", ""), "pages": len(web.get("pages", {})),
            "web_error": web.get("error", ""), "yt_error": yt.get("error", "") or yt.get("key_error", ""),
            "videos": videos, "videos_per_week": per_week, "subscribers": yt.get("subscribers"),
            "total_views": yt.get("total_views"), "hashtags": [t for t, _n in tags.most_common(20)],
            "growth": [{"date": s["date"], "subs": (s.get("yt") or {}).get("subscribers"), "pages": len((s.get("web") or {}).get("pages", {})),
                        "offers": len((s.get("web") or {}).get("offers", []))} for s in snaps][-60:],
            "ideas": h.get("ideas", []), "posts": list(reversed(posts))[:30], "has_key": bool(youtube_key()),
            "yt": yt_stats(snaps), "page_list": [{"url": u, "title": p.get("title", "")} for u, p in (web.get("pages") or {}).items()]}


def yt_stats(snaps):
    """Everything the YouTube tab shows, worked out from the latest catalogue and the daily view counts."""
    last = next((s.get("yt") for s in reversed(snaps) if (s.get("yt") or {}).get("videos")), None) or {}
    vids = last.get("videos", [])
    if not vids:
        return {}
    today = datetime.date.today()
    recent = [v for v in vids if v.get("published", "") >= (today - datetime.timedelta(days=90)).isoformat()]
    base = recent or vids[:20]
    views = [v.get("views", 0) for v in base]
    eng = [(v.get("likes", 0) + v.get("comments", 0)) / float(v["views"]) for v in base if v.get("views")]
    # views gained since the day before (the latest catalogue vs the previous day's counts)
    prev = None
    for s in reversed(snaps[:-1]):
        y = s.get("yt") or {}
        if y.get("views") or y.get("videos"):
            prev = y.get("views") or {v["id"]: v.get("views", 0) for v in y.get("videos", [])}
            break
    rising = []
    if prev:
        for v in vids:
            if v["id"] in prev and v.get("views", 0) > prev[v["id"]]:
                rising.append(dict(v, gained=v["views"] - prev[v["id"]]))
        rising.sort(key=lambda v: -v["gained"])
    # uploads per week, last 12 weeks (oldest first)
    weeks = []
    for w in range(11, -1, -1):
        start = today - datetime.timedelta(days=today.weekday() + 7 * w)
        end = start + datetime.timedelta(days=7)
        weeks.append({"week": start.isoformat(), "n": len([v for v in vids if start.isoformat() <= v.get("published", "") < end.isoformat()])})
    # when they post: weekday × hour on this computer's clock
    heat = [[0] * 24 for _ in range(7)]
    for v in vids[:120]:
        try:
            t = datetime.datetime.strptime(v["at"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=datetime.timezone.utc).astimezone()
            heat[t.weekday()][t.hour] += 1
        except (KeyError, ValueError):
            pass
    tags = collections.Counter(t.lower() for v in vids for t in v.get("tags", []) + v.get("hashtags", []))
    top = sorted(vids, key=lambda v: -v.get("views", 0))
    best = top[:max(5, len(top) // 5)]
    tw = collections.Counter(w for v in best for w in set(re.findall(r"[a-z][a-z'-]{2,}", v["title"].lower())) if w not in STOP)
    titles = [v["title"] for v in vids]
    n = float(len(titles)) or 1
    shorts = [v for v in vids if v.get("short")]
    secs = sorted(v.get("seconds", 0) for v in vids if v.get("seconds"))
    subs = [{"date": s["date"], "subs": (s.get("yt") or {}).get("subscribers"), "views": (s.get("yt") or {}).get("total_views")}
            for s in snaps if (s.get("yt") or {}).get("total_views") is not None]
    return {"full": bool(last.get("full")), "count": len(vids), "about": last.get("about", ""), "country": last.get("country", ""),
            "since": last.get("since", ""), "channel_keywords": last.get("channel_keywords", []), "video_count": last.get("video_count"),
            "avg_views": int(sum(views) / len(views)) if views else 0, "median_views": sorted(views)[len(views) // 2] if views else 0,
            "engagement": round(100 * sum(eng) / len(eng), 2) if eng else None,
            "top": top[:10], "rising": rising[:6], "weeks": weeks, "heat": heat,
            "tags": tags.most_common(30), "title_words": [w for w, _k in tw.most_common(15)],
            "titles": {"avg_len": int(sum(len(t) for t in titles) / n), "numbers": int(100 * len([t for t in titles if re.search(r"\d", t)]) / n),
                       "questions": int(100 * len([t for t in titles if "?" in t]) / n),
                       "emoji": int(100 * len([t for t in titles if re.search(u"[\U0001F300-\U0001FAFF\u2600-\u27BF]", t)]) / n),
                       "caps": int(100 * len([t for t in titles if re.search(r"\b[A-Z]{3,}\b", t)]) / n)},
            "shorts_share": int(100 * len(shorts) / n), "median_len": secs[len(secs) // 2] if secs else 0,
            "shorts_avg": int(sum(v.get("views", 0) for v in shorts) / len(shorts)) if shorts else 0,
            "long_avg": int(sum(v.get("views", 0) for v in vids if not v.get("short")) / max(1, len(vids) - len(shorts))),
            "growth": subs[-60:]}


def summary():
    out = []
    for c in competitors():
        v = view(c)
        out.append({"id": c["id"], "name": c["name"], "website": c.get("website", ""), "checked": v["checked"],
                    "new_this_week": v["new_this_week"], "offers": len(v["offers"]), "latest": (v["events"][0]["text"] if v["events"] else ""),
                    "subscribers": v["subscribers"], "videos_per_week": v["videos_per_week"],
                    "problem": v["web_error"] or v["yt_error"]})
    return out


# ── running: one competitor, all of them, or the daily round ──

def run_all(step=None, only=None):
    step = step or (lambda s: None)
    if RUNNING["on"]:
        return []
    RUNNING.update(on=True)
    events = []
    try:
        for c in competitors():
            if only and c["id"] != only:
                continue
            RUNNING.update(who=c["name"])
            step("Watching %s" % c["name"])
            try:
                events += [dict(e, who=c["name"]) for e in check(c, lambda s: (RUNNING.update(step=s), step(s)))]
            except Exception as e:
                step("%s: %s" % (c["name"], str(e)[:120]))
    finally:
        RUNNING.update(on=False, who="", step="")
    return events


def start(only=None):
    if RUNNING["on"]:
        return False
    threading.Thread(target=run_all, kwargs={"only": only}, daemon=True).start()
    return True


def due():
    """Competitors not checked today (the daily round catches up when the office opens)."""
    today = datetime.date.today().isoformat()
    return [c for c in competitors() if not any(s.get("date") == today for s in history(c["id"]).get("snapshots", [])[-1:])]


def keep_watching():
    """Once a day, from 9:00 (or as soon as the office opens after that)."""
    time.sleep(90)
    while True:
        try:
            if datetime.datetime.now().hour >= 9 and due() and not RUNNING["on"]:
                run_all()
        except Exception:
            pass
        time.sleep(1800)


def report_text(cids=None):
    """Everything on the dashboard as one plain report (Word export and the bot's run output)."""
    parts = []
    for c in competitors():
        if cids and c["id"] not in cids:
            continue
        v = view(c)
        lines = ["## %s" % c["name"], "Last checked: %s" % (v["checked"] or "not yet")]
        if c.get("website"):
            lines.append("Website: %s (%d pages read)" % (c["website"], v["pages"]))
        if v["subscribers"] is not None:
            lines.append("YouTube: {:,} subscribers".format(v["subscribers"]))
        if v["videos"]:
            lines.append("Videos per week (last 4 weeks): %s" % v["videos_per_week"])
        if v["events"]:
            lines += ["", "### What changed"] + ["- %s · %s" % (e["date"], e["text"]) for e in v["events"][:25]]
        if v["offers"]:
            lines += ["", "### Offers on their site"] + ["- " + o for o in v["offers"]]
        if v["prices"]:
            lines += ["", "### Prices seen", ", ".join(v["prices"])]
        if v["keywords"]:
            lines += ["", "### Words they use most", ", ".join(v["keywords"][:20])]
        if v["hashtags"]:
            lines += ["", "### Hashtags and tags", " ".join(v["hashtags"])]
        if v["videos"]:
            lines += ["", "### Latest videos"] + ["- %s · %s (%s views)" % (x["published"], x["title"], "{:,}".format(x.get("views", 0))) for x in v["videos"][:10]]
        y = v.get("yt") or {}
        if y:
            lines += ["", "### YouTube insights", "Average views (last 90 days): {:,}".format(y["avg_views"]),
                      "Engagement (likes + comments ÷ views): %s%%" % (y["engagement"] if y["engagement"] is not None else "n/a"),
                      "Shorts: %d%% of uploads · Shorts average {:,} views · long videos average {:,} views".format(y["shorts_avg"], y["long_avg"]) % y["shorts_share"],
                      "Words in their best titles: " + ", ".join(y["title_words"][:10])]
            lines += ["Most viewed:"] + ["- %s ({:,} views)".format(x.get("views", 0)) % x["title"] for x in y["top"][:5]]
        if v["ideas"]:
            lines += ["", "### Ideas for you (suggestions)"] + ["- " + i for i in v["ideas"]]
        parts.append("\n".join(lines))
    return "\n\n".join(parts) or "No competitors added yet."


def export(cids, brand_id=""):
    """Word report + Excel sheet in the brand's folder › Competitors. Returns the paths."""
    from . import hire, word
    b = next((x for x in store.brands() if x.get("id") == brand_id), None)
    out_dir = store.brand_dir(b, "Competitors") if b else os.path.join(store.STUDIO_DIR, "Competitors")
    os.makedirs(out_dir, exist_ok=True)
    stamp = datetime.date.today().isoformat()
    docx = word.save_docx(out_dir, "Competitor watch %s" % stamp, report_text(cids), "Made by Zane, your competitor spy")
    xl = hire._xl()
    wb = xl.Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws.append(["Competitor", "Website", "Last checked", "Changes this week", "Offers", "YouTube subscribers", "Videos per week"])
    tl = wb.create_sheet("Timeline")
    tl.append(["Competitor", "Date", "What", "Kind", "Detail"])
    kw = wb.create_sheet("Keywords")
    kw.append(["Competitor", "Word", "Rank"])
    vid = wb.create_sheet("Videos")
    vid.append(["Competitor", "Published", "Title", "Views", "Likes", "Comments", "Engagement %", "Length (s)", "Short", "Hashtags and tags", "Link"])
    of = wb.create_sheet("Offers")
    of.append(["Competitor", "Offer", "Seen"])
    for c in competitors():
        if cids and c["id"] not in cids:
            continue
        v = view(c)
        ws.append([c["name"], c.get("website", ""), v["checked"], v["new_this_week"], len(v["offers"]), v["subscribers"] or "", v["videos_per_week"]])
        for e in v["events"]:
            tl.append([c["name"], e["date"], e["text"], e["kind"], e.get("detail", "")])
        for i, w in enumerate(v["keywords"], 1):
            kw.append([c["name"], w, i])
        for x in v["videos"]:
            vw = x.get("views", 0)
            vid.append([c["name"], x["published"], x["title"], vw, x.get("likes", ""), x.get("comments", ""),
                        round(100.0 * (x.get("likes", 0) + x.get("comments", 0)) / vw, 2) if vw and "likes" in x else "",
                        x.get("seconds", ""), "yes" if x.get("short") else "", " ".join(x.get("hashtags", []) + x.get("tags", [])),
                        "https://www.youtube.com/watch?v=" + x["id"]])
        for o in v["offers"]:
            of.append([c["name"], o, v["checked"]])
    for sh in wb.worksheets:
        for col in sh.columns:
            sh.column_dimensions[col[0].column_letter].width = min(60, max(12, max(len(str(x.value or "")) for x in col) + 2))
    xlsx = os.path.join(out_dir, "%s Competitor watch.xlsx" % stamp)
    wb.save(xlsx)
    return {"folder": out_dir, "files": [docx, xlsx]}


def unescape(s):
    return html.unescape(s or "")
