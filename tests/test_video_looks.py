"""Video looks: neutral presets chosen per brand, custom looks, and the animated cartoon's casting and staging
(with no model available, it still reads the cast and the places from the script)."""
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from core import anim, db, llm, gemini, store, tools  # noqa: E402


class LookTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="aio-looks-")
        db.close()
        db.DATA_DIR = store.DATA_DIR = os.path.join(self.dir, "data")
        self._chat, self._key = llm.chat, gemini.has_key
        gemini.has_key = lambda: False

    def tearDown(self):
        llm.chat, gemini.has_key = self._chat, self._key
        db.close()
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_presets_have_neutral_names(self):
        ids = [s[0] for s in store.VIDEO_STYLES]
        self.assertIn("anim", ids)
        text = " ".join(" ".join(s) for s in store.VIDEO_STYLES).lower()
        for name in ("legendopedia", "grittech", "digital comedy", "dcc", "grok"):
            self.assertNotIn(name, text)

    def test_brand_picks_its_look(self):
        b = {"id": "b1", "name": "Pets Daily", "video_style": "anim"}
        store.save_brands([b])
        self.assertEqual(store.video_style("b1"), "anim")
        self.assertEqual(store.style_key("b1"), "anim")
        self.assertTrue(tools.is_video_task("make something", "b1") is False)
        store.save_settings({"custom_styles": [{"id": "x", "name": "Pastel", "base": "captions", "accent": "#ff00aa"}]})
        store.save_brands([dict(b, video_style="custom:x")])
        self.assertEqual(store.video_style("b1"), "captions")
        self.assertEqual(store.video_style({"id": "nope"}), "")

    def test_cartoon_without_a_model(self):
        def down(*a, **k):
            raise RuntimeError("no model")
        llm.chat = down
        script = "A funny couple and their cat in the kitchen."
        sents = [{"say": "NARRATOR: Tom cooked dinner in the kitchen."}, {"say": "MIA: That smells amazing."},
                 {"say": "TOM: Where did the fish go?"}, {"say": "Follow Pets Daily for more."}]
        info, lines = anim.prepare(sents, script, lambda s: None, "en-US-AndrewNeural")
        kinds = {a["name"].upper(): a["kind"] for a in info["cast"]}
        self.assertEqual(kinds.get("MIA"), "person")
        self.assertEqual(kinds.get("TOM"), "person")
        self.assertIn("cat", kinds.values())
        self.assertEqual([x["who"] for x in lines], ["", "mia", "tom", ""])
        self.assertEqual(lines[0]["say"], "Tom cooked dinner in the kitchen.")
        self.assertEqual(lines[0]["voice"], "en-US-AndrewNeural")
        self.assertNotEqual(lines[1]["voice"], lines[2]["voice"])  # each character has their own voice
        tj = {"sentences": [{"say": x["say"]} for x in lines]}
        accent, scenes = anim.plan(tj, lines, info)
        self.assertEqual(len(scenes), 4)
        self.assertEqual(scenes[0]["anim"]["set"], "kitchen")
        self.assertEqual(scenes[1]["anim"]["talker"], "mia")
        self.assertTrue(scenes[-1]["anim"]["cta"])
        for sc in scenes:
            self.assertIn(sc["anim"]["action"], anim.ACTIONS)
            self.assertTrue(sc["anim"]["who"])

    def test_plain_dialogue_script_keeps_every_line(self):
        from core import video
        script = "NARRATOR: Tom cooked dinner.\nTOM: Dinner is ready.\nMIA: It smells amazing.\nCAT: Where is my fish?\n"
        title, sents, _ = video._narration(script, False, lambda s: None)
        self.assertEqual(title, "")
        self.assertEqual(len(sents), 5)  # four lines + the follow line
        self.assertTrue(sents[1]["say"].startswith("TOM:"))
        self.assertIsNone(video.videos_dir(None))  # a folder of no brand: the video stays in that folder


if __name__ == "__main__":
    unittest.main()
