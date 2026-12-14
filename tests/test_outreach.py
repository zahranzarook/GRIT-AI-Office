"""Mateo's outreach desk and James's daily brief."""
import datetime
import importlib.util
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from core import brief, db, llm, outreach, store, tools  # noqa: E402

HAS_XL = bool(importlib.util.find_spec("openpyxl"))


class OutreachTest(unittest.TestCase):
    def setUp(self):
        self._data, self._studio = store.DATA_DIR, store.STUDIO_DIR
        store.DATA_DIR, store.STUDIO_DIR = tempfile.mkdtemp(), tempfile.mkdtemp()
        self._chat, self._fetch, self._mails = llm.chat, tools.fetch_text, tools.fetch_emails
        llm.chat = lambda msgs, schema=None, **k: {"subject": "Your Al Quoz bakery", "subject_b": "Quick idea for Sunny Café",
                                                    "body": "Hi, I saw you bake sourdough daily. Could online orders help?\n\nZahran",
                                                    "follow1": "Just checking you saw my note.", "follow2": "Last one from me.", "hook": "bakes sourdough daily"}
        tools.fetch_text = lambda url, limit=2500: "Sunny Café bakes sourdough daily in Al Quoz."
        d = outreach.load()
        d["settings"]["offer"] = "Ordering websites in 10 days"
        outreach.save(d)

    def tearDown(self):
        store.DATA_DIR, store.STUDIO_DIR = self._data, self._studio
        llm.chat, tools.fetch_text, tools.fetch_emails = self._chat, self._fetch, self._mails

    def test_pasted_leads_and_pipeline(self):
        n = outreach.add_leads(outreach.parse_pasted("Sunny Café, hello@sunnycafe.ae, sunnycafe.ae\nBloom Florists\tinfo@bloom.ae\nNo Email Shop, noemail.com"))
        self.assertEqual(n, 3)
        self.assertEqual(outreach.add_leads(outreach.parse_pasted("Sunny Café, HELLO@sunnycafe.ae")), 0)  # no doubles
        done, problems = outreach.write_drafts()
        self.assertEqual((done, problems), (2, []))
        b = outreach.board()
        self.assertEqual(b["counts"]["drafts"], 2)
        self.assertIn("no_email", [r["stage"] for r in b["rows"]])
        key = "hello@sunnycafe.ae"
        l = outreach.lead(key)
        self.assertTrue(l["mail"]["researched"])
        self.assertTrue(l["mailto"]["first"]["mail"].startswith("mailto:hello@sunnycafe.ae?subject=Your%20Al%20Quoz"))
        outreach.mark(key, "edit", {"subject_pick": "b"})
        self.assertIn("Quick%20idea", outreach.lead(key)["mailto"]["first"]["mail"])
        outreach.mark(key, "sent")
        s = outreach.load()["settings"]
        l = outreach.load()["leads"][key]
        self.assertEqual(outreach.follow_due(l, s), 0)
        self.assertEqual(outreach.follow_due(l, s, datetime.date.today() + datetime.timedelta(days=3)), 1)
        outreach.mark(key, "follow1")
        l = outreach.load()["leads"][key]
        self.assertEqual(outreach.follow_due(l, s, datetime.date.today() + datetime.timedelta(days=4)), 2)

    def test_no_pitch_no_emails(self):
        d = outreach.load()
        d["settings"]["offer"] = ""
        outreach.save(d)
        outreach.add_leads([{"business": "Sunny Café", "email": "hello@sunnycafe.ae"}])
        with self.assertRaises(outreach.NoPitch):
            outreach.write_drafts()
        self.assertIn("Tell Mateo what you offer", outreach.run())

    def test_removed_leads_stay_out_and_emails_found_later(self):
        outreach.add_leads([{"business": "Sunny Café", "website": "https://www.sunnycafe.ae/"}, {"business": "Bloom", "email": "info@bloom.ae", "website": "bloom.ae"}])
        self.assertEqual(outreach.load()["leads"]["sunnycafe.ae"]["stage"], "no_email")
        self.assertEqual(outreach.add_leads([{"business": "Sunny Café", "email": "hello@sunnycafe.ae", "website": "sunnycafe.ae"}]), 0)
        l = outreach.load()["leads"]["hello@sunnycafe.ae"]  # same business: email filled in, ready to write
        self.assertEqual(l["stage"], "new")
        self.assertEqual(outreach.add_leads([{"business": "Bloom", "email": "sales@bloom.ae", "website": "bloom.ae"}]), 0)  # same site
        outreach.mark("info@bloom.ae", "delete")
        self.assertEqual(outreach.add_leads([{"business": "Bloom", "email": "info@bloom.ae", "website": "bloom.ae"}]), 0)
        self.assertNotIn("info@bloom.ae", outreach.load()["leads"])

    def test_sent_email_is_a_record_and_links(self):
        outreach.add_leads([{"business": "Sunny Café", "email": "hello@sunnycafe.ae"}])
        seen = {}
        llm.chat = lambda msgs, schema=None, **k: seen.setdefault("p", msgs[1]["content"]) and {"subject": "S", "subject_b": "S2", "body": "B", "follow1": "F1", "follow2": "F2", "hook": ""}
        outreach.run(note="Offer a free tasting this week")
        self.assertIn("free tasting", seen["p"])
        k = "hello@sunnycafe.ae"
        outreach.mark(k, "sent")
        outreach.mark(k, "edit", {"body": "changed", "follow1": "new follow-up"})
        m = outreach.load()["leads"][k]["mail"]
        self.assertEqual(m["body"], "B")  # what was sent stays as sent
        self.assertEqual(m["follow1"], "new follow-up")
        self.assertEqual(outreach.write_drafts(only=k), (0, ["That email was already sent, so it stays as it was."]))
        links = outreach.lead(k)["mailto"]
        self.assertTrue(links["first"]["gmail"].startswith("https://mail.google.com/mail/?view=cm"))
        self.assertIn("su=S&", links["first"]["gmail"] + "&")
        self.assertTrue(links["follow1"]["mail"].startswith("mailto:hello@sunnycafe.ae?subject=Re%3A%20S"))

    def test_model_down_is_said_plainly(self):
        outreach.add_leads([{"business": "A", "email": "a@a.ae"}, {"business": "B", "email": "b@b.ae"}])
        llm.chat = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("Ollama error: connection refused"))
        done, problems = outreach.write_drafts()
        self.assertEqual(done, 0)
        self.assertEqual(len(problems), 1)  # stops at the first: the rest would fail the same way
        self.assertIn("AI model isn't answering", problems[0])

    def test_replies_are_spotted(self):
        outreach.add_leads([{"business": "Sunny Café", "email": "hello@sunnycafe.ae"}])
        outreach.write_drafts()
        outreach.mark("hello@sunnycafe.ae", "sent")
        db.set_settings({"email_accounts": [{"user": "me@mine.ae", "label": "Work"}]})
        tools.fetch_emails = lambda a, count=15, password=None: [
            {"from_addr": "news@sunnycafe.ae", "subject": "Our old newsletter", "snippet": "", "date": "Mon, 01 Jan 2024 09:00:00 +0400", "account": "Work"},
            {"from_addr": "owner@sunnycafe.ae", "subject": "Re: Your Al Quoz bakery", "snippet": "Yes, call me", "date": "today", "account": "Work"}]
        try:
            found, note = outreach.check_replies()
        finally:
            db.set_settings({"email_accounts": []})
        self.assertEqual(found, 1)
        self.assertEqual(outreach.load()["leads"]["hello@sunnycafe.ae"]["stage"], "replied")
        self.assertEqual(outreach.counts()["replied"], 1)

    @unittest.skipUnless(HAS_XL, "needs openpyxl")
    def test_leads_from_aikos_sheet(self):
        from core import hire
        aiko = next(b for b in store.bots() if b["id"] == "data")
        folder = os.path.join(hire.team_root(), hire.safe_name(aiko["name"]))
        os.makedirs(folder, exist_ok=True)
        hire.sheet_add_rows(folder, "Leads.xlsx", "Leads", ["Business", "Website", "Contact name", "Email", "City"],
                            [["Sunny Café", "sunnycafe.ae", "Sara", "hello@sunnycafe.ae", "Dubai"]], unique_by="Website")
        self.assertEqual(outreach.sync_leads(), 1)
        self.assertEqual(outreach.load()["leads"]["hello@sunnycafe.ae"]["contact"], "Sara")

    def test_old_mateo_is_upgraded_only_if_untouched(self):
        items = [dict(b) for b in store.bots()]
        for b in items:
            if b["id"] == "inbox":
                b.update(tool="agent", role=store.MATEO_OLD_ROLE)
        store.save_bots(items)
        db.set_settings({"_upgraded_mateo": False})
        self.assertEqual(next(b for b in store.bots() if b["id"] == "inbox")["tool"], "outreach")
        for b in items:
            if b["id"] == "inbox":
                b.update(tool="agent", role="My own instructions")
        store.save_bots(items)
        db.set_settings({"_upgraded_mateo": False})
        self.assertEqual(next(b for b in store.bots() if b["id"] == "inbox")["tool"], "agent")


class BriefTest(unittest.TestCase):
    def setUp(self):
        self._studio, self._chat = store.STUDIO_DIR, llm.chat
        store.STUDIO_DIR = tempfile.mkdtemp()
        llm.chat = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("no model"))
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        store.save("runs", [
            {"bot": "editor", "name": "Lena", "status": "error", "full": "❌ ERROR — Lena couldn't finish:\nNo voice-over found.", "at": now,
             "run": "r2", "title": "Content · Idea to video", "brand": "Sunny Bakes", "step": "Lena"},
            {"bot": "writer", "name": "Xi Chen", "status": "done", "full": "script", "path": "/x/Sunny Bakes - Eid cakes.docx", "at": now,
             "run": "r1", "title": "Content · Article or post", "brand": "Sunny Bakes", "step": "Xi Chen"},
            {"bot": "writer", "name": "Old", "status": "done", "full": "old", "at": "2020-01-01 09:00", "run": "r0", "title": "Old", "step": "Xi Chen"}])

    def tearDown(self):
        store.STUDIO_DIR, llm.chat = self._studio, self._chat
        store.save("runs", [])

    def test_brief_is_organised_from_records(self):
        f = brief.facts()
        self.assertEqual(len(f["work"]), 2)  # yesterday's-and-older work left out
        summary, pr = brief._ai_lines(f)  # no model: plain sentences
        self.assertIn("1 piece of work finished", summary)
        t = brief.text(f, summary, pr)
        for head in ("## In short", "## At a glance", "## Needs your attention", "## Done", "## The team", "## Coming up"):
            self.assertIn(head, t)
        self.assertIn("No voice-over found.", t)
        self.assertIn("Sunny Bakes - Eid cakes.docx", t)

    @unittest.skipUnless(importlib.util.find_spec("docx"), "needs python-docx")
    def test_brief_is_saved(self):
        out = brief.make()
        self.assertTrue(out["path"].endswith(".docx") and os.path.isfile(out["path"]))
        self.assertIn("Reports", out["path"])


if __name__ == "__main__":
    unittest.main()
