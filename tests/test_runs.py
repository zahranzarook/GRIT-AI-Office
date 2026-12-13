import os, tempfile, time, unittest
from core import store, agent, video


class RunNumberTests(unittest.TestCase):
    def setUp(self):
        self.saved = store.load("run_ids", {})

    def tearDown(self):
        store.save("run_ids", self.saved)

    def test_numbers_count_per_brand_per_day(self):
        store.save("run_ids", {})
        day = time.strftime("%d%m%Y")
        self.assertEqual(store.next_run_id("Sunny Bakes"), day + "-01")
        self.assertEqual(store.next_run_id("Sunny Bakes"), day + "-02")
        self.assertEqual(store.next_run_id("Other Brand"), day + "-01")
        self.assertEqual(store.next_run_id(""), day + "-01")  # no brand: "General"

    def test_outcome(self):
        self.assertEqual(agent._outcome([{"status": "done", "output": "all good"}]), "")
        self.assertEqual(agent._outcome([{"status": "error", "output": "x"}]), "error")
        self.assertEqual(agent._outcome([{"status": "done", "notes": "❌ ERROR: stopped early"}]), "error")
        self.assertEqual(agent._outcome(None), "")


class PreflightTests(unittest.TestCase):
    def test_missing_files_are_filled_or_left_out(self):
        root = tempfile.mkdtemp()
        auto = os.path.join(root, "src", "videos", "auto")
        os.makedirs(auto)
        os.makedirs(os.path.join(root, "public", "media"))
        open(os.path.join(root, "public", "media", "here.jpg"), "wb").write(b"x")
        import json
        json.dump({"voice": "v.wav", "scenes": [{"image": "media/here.jpg"}, {"image": "media/gone.jpg", "title": "t"}]},
                  open(os.path.join(auto, "episode.json"), "w"))
        json.dump({"duration": 2.0}, open(os.path.join(auto, "voice.timings.json"), "w"))
        old = video.PROJECT
        video.PROJECT = root
        try:
            fixed = video.preflight()
        finally:
            video.PROJECT = old
        ep = json.load(open(os.path.join(auto, "episode.json")))
        self.assertEqual(ep["scenes"][0]["image"], "media/here.jpg")
        self.assertNotIn("image", ep["scenes"][1])
        self.assertIn("media/gone.jpg", fixed)
        self.assertTrue(os.path.isfile(os.path.join(root, "public", "voice", "v.wav")))
        for n in video.ENGINE_SOUNDS:
            self.assertTrue(os.path.isfile(os.path.join(root, "public", "sfx", n + ".wav")))
        self.assertTrue(os.path.isfile(os.path.join(root, "public", "grain.png")))

    def test_render_error_is_readable(self):
        t = "Error: Error while downloading http://localhost:3000/public/sfx/pop.wav: Received a status code of 404\n    at x"
        self.assertIn("sfx/pop.wav", video._render_error(t))


if __name__ == "__main__":
    unittest.main()
