"""Team members answer questions about their work from their real work record, and questions aren't run as jobs."""
import datetime
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import agent, llm, spy, store, workmem  # noqa: E402


class WorkMemoryTest(unittest.TestCase):
    def setUp(self):
        self._data, self._studio, self._chat = store.DATA_DIR, store.STUDIO_DIR, llm.chat
        store.DATA_DIR, store.STUDIO_DIR = tempfile.mkdtemp(), tempfile.mkdtemp()
        self._comps = spy.competitors()
        self.seen = []

        def fake_chat(msgs, schema=None, **k):
            self.seen.append(msgs)
            return "I haven't checked them yet."
        llm.chat = fake_chat

    def tearDown(self):
        spy.save_competitors(self._comps)
        store.DATA_DIR, store.STUDIO_DIR, llm.chat = self._data, self._studio, self._chat

    def bot(self, tool):
        return next(b for b in store.bots() if b.get("tool") == tool)

    def test_questions_are_answered_not_run(self):
        zane = self.bot("spy")
        for q in ("%s, what did you do today?" % zane["name"], "@%s did you find anything" % zane["name"],
                  "%s can you watch YouTube channels?" % zane["name"], "%s, any news on my competitors?" % zane["name"]):
            self.assertEqual(agent.quick_route(q), {"action": "ask_bot", "target": zane["id"]}, q)
        r = agent.quick_route("%s, check my competitors now" % zane["name"])
        self.assertEqual(r["action"], "run_bot")
        r = agent.quick_route("%s, can you write a short report on my competitors" % zane["name"])
        self.assertEqual(r["action"], "run_bot")  # a polite job, no question mark

    def test_spy_record_only_knows_real_competitors(self):
        zane = self.bot("spy")
        self.assertIn("none yet", workmem.record(zane))
        c = spy.clean({"name": "Fake Bakes", "website": "https://fake-bakes.example"})
        spy.save_competitors([c])
        rec = workmem.record(zane)
        self.assertIn("Fake Bakes", rec)
        self.assertIn("not checked yet", rec)
        self.assertIn("nothing: you haven't done any work", rec)

    def test_runs_show_by_day(self):
        aiko = next(b for b in store.bots() if b.get("tool") not in ("spy", "outreach", "manage"))
        now = datetime.datetime.now()
        y = (now - datetime.timedelta(days=1)).strftime("%Y-%m-%d 10:00")
        store.save("runs", [{"bot": aiko["id"], "title": "Leads for Sunny Bakes", "brand": "Sunny Bakes", "at": y,
                             "status": "done", "path": "/x/Leads.xlsx", "run": "r1"},
                            {"bot": "someone-else", "title": "Not mine", "at": y, "status": "done"}])
        rec = workmem.record(aiko)
        self.assertIn("Yesterday:", rec)
        self.assertIn("Leads for Sunny Bakes (brand: Sunny Bakes) - files: Leads.xlsx", rec)
        self.assertNotIn("Not mine", rec)

    def test_answer_is_grounded(self):
        zane = self.bot("spy")
        reply = workmem.answer(zane, "Did you find anything on my competitors?")
        self.assertEqual(reply, "I haven't checked them yet.")
        system = self.seen[-1][0]["content"]
        self.assertIn("Never invent", system)
        self.assertIn("YOUR WORK RECORD", system)
        self.assertIn("Competitors you watch", system)

    def test_meeting_uses_the_record(self):
        zane = self.bot("spy")

        class Step:
            job = {}

            def __call__(self, s):
                pass
        agent.meeting(Step(), "@%s did you find anything?" % zane["name"])
        system = self.seen[-1][0]["content"]
        self.assertIn("YOUR WORK RECORD", system)
        self.assertIn("competitor spy", system)
        agent.clear_meeting()


if __name__ == "__main__":
    unittest.main()
