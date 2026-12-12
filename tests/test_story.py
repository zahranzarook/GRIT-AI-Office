"""Story looks: the planner never fails, labels become speakers, every look is a real style."""
import os
import tempfile
import unittest

os.environ.setdefault("AI_OFFICE_DATA", tempfile.mkdtemp())

from core import store, story, video  # noqa: E402

TJ = {"sentences": [{"say": "Why are you always broke at the end of the month?"},
                    {"say": "Rich people save 20 percent the day they get paid.", "who": "SARA"},
                    {"say": "Follow for more money tips."}]}


class StoryTest(unittest.TestCase):
    def setUp(self):
        self._ask = story._ask
        story._ask = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no model"))

    def tearDown(self):
        story._ask = self._ask

    def test_every_look_is_a_style(self):
        for k in video.STORY_LOOKS:
            self.assertIn(k, video.STYLE_NAMES)
            self.assertIn(k, story.LOOKS)

    def test_plan_without_model(self):
        for look in story.LOOKS:
            accent, scenes = story.plan(TJ, {}, look, video.PROJECT)
            self.assertTrue(accent.startswith("#"))
            self.assertEqual(len(scenes), 3)
            for sc in scenes:
                st = sc["story"]
                self.assertTrue(st["head"])
                self.assertIn(st["icon"], story.ICONS)
                self.assertIn(st["act"], story.ACTS)
            self.assertIn("20", scenes[1]["story"]["num"])
            self.assertTrue(scenes[2]["story"]["cta"])

    def test_bad_model_answer_is_replaced(self):
        story._ask = lambda *a, **k: {"lines": [{"n": 1, "head": "fresh bread", "icon": "nope", "act": "fly", "mood": "x", "num": "7"}]}
        _, scenes = story.plan(TJ, {}, "stick", video.PROJECT)
        st = scenes[0]["story"]
        self.assertNotEqual(st["head"], "fresh bread")
        self.assertIn(st["icon"], story.ICONS)
        self.assertEqual(st["num"], "")

    def test_chat_speakers_get_voices(self):
        sents = [{"say": "SARA: Did you like her photo?"}, {"say": "MIKE: My thumb slipped."}, {"say": "SARA: On 47 photos?"}]
        info, out = story.prepare(sents, "chat", "en-US-AvaMultilingualNeural")
        self.assertEqual(info["people"], ["SARA", "MIKE"])
        self.assertEqual(out[0]["say"], "Did you like her photo?")
        self.assertEqual(out[0]["voice"], out[2]["voice"])
        self.assertNotEqual(out[0]["voice"], out[1]["voice"])

    def test_narration_keeps_one_voice(self):
        info, out = story.prepare([{"say": "NARRATOR: Once upon a time."}, {"say": "Then it rained."}], "stick")
        self.assertEqual(info["people"], [])
        self.assertEqual(out[0]["say"], "Once upon a time.")
        self.assertNotIn("voice", out[0])


    def test_script_without_voiceover_still_makes_narration(self):
        real = video.ask_json
        video.ask_json = lambda *a, **k: {}  # the model couldn't pick out the narration
        try:
            title, sents, _ = video.narration("Keep bread in a paper bag. Never put it in the fridge. Freeze what you won't eat.",
                                              False, lambda m: None)
        finally:
            video.ask_json = real
        self.assertEqual(sents[0]["say"], "Keep bread in a paper bag.")
        self.assertEqual(sents[-1]["beat"], "cta")


if __name__ == "__main__":
    unittest.main()
