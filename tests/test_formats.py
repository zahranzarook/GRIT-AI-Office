"""The ready-made formats: every look plans one scene per line without the model, and the owner's settings are checked."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import formats, story, store, video  # noqa: E402


def _tj(lines):
    t, out = 0.3, []
    for i, s in enumerate(lines):
        out.append({"i": i, "beat": "story", "say": s, "start": t, "end": t + 2.0})
        t += 2.3
    return {"duration": t, "sentences": out}


class FormatsTest(unittest.TestCase):
    def setUp(self):
        self._ask = story._ask
        story._ask = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("offline"))
        self._svg = story._icon_svg
        story._icon_svg = lambda project, icon: "<path d='M0 0'/>"

    def tearDown(self):
        story._ask = self._ask
        story._icon_svg = self._svg

    def test_every_look_plans_offline(self):
        tj = _tj(["Here is something new.", "It costs just AED 49.", "Follow for more."])
        for look in formats.FORMATS:
            accent, scenes, g = formats.plan(tj, look, ".", None, [], "Test")
            self.assertEqual(len(scenes), 3, look)
            self.assertTrue(all(sc["kind"] == "fmt" and sc["fmt"]["part"] in formats.PARTS[look] for sc in scenes), look)
            self.assertRegex(accent, r"^#[0-9A-Fa-f]{6}$")
            if "cta" in formats.PARTS[look] or look == "hiring":
                self.assertTrue(scenes[-1]["fmt"]["cta"], look)
            self.assertIn(look, formats.PALETTE)

    def test_top5_counts_down(self):
        tj = _tj(["The 3 mistakes new bakers make.", "Number three: skipping the scale.", "Number two: rushing the rise.",
                  "And number one: cold butter.", "Follow for more."])
        _a, scenes, _g = formats.plan(tj, "top5", ".", None, [], "T")
        self.assertEqual([sc["fmt"]["rank"] for sc in scenes[1:4]], [3, 2, 1])

    def test_sale_finds_prices(self):
        tj = _tj(["Our summer sale is here!", "Get 30 percent off.", "Fudge cake now AED 79, was AED 110.", "Ends Sunday.", "Shop now."])
        _a, _s, g = formats.plan(tj, "sale", ".", None, [], "T")
        self.assertEqual(g["old_price"], "AED 110")
        self.assertEqual(g["price"], "AED 79")

    def test_settings_are_checked(self):
        s = formats.clean_settings("sale", {"size": "xl", "accent": "red", "bg": "#112233", "music_vol": 300, "badge": "circle", "currency": "AED-long"})
        self.assertEqual(s["size"], "m")
        self.assertNotIn("accent", s)
        self.assertEqual(s["bg"], "#112233")
        self.assertEqual(s["music_vol"], 100)
        self.assertEqual(s["badge"], "circle")
        self.assertEqual(len(s["currency"]), 8)

    def test_looks_are_listed_with_categories(self):
        ids = [x[0] for x in store.VIDEO_STYLES]
        for look in formats.FORMATS:
            self.assertIn(look, ids)
            self.assertIn(store.STYLE_CATEGORY[look], formats.CATEGORIES)
        self.assertTrue(all(i in store.STYLE_CATEGORY for i in ids))
        self.assertEqual(len(ids), len(set(ids)))

    def test_asking_for_a_look_by_name(self):
        self.assertEqual(video.look_asked("make a top 5 countdown about bread"), "top5")
        self.assertEqual(video.look_asked("a podcast clip from my interview"), "podcast")
        self.assertEqual(video.look_asked("breaking news style video"), "newsflash")

    def test_missing_music_turns_off(self):
        s = video.look_settings({"style_settings": {"sale": {"music": "chill"}}}, "sale")
        want = "chill" if os.path.isfile(os.path.join(video.PROJECT, "public", "music", "chill.mp3")) else "off"
        self.assertEqual(s["music"], want)

    def test_envelope_of_missing_file_is_empty(self):
        self.assertEqual(formats.envelope("/nonexistent.wav"), [])


if __name__ == "__main__":
    unittest.main()
