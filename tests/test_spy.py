"""Zane, the competitor spy: reads a website politely, spots what changed, reads a YouTube feed, exports."""
import http.server
import os
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import spy, store  # noqa: E402

SITE = {}


class _H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = SITE.get(self.path.split("?")[0])
        if body is None:
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/plain" if self.path.endswith(".txt") else "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *a):
        pass


FEED = """<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom" xmlns:yt="http://www.youtube.com/xml/schemas/2015"
 xmlns:media="http://search.yahoo.com/mrss/"><title>Sweet Crumbs</title>
<entry><yt:videoId>abc123def45</yt:videoId><title>3 cakes for Eid</title><published>2026-12-10T10:00:00+00:00</published>
<media:group><media:description>Our Eid range is here #eidcakes #dubaibakery</media:description>
<media:community><media:statistics views="4200"/></media:community></media:group></entry></feed>"""


class SpyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _H)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = "http://127.0.0.1:%d" % cls.srv.server_address[1]
        spy.time.sleep = lambda s: None  # no polite pause in tests

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()

    def setUp(self):
        self._data = store.DATA_DIR
        store.DATA_DIR = tempfile.mkdtemp()
        spy.ideas = lambda *a, **k: ["Run your own Eid bundle"]
        SITE.clear()
        SITE.update({
            "/robots.txt": "User-agent: *\nDisallow: /private\n",
            "/": '<html><head><title>Sweet Crumbs Bakery</title><meta name="description" content="Fresh cakes in Dubai">'
                 '</head><body><h1>Fresh sourdough every morning</h1><a href="/menu">Menu</a><a href="/private/x">x</a>'
                 '<a href="/order">Order now</a><p>Our sourdough loaves and sourdough cakes are baked fresh daily in Dubai.</p></body></html>',
            "/menu": "<html><head><title>Menu</title></head><body><h2>Cakes</h2><p>Chocolate cake AED 120 and carrot cake AED 95, baked daily.</p></body></html>",
            "/order": "<html><head><title>Order</title></head><body><button>Order online</button></body></html>",
            "/private/x": "<html><title>secret</title></html>",
        })

    def tearDown(self):
        store.DATA_DIR = self._data

    def test_reads_politely_and_spots_changes(self):
        c = spy.clean({"name": "Sweet Crumbs", "website": self.base})
        spy.save_competitors([c])
        first = spy.check(c)
        self.assertTrue(any(e["kind"] == "start" for e in first))
        snap = spy.history(c["id"])["snapshots"][-1]["web"]
        self.assertIn("AED 120", snap["prices"])
        self.assertIn("sourdough", snap["keywords"])
        self.assertFalse(any("/private" in u for u in snap["pages"]))  # robots.txt obeyed
        self.assertIn("Order online", snap["buttons"])
        # the next day: an offer, a price change and a new page
        SITE["/menu"] = SITE["/menu"].replace("AED 120", "AED 99") + "<p>Eid offer: 20% off all cakes this week!</p>"
        SITE["/"] = SITE["/"].replace('<a href="/order">', '<a href="/eid">Eid</a><a href="/order">')
        SITE["/eid"] = "<html><head><title>Eid specials</title></head><body>Eid boxes</body></html>"
        h = spy.history(c["id"])
        h["snapshots"][-1]["date"] = (spy.datetime.date.today() - spy.datetime.timedelta(days=1)).isoformat()
        spy._save_history(c["id"], h)
        kinds = {e["kind"] for e in spy.check(c)}
        self.assertTrue({"offer", "price", "page"} <= kinds, kinds)
        v = spy.view(c)
        self.assertTrue(v["offers"])
        self.assertEqual(v["ideas"], ["Run your own Eid bundle"])

    def test_site_that_says_no(self):
        SITE["/robots.txt"] = "User-agent: *\nDisallow: /\n"
        self.assertIn("error", spy.check_website(self.base + "/"))

    def test_youtube_feed(self):
        old = spy._get
        spy._get = lambda url, limit=0: FEED
        spy.youtube_key = lambda: ""
        try:
            y = spy.check_youtube("https://www.youtube.com/channel/UC1234567890123456789012")
        finally:
            spy._get = old
        self.assertEqual(y["videos"][0]["views"], 4200)
        self.assertIn("#eidcakes", y["videos"][0]["hashtags"])

    def test_youtube_with_key_and_insights(self):
        import json as _j
        def fake(url, limit=0, any_type=False):
            if "/channels?" in url:
                return _j.dumps({"items": [{"snippet": {"title": "Sweet Crumbs", "description": "Cakes", "country": "AE", "publishedAt": "2019-01-01T00:00:00Z"},
                                            "statistics": {"subscriberCount": "19000", "viewCount": "2400000", "videoCount": "212"},
                                            "contentDetails": {"relatedPlaylists": {"uploads": "UU1"}},
                                            "brandingSettings": {"channel": {"keywords": 'cakes "dubai bakery"'}}}]})
            if "/playlistItems?" in url:
                return _j.dumps({"items": [{"contentDetails": {"videoId": "v%d" % i}} for i in range(3)]})
            if "/videos?" in url:
                return _j.dumps({"items": [
                    {"id": "v0", "snippet": {"title": "3 Eid cakes?", "publishedAt": "2026-12-10T15:00:00Z", "tags": ["eid"], "description": "#eid"},
                     "statistics": {"viewCount": "1000", "likeCount": "50", "commentCount": "10"}, "contentDetails": {"duration": "PT45S"}},
                    {"id": "v1", "snippet": {"title": "Sourdough at 4am", "publishedAt": "2026-12-05T06:00:00Z"},
                     "statistics": {"viewCount": "5000", "likeCount": "100", "commentCount": "20"}, "contentDetails": {"duration": "PT8M3S"}},
                    {"id": "v2", "snippet": {"title": "Menu", "publishedAt": "2026-11-20T06:00:00Z"},
                     "statistics": {"viewCount": "300"}, "contentDetails": {"duration": "PT2M"}}]})
            return FEED
        old = spy._get
        spy._get = fake
        spy.youtube_key = lambda: "k"
        try:
            y = spy.check_youtube("https://www.youtube.com/channel/UC1234567890123456789012")
        finally:
            spy._get = old
        self.assertTrue(y["full"])
        self.assertEqual(y["subscribers"], 19000)
        self.assertEqual(len(y["videos"]), 3)
        self.assertTrue(y["videos"][0]["short"])
        self.assertEqual(y["videos"][1]["seconds"], 483)
        self.assertIn("dubai bakery", [k.strip('"') for k in y["channel_keywords"]])
        yesterday = {"date": "2026-12-13", "yt": {"views": {"v0": 400, "v1": 4900}, "total_views": 2390000, "subscribers": 18900}}
        st = spy.yt_stats([yesterday, {"date": "2026-12-14", "yt": y}])
        self.assertEqual(st["rising"][0]["id"], "v0")
        self.assertEqual(st["rising"][0]["gained"], 600)
        self.assertEqual(st["top"][0]["id"], "v1")
        self.assertEqual(st["shorts_share"], 33)
        self.assertEqual(sum(map(sum, st["heat"])), 3)
        self.assertEqual(st["titles"]["questions"], 33)

    @unittest.skipUnless(__import__("importlib").util.find_spec("docx") and __import__("importlib").util.find_spec("openpyxl"),
                         "needs python-docx and openpyxl")
    def test_pasted_posts_and_export(self):
        c = spy.clean({"name": "Sweet Crumbs", "website": self.base})
        spy.save_competitors([c])
        spy.check(c)
        posts = spy.add_posts(c["id"], "Eid sale! 20% off #eid #cakes\n\nNew menu is live #dubaifood")
        self.assertEqual(len(posts), 2)
        self.assertTrue(posts[0]["offer"])
        old = store.STUDIO_DIR
        store.STUDIO_DIR = tempfile.mkdtemp()
        try:
            out = spy.export(None)
        finally:
            store.STUDIO_DIR = old
        self.assertTrue(all(os.path.isfile(p) for p in out["files"]))
        self.assertIn("#eid", spy.view(c)["hashtags"])


if __name__ == "__main__":
    unittest.main()
