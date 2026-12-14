"""Departments and teams: the starter departments, one home per bot, and a team run where work passes from
member to member (the lead researcher's sheet reaches the email writer through the shared team folder)."""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

from core import agent, db, hire, license, store, tools  # noqa: E402


class DepartmentTests(unittest.TestCase):
    def setUp(self):
        self._can = license.can_work  # these tests run the team as a licensed office
        license.can_work = lambda: True
        license._AT["t"] = 0.0
        self.addCleanup(lambda: (setattr(license, "can_work", self._can), license._AT.update(t=0.0)))
        self.dir = os.path.realpath(tempfile.mkdtemp(prefix="aio-depts-"))
        self.home = os.path.join(self.dir, "home")
        os.makedirs(self.home)
        self._env = os.environ.get("HOME")
        self._uprof = os.environ.get("USERPROFILE")
        os.environ["HOME"] = os.environ["USERPROFILE"] = self.home  # Windows reads USERPROFILE for ~
        db.close()
        db.DATA_DIR = store.DATA_DIR = os.path.join(self.dir, "data")
        self._studio = store.STUDIO_DIR
        store.STUDIO_DIR = os.path.join(self.home, "AI Office Files")
        self._think, self._search = hire._think, tools.web_search

    def tearDown(self):
        hire._think, tools.web_search = self._think, self._search
        db.close()
        store.STUDIO_DIR = self._studio
        if self._env is not None:
            os.environ["HOME"] = self._env
        if self._uprof is not None:
            os.environ["USERPROFILE"] = self._uprof
        shutil.rmtree(self.dir, ignore_errors=True)

    def test_starter_departments(self):
        deps = {d["id"]: d for d in store.departments()}
        self.assertEqual(list(deps), ["content", "marketing", "management"])
        self.assertEqual(deps["content"]["members"], ["researcher", "writer", "creative", "editor"])
        video = deps["content"]["teams"][0]
        self.assertEqual(video["output"], "video")
        self.assertEqual(video["steps"], ["researcher", "writer", "creative", "manager", "editor"])
        bots = {b["id"] for b in store.bots()}
        for d in deps.values():  # every starter member and step is a real bot
            self.assertTrue(set(d["members"]) <= bots)
            for t in d["teams"]:
                self.assertTrue(set(t["steps"]) <= bots)
        self.assertIn(4, db._applied(db.conn()))

    def test_a_bot_lives_in_one_department(self):
        deps = store.departments()
        deps.append({"id": "sales", "name": "Sales", "members": ["data"], "teams": []})
        store.save_departments(deps)
        deps = {d["id"]: d for d in store.departments()}
        self.assertNotIn("data", deps["marketing"]["members"])
        self.assertEqual(deps["sales"]["members"], ["data"])

    def test_deleting_all_departments_is_respected(self):
        store.departments()
        store.save_departments([])
        self.assertEqual(store.departments(), [])

    def test_team_passes_work_along(self):
        seen = {}

        def think(prompt):
            first = "(none yet)" in prompt
            if "lead researcher" in prompt:
                seen["team_rules"] = "YOUR TEAM (Marketing · Leads to emails)" in prompt and "gyms in Sharjah" in prompt
                return json.dumps({"tool": "sheet_add_rows", "args": {"file": "Leads.xlsx", "tab": "Leads",
                                   "columns": ["Business", "Website", "Email"], "rows": [["Blue Gym", "bluegym.ae", "hi@bluegym.ae"]],
                                   "unique_by": "Website"}} if first else {"tool": "finish", "args": {"summary": "1 lead"}})
            return json.dumps({"tool": "finish", "args": {"summary": "ok"}})

        hire._think = think
        from core import llm, outreach  # Mateo (outreach desk) writes from Aiko's sheet with the model
        old_chat, old_fetch = llm.chat, tools.fetch_text
        llm.chat = lambda *a, **k: {"subject": "Hi", "subject_b": "Hello", "body": "Body", "follow1": "F1", "follow2": "F2", "hook": ""}
        tools.fetch_text = lambda *a, **k: ""
        d = outreach.load()
        d["settings"]["offer"] = "Gym websites"  # Mateo writes only once he knows what we offer
        outreach.save(d)
        step = lambda s: None
        step.job = {"steps": [], "partial": []}
        try:
            res = agent.run_department(step, "marketing", "lead-outreach", "gyms in Sharjah")
        finally:
            llm.chat, tools.fetch_text = old_chat, old_fetch
        self.assertEqual([r["name"] for r in res], ["Aiko", "Mateo"])
        self.assertTrue(all(r["status"] == "done" for r in res))
        self.assertEqual(seen, {"team_rules": True})
        try:
            import openpyxl  # noqa: F401  (the office installs it on first use; without it the sheet can't be read back)
            lead = outreach.load()["leads"].get("hi@bluegym.ae")
            self.assertTrue(lead and lead["stage"] == "draft")  # Aiko's lead reached Mateo's desk, email written
        except ImportError:
            pass
        folder = os.path.dirname(res[0]["path"])
        self.assertTrue(folder.startswith(os.path.join(store.STUDIO_DIR, "Marketing", "Leads to emails")))

    def test_video_team_works_for_its_own_page(self):
        store.save_brands(store.brands() + [{"id": "yt2", "name": "Cooking Channel"}])  # a second page, no folder yet
        deps = store.departments()
        team = dict(deps[0]["teams"][0], id="cooking", name="Cooking videos", brand="yt2")
        deps[0]["teams"].append(team)
        store.save_departments(deps)
        got = {}
        real = agent.run_team
        agent.run_team = lambda step, bot, given="", **kw: got.update(kw) or []
        try:
            agent.run_department(lambda s: None, "content", "cooking")
        finally:
            agent.run_team = real
        self.assertEqual(got["ctx"]["brand"], "yt2")
        self.assertEqual(got["flow"], ["researcher", "writer", "creative", "manager", "editor"])
        self.assertEqual(store.brand("yt2")["folder"], "Cooking Channel")

    def test_video_engine_ships_with_the_app(self):
        from core import video
        engine = os.path.join(os.path.dirname(HERE), "video-engine")
        if os.path.isdir(engine):
            self.assertEqual(os.path.realpath(video.APP_ENGINE), os.path.realpath(engine))
            self.assertTrue(os.path.isdir(os.path.join(engine, "src", "videos", "auto")))

    def test_unknown_team(self):
        with self.assertRaises(RuntimeError):
            agent.run_department(lambda s: None, "marketing", "nope")


class ReadyHiresTest(unittest.TestCase):
    def test_ready_hires_are_not_in_a_new_office(self):
        from core import store
        starters = {b["id"] for b in store.DEFAULT_BOTS}
        self.assertEqual(len(starters), 8)
        for h in store.READY_HIRES:
            if h["id"] != "spy":  # Zane starts in new offices and is on the shelf for offices made before him
                self.assertNotIn(h["id"], starters)
            self.assertTrue(h["name"] and h["role"] and h["task"])
        members = {m for d in store.DEFAULT_DEPARTMENTS for m in d["members"]}
        steps = {s for d in store.DEFAULT_DEPARTMENTS for t in d["teams"] for s in t["steps"]}
        self.assertTrue((members | steps) <= starters)


if __name__ == "__main__":
    unittest.main()
