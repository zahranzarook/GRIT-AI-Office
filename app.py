#!/usr/bin/env python3
"""GRIT AI Office — floating voice assistant + mini bots, powered by your local Qwen (Ollama).

Run:  python3 app.py          (then it opens a small app window)
      python3 app.py --no-window
"""
import json
import mimetypes
import os
import re
import secrets
import subprocess
import sys
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from core import formats, runtime
runtime.patch_windows()  # Windows: find npm/npx and run helper programs without console windows
from core import wake, agent, gemini, groq, llm, models, permissions, rules, store, tools  # noqa: E402

PORT = int(os.environ.get("AI_OFFICE_PORT", "8790"))
UI_DIR = os.path.join(store.APP_DIR, "ui")
TOKEN = secrets.token_hex(16)  # blocks other websites from calling this local server


def has_module(name):
    try:
        __import__(name)
        return True
    except Exception:
        return False


def _run_version():
    """The version of the code this office runs (the custom copy's own in Custom mode)."""
    try:
        with open(os.path.join(store.APP_DIR, "packaging", "version.json"), encoding="utf-8") as f:
            return json.load(f).get("version") or ""
    except Exception:
        return ""


RUN_VERSION = _run_version()


# When the trial has ended without a product key the office is locked: only these still work
LOCKED_OK = {"/api/license/activate", "/api/license/remove", "/api/license/release", "/api/license/check", "/api/quit",
             "/api/maintain/report", "/api/maintain/update", "/api/maintain/install", "/api/factory/plan", "/api/factory/reset",
             "/api/maintain/restart"}


def public_state():
    s = store.public_settings()
    return {
        "settings": s,
        "bots": store.bots(),
        "brands": store.brands(),
        "departments": store.departments(),
        "video_styles": [{"id": i, "name": n, "looks": d, "best": w, "cat": store.STYLE_CATEGORY.get(i, "create"),
                          "settings": [{"key": k, "kind": kind, "label": lab} for k, kind, lab in formats.settings_for(i)] if i in formats.FORMATS else [],
                          "defaults": dict(formats.clean_settings(i, {}), **dict(zip(("bg", "ink", "accent"), formats.PALETTE.get(i, ()))))
                          if i in formats.FORMATS else {}} for i, n, d, w in store.VIDEO_STYLES],
        "style_categories": formats.CATEGORIES,
        "ready_hires": store.READY_HIRES,
        "history": agent.STATE["history"][-30:],
        "meeting": agent.MEETING[-30:],
        "office": agent.office_status(),
        "runs": [dict({k: v for k, v in r.items() if k != "full"}, has_full=bool(r.get("full")))
                 for r in store.load("runs", [])[:200]],  # the full reports load on click (/api/runlog)
        "health": dict(llm.health(), ddgs=has_module("ddgs"), mac=tools.IS_MAC,
                       gemini=bool(gemini.get_key()), groq=groq.has_key(), word=has_module("docx"),
                       edge=has_module("edge_tts")),
        "voices": tools.VOICES,
        "outputs_dir": store.STUDIO_DIR if os.path.isdir(store.STUDIO_DIR) else store.OUTPUT_DIR,
    }


class Handler(BaseHTTPRequestHandler):
    server_version = "GRIT-AI-Office/1.0"

    def log_message(self, fmt, *args):
        pass

    # ── helpers ──
    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if not n:
            return {}
        try:
            return json.loads(self.rfile.read(n).decode("utf-8"))
        except ValueError:
            return {}

    def authed(self):
        if self.headers.get("X-Grit-Token") != TOKEN:
            self.send_json({"error": "unauthorised"}, 403)
            return False
        return True

    # ── GET ──
    def do_GET(self):
        path = urllib.parse.urlparse(self.path).path
        query = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        if path in ("/", "/index.html"):
            with open(os.path.join(UI_DIR, "index.html"), "r", encoding="utf-8") as f:
                page = f.read().replace("__GRIT_TOKEN__", TOKEN).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Grit-Version", RUN_VERSION)  # the launcher replaces an older office still running
            self.end_headers()
            self.wfile.write(page)
            return
        if path.startswith("/ui/"):
            file = os.path.normpath(os.path.join(UI_DIR, path[4:]))
            if not file.startswith(UI_DIR) or not os.path.isfile(file):
                self.send_error(404)
                return
            with open(file, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(file)[0] or "application/octet-stream")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
            return
        if not path.startswith("/api/"):
            self.send_error(404)
            return
        if path == "/api/logo":  # a brand logo for an <img> (token in the query; only the office's logo folder)
            folder = os.path.realpath(os.path.join(store.DATA_DIR, "brand-logos"))
            file = os.path.realpath(query.get("path", [""])[0])
            if query.get("t", [""])[0] != TOKEN or not file.startswith(folder + os.sep) or not os.path.isfile(file):
                self.send_error(404)
                return
            with open(file, "rb") as f:
                data = f.read()
            self.send_response(200)
            self.send_header("Content-Type", mimetypes.guess_type(file)[0] or "image/png")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if path == "/api/tts":  # audio tag can't send headers, so the token rides in the query
            if query.get("t", [""])[0] != TOKEN:
                self.send_error(403)
                return
            try:
                mp3 = tools.tts_mp3(query.get("text", [""])[0], query.get("lang", ["en"])[0],
                                    query.get("voice", [""])[0] or store.settings().get("voice", ""))
            except Exception as e:
                self.send_json({"error": "The natural voice needs internet (edge-tts): %s" % e}, 501)
                return
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Content-Length", str(len(mp3)))
            self.end_headers()
            self.wfile.write(mp3)
            return
        if not self.authed():
            return
        if path == "/api/state":
            self.send_json(public_state())
        elif path == "/api/wake":  # is the "Hey GRIT" voice model ready?
            self.send_json(wake.STATE)
        elif path == "/api/runlog":  # one run's full report
            runs = store.load("runs", [])
            i = int((query.get("i", ["0"])[0] or 0))
            self.send_json(runs[i] if 0 <= i < len(runs) else {})
        elif path == "/api/jobs":  # the floating work box: running and recently finished work
            self.send_json({"jobs": agent.live_jobs()})
        elif path.startswith("/api/job/"):
            job = agent.JOBS.get(path.split("/")[-1])
            self.send_json(job or {"status": "missing"})
        elif path == "/api/brand_folders":
            b = store.brand(query.get("id", [""])[0])
            root = os.path.join(store.STUDIO_DIR, b["folder"]) if b and b.get("folder") else ""
            subs = sorted(d for d in os.listdir(root) if os.path.isdir(os.path.join(root, d))) if root and os.path.isdir(root) else []
            self.send_json({"folders": subs, "root": root})
        elif path == "/api/rules":  # the Rules tab: standing rules + ending settings, with names for the scopes
            self.send_json({"rules": rules.data(), "brands": [{"id": b["id"], "name": b["name"]} for b in store.brands()],
                            "bots": [{"id": b["id"], "name": b["name"]} for b in store.bots()]})
        elif path == "/api/office":
            self.send_json({"office": agent.office_status()})
        elif path == "/api/shortcuts":
            self.send_json({"shortcuts": tools.list_shortcuts()})
        elif path == "/api/system":  # hardware + Ollama scan with model advice (?fresh=1 scans again)
            self.send_json(models.advice(fresh=query.get("fresh", ["0"])[0] == "1"))
        elif path == "/api/folders":  # folder access: mode + the office's folders
            store.settings()  # applies the owner's chosen save folder
            self.send_json({"mode": permissions.mode(), "folders": permissions.folders(), "files_dir": store.STUDIO_DIR})
        elif path == "/api/license":  # product key: trial, active, or ended
            from core import license
            self.send_json(license.status())
        elif path == "/api/license/offer":  # the full licence's price, for the key screens (asked only when one opens)
            from core import license
            self.send_json(license.offer())
        elif path == "/api/maintain":  # version, Standard/Custom mode, updates, the owner's AI agents
            from core import maintain
            if query.get("check", ["0"])[0] == "1":
                maintain.check_updates(force=True)
            self.send_json(maintain.status())
        elif path == "/api/report/preview":  # exactly the technical details a problem report would include
            from core import maintain
            self.send_json({"details": maintain.report_details()})
        elif path == "/api/setup/status":  # what the first-run setup screens show
            from core import setup
            self.send_json(setup.status())
        elif path == "/api/models/pulls":  # download progress
            self.send_json({"pulls": models.PULLS})
        else:
            self.send_error(404)

    # ── POST ──
    def do_POST(self):
        path = urllib.parse.urlparse(self.path).path
        if not self.authed():
            return
        data = self.body()
        try:
            self.route_post(path, data)
        except Exception as e:
            from core import maintain
            maintain.log_error(path, e)
            self.send_json({"error": str(e)}, 400)

    def route_post(self, path, data):
        if path not in LOCKED_OK:  # product key: the trial has ended and there's no key yet
            from core import license
            if not license.can_work():
                return self.send_json({"error": license.blocked_message(), "license": True}, 402)
        if path == "/api/license/activate":
            from core import license
            try:
                return self.send_json(license.activate(data.get("key", ""), data.get("name", ""), data.get("email", "")))
            except ValueError as e:
                return self.send_json({"error": str(e)}, 400)
        if path in ("/api/license/remove", "/api/license/release"):
            from core import license
            try:
                return self.send_json(license.release())
            except ValueError as e:
                return self.send_json({"error": str(e)}, 400)
        if path == "/api/license/check":  # "Check my key": renew this computer's activation now
            from core import license
            return self.send_json(license.refresh(force=True))
        if path == "/api/chat":
            text = (data.get("text") or "").strip()
            if not text:
                return self.send_json({"error": "empty"}, 400)
            return self.send_json({"job": agent.start_job("chat", agent.handle_message, text)})

        if path == "/api/meeting":
            text = (data.get("text") or "").strip()
            if not text:
                return self.send_json({"error": "empty"}, 400)
            return self.send_json({"job": agent.start_job("meeting", agent.meeting, text)})
        if path == "/api/hire/design":  # plain-English job → a ready-to-hire bot (not saved until the owner presses Hire)
            from core import hire
            try:
                return self.send_json({"bot": hire.design(data.get("description", ""))})
            except Exception as e:
                return self.send_json({"error": str(e)}, 500)
        if path == "/api/warm":  # the owner started typing/talking: load Qwen now so the reply isn't waiting for it
            threading.Thread(target=llm.warm, daemon=True).start()
            return self.send_json({"ok": True})
        if path == "/api/job/stop":
            return self.send_json({"ok": agent.stop_job(data.get("id", ""))})
        if path == "/api/bots/stop":  # stop one team member's work (or everyone's with no id)
            bot = next((b for b in store.bots() if b["id"] == data.get("id")), None) if data.get("id") else None
            return self.send_json({"stopped": agent.stop_work(bot)})
        if path == "/api/meeting/clear":
            agent.clear_meeting()
            return self.send_json({"ok": True})

        if path == "/api/chat/clear":
            agent.clear_history()
            return self.send_json({"ok": True})

        if path == "/api/rules/save":  # edited in the Rules tab
            d = data.get("rules") or {}
            clean = {"rules": [{"id": r.get("id") or store.new_id("rule"), "scope": r.get("scope") or "all", "text": (r.get("text") or "").strip(),
                                "added": r.get("added") or ""} for r in d.get("rules", []) if (r.get("text") or "").strip()],
                     "endings": {k: v for k, v in (d.get("endings") or {}).items() if isinstance(v, dict) and v.get("mode") in ("off", "custom")}}
            rules.save(clean)
            return self.send_json({"ok": True})
        if path == "/api/rules/say":  # a rule change in plain English, typed in the Rules tab
            try:
                return self.send_json({"reply": rules.change((data.get("text") or "").strip())})
            except Exception as e:
                return self.send_json({"error": str(e)[:200]}, 500)

        if path == "/api/polish":
            text = data.get("text") or agent.STATE["last_draft"]
            return self.send_json(tools.chatgpt_handoff(text, data.get("brand", "")))

        if path == "/api/copy":
            return self.send_json({"ok": tools.copy_to_clipboard(data.get("text", ""))})

        if path == "/api/open":
            target = data.get("path", "")
            allowed = [os.path.realpath(store.APP_DIR), os.path.realpath(store.STUDIO_DIR)]
            if target and (any(os.path.realpath(target).startswith(d) for d in allowed) or permissions.allowed(target)):
                from core import runtime
                return self.send_json({"ok": runtime.open_path(target, bool(data.get("reveal")))})
            return self.send_json({"ok": False})

        if path == "/api/gemini/key":
            return self.send_json(gemini.set_key(data.get("key", "")))
        if path == "/api/groq/key":
            return self.send_json(groq.set_key(data.get("key", "")))

        if path == "/api/folders/mode":
            permissions.set_mode(data.get("mode", ""))
            return self.send_json({"mode": permissions.mode(), "folders": permissions.folders()})
        if path == "/api/folders/add":  # a path the owner typed or pasted
            return self.send_json({"mode": permissions.mode(), "folders": permissions.add(data.get("path", ""), data.get("access", "readwrite"))})
        if path == "/api/folders/choose":  # the computer's own folder picker
            picked = permissions.choose()
            if not picked:
                return self.send_json({"mode": permissions.mode(), "folders": permissions.folders(), "picked": ""})
            return self.send_json({"mode": permissions.mode(), "folders": permissions.add(picked, data.get("access", "readwrite")), "picked": picked})
        if path == "/api/folders/create":
            fl, made = permissions.create(data.get("name", ""), data.get("parent", ""))
            return self.send_json({"mode": permissions.mode(), "folders": fl, "created": made})
        if path == "/api/files-dir":  # where the team saves its work: {"choose": true} opens the picker, {"reset": true} goes back
            if data.get("reset"):
                store.set_files_dir("")
            else:
                picked = permissions.choose("Choose where your team saves its work") if data.get("choose") else data.get("path", "")
                if not picked:
                    return self.send_json({"files_dir": store.STUDIO_DIR, "picked": ""})
                try:
                    store.set_files_dir(picked)
                except ValueError as e:
                    return self.send_json({"error": str(e)}, 400)
            return self.send_json({"files_dir": store.STUDIO_DIR, "picked": store.STUDIO_DIR, "mode": permissions.mode(),
                                   "folders": permissions.folders()})
        if path == "/api/folders/remove":
            return self.send_json({"mode": permissions.mode(), "folders": permissions.remove(data.get("id", 0))})
        if path == "/api/models/pull":  # the owner pressed Download on a model
            return self.send_json(models.pull(data.get("name", "")))
        if path == "/api/models/use":
            models.use(data.get("name", ""))
            return self.send_json({"settings": store.public_settings()})
        if path == "/api/settings":
            try:
                store.save_settings(data)
            except RuntimeError as e:
                return self.send_json({"error": str(e)}, 400)
            return self.send_json(store.public_settings())
        if path == "/api/wake/heard":  # the window heard "Hey GRIT"
            wake.heard()
            return self.send_json({"ok": True})

        # bots
        if path == "/api/bots/save":
            bot = data.get("bot") or {}
            bots = store.bots()
            if not bot.get("id"):
                bot["id"] = store.new_id("bot")
            bot.setdefault("schedule", {"enabled": False, "time": "09:00", "days": list(range(7))})
            if bot.get("next") == bot["id"]:
                bot["next"] = ""
            if any(b["id"] == bot["id"] for b in bots):
                bots = [bot if b["id"] == bot["id"] else b for b in bots]
            else:
                bots.append(bot)
            store.save_bots(bots)
            dept = data.get("department")  # a new hire moves into the department it was hired for
            if dept:
                deps = store.departments()
                for d in deps:
                    d["members"] = [m for m in d.get("members") or [] if m != bot["id"]] + ([bot["id"]] if d["id"] == dept else [])
                store.save_departments(deps)
            return self.send_json({"bots": bots, "id": bot["id"], "departments": store.departments()})
        if path == "/api/bots/delete":
            bid = data.get("id")
            bots = [b for b in store.bots() if b["id"] != bid]
            for b in bots:
                if b.get("next") == bid:
                    b["next"] = ""
            store.save_bots(bots)
            deps = store.departments()
            for d in deps:  # gone from every department and team too
                d["members"] = [m for m in d.get("members") or [] if m != bid]
                for t in d.get("teams") or []:
                    t["steps"] = [m for m in t.get("steps") or [] if m != bid]
            store.save_departments(deps)
            return self.send_json({"bots": bots, "departments": deps})

        # departments: each its own office, with teams that pass work along in order
        if path == "/api/departments/save":
            d = data.get("department") or {}
            if not str(d.get("name") or "").strip():
                return self.send_json({"error": "Give the department a name."}, 400)
            d["id"] = d.get("id") or store.new_id("dept")
            for t in d.get("teams") or []:
                t["id"] = t.get("id") or store.new_id("team")
                t["steps"] = [str(x) for x in t.get("steps") or []]
                t.setdefault("schedule", {"enabled": False, "time": "09:00", "days": [0, 1, 2, 3, 4]})
                t["output"] = "video" if t.get("output") == "video" else "files"
            deps = store.departments()
            deps = [d if x["id"] == d["id"] else x for x in deps] if any(x["id"] == d["id"] for x in deps) else deps + [d]
            store.save_departments(deps)
            return self.send_json({"departments": store.departments(), "id": d["id"]})
        if path == "/api/departments/delete":  # its people stay in the office (they move to no department)
            deps = [x for x in store.departments() if x["id"] != data.get("id")]
            store.save_departments(deps)
            return self.send_json({"departments": deps})
        if path == "/api/departments/order":
            order = data.get("ids") or []
            deps = sorted(store.departments(), key=lambda x: order.index(x["id"]) if x["id"] in order else len(order))
            store.save_departments(deps)
            return self.send_json({"departments": deps})
        if path == "/api/quit":  # Settings › Quit: stop the office (scheduled teams stop too)
            self.send_json({"ok": True})
            threading.Timer(0.5, lambda: os._exit(0)).start()
            return
        if path.startswith("/api/outreach/"):  # Mateo's outreach desk (drafts only: the owner sends from his own mail app)
            from core import outreach
            if path == "/api/outreach/board":
                return self.send_json(outreach.board())
            if path == "/api/outreach/lead":
                return self.send_json(outreach.lead(data.get("key") or "") or {"error": "Not found"})
            if path == "/api/outreach/mark":
                l = outreach.mark(data.get("key") or "", data.get("what") or "", data.get("data") or {})
                return self.send_json({"ok": l is not None})
            if path == "/api/outreach/add":
                rows = data.get("rows") or outreach.parse_pasted(data.get("text") or "")
                return self.send_json({"added": outreach.add_leads(rows)})
            if path == "/api/outreach/run":
                if not (outreach.load()["settings"].get("offer") or "").strip():
                    return self.send_json({"error": "Tell Mateo what you offer first (Your pitch)."}, 400)
                return self.send_json({"started": outreach.start(data.get("note") or "")})
            if path == "/api/outreach/rewrite":  # one lead's emails again, in the background
                return self.send_json({"started": outreach.rewrite(data.get("key") or "")})
            if path == "/api/outreach/settings":
                with outreach.LOCK:
                    d = outreach.load()
                    for k in outreach.DEFAULTS:
                        if k in data:
                            v = data[k]
                            d["settings"][k] = max(1, min(60, int(v or 1))) if k in ("follow1", "follow2") else str(v)[:2000]
                    outreach.save(d)
                return self.send_json({"ok": True})
            if path == "/api/outreach/export":
                p = outreach.export_excel()
                return self.send_json({"path": p} if p else {"error": "Couldn't write Outreach.xlsx in Mateo's folder."})
        if path.startswith("/api/spy/"):  # Zane, the competitor spy: his dashboard
            from core import spy
            if path == "/api/spy/state":
                return self.send_json({"competitors": spy.summary(), "running": dict(spy.RUNNING), "has_key": bool(spy.youtube_key())})
            if path == "/api/spy/view":
                c = next((x for x in spy.competitors() if x["id"] == data.get("id")), None)
                return self.send_json(spy.view(c) if c else {"error": "Not found"})
            if path == "/api/spy/save":
                c = spy.clean(data.get("competitor") or {})
                if not (c["website"] or c["youtube"]):
                    return self.send_json({"error": "Add their website or YouTube channel."}, 400)
                items = [x for x in spy.competitors() if x["id"] != c["id"]] + [c]
                spy.save_competitors(items)
                if not spy.history(c["id"]).get("snapshots"):
                    spy.start(only=c["id"])  # first look right away
                return self.send_json({"ok": True, "id": c["id"]})
            if path == "/api/spy/delete":
                cid = spy._safe_id(data.get("id") or "")
                spy.save_competitors([x for x in spy.competitors() if x["id"] != cid])
                try:
                    os.remove(os.path.join(spy.folder(), cid + ".json"))
                except OSError:
                    pass
                return self.send_json({"ok": True})
            if path == "/api/spy/check":
                return self.send_json({"started": spy.start(only=data.get("id") or None)})
            if path == "/api/spy/posts":
                return self.send_json({"posts": spy.add_posts(spy._safe_id(data.get("id") or ""), data.get("text") or "")})
            if path == "/api/spy/export":
                try:
                    return self.send_json(spy.export(data.get("ids") or None, data.get("brand") or ""))
                except Exception as e:
                    return self.send_json({"error": "Couldn't export: %s" % e}, 500)
            if path == "/api/spy/key":  # a free YouTube Data API key, kept in the password store
                from core import tools
                key = (data.get("key") or "").strip()
                if key:
                    tools.keychain_set(spy.KEY_USER, key, spy.KEY_SERVICE)
                else:
                    tools.keychain_delete(spy.KEY_USER, spy.KEY_SERVICE)
                return self.send_json({"ok": True})
        if path in ("/api/factory/plan", "/api/factory/reset"):  # Settings › Factory reset
            from core import factory
            if path == "/api/factory/plan":
                return self.send_json(factory.plan())
            if (data.get("confirm") or "").strip().upper() != "ERASE":  # the warning sheet asks the owner to type ERASE
                return self.send_json({"error": "Type ERASE to confirm."}, 400)
            from core import db as _db
            _db.audit("owner", "factory.reset")
            self.send_json({"ok": True})
            factory.reset(files=bool(data.get("files", True)), model=bool(data.get("model")))
            return
        if path.startswith("/api/maintain/"):  # Settings › Developer and updates: all owner-pressed buttons
            from core import maintain
            act = path.rsplit("/", 1)[1]
            if act in ("custom", "agent", "snapshot", "restore"):  # Developer mode needs a paid product key
                from core import license, runtime
                if runtime.ms_store():  # and the direct download: the Store version's code is locked
                    return self.send_json({"error": maintain.STORE_CUSTOM}, 403)
                if not license.developer_allowed():
                    return self.send_json({"error": "Developer mode comes with the GRIT AI Office Developer licence.", "developer": True}, 402)
            if act == "custom":
                return self.send_json(maintain.go_custom())
            if act == "standard":
                return self.send_json(maintain.go_standard())
            if act == "agent":
                return self.send_json(maintain.open_agent(data.get("id", "")))
            if act == "snapshot":
                maintain.snapshot((data.get("label") or "Saved by you")[:80])
                return self.send_json(maintain.status())
            if act == "restore":
                return self.send_json(maintain.restore(data.get("id", "")))
            if act == "folder":
                from core import runtime as rt
                return self.send_json({"ok": rt.open_path(maintain.CUSTOM) is not False})
            if act == "restart":
                self.send_json({"ok": True})
                return maintain.restart()
            if act == "install":  # download the new version and put it in place; the office restarts by itself
                return self.send_json(maintain.install_update())
            if act == "update":
                link = maintain.status()["update"]["link"]
                if not link:
                    return self.send_json({"error": "No update to download."}, 400)
                import webbrowser
                webbrowser.open(link)
                return self.send_json({"ok": True, "link": link})
            if act == "report":
                r = maintain.save_report(data.get("what", ""), data.get("contact", ""), data.get("include", True) is not False)
                if r["mailto"]:
                    import webbrowser
                    webbrowser.open(r["mailto"])
                from core import runtime as rt
                rt.open_path(r["path"], reveal=True)
                return self.send_json(r)
            return self.send_json({"error": "unknown"}, 404)
        if path in ("/api/setup/engine", "/api/setup/video", "/api/setup/finish"):  # setup screens: owner-pressed buttons
            from core import setup
            if path == "/api/setup/engine":
                return self.send_json(setup.install_engine())
            if path == "/api/setup/video":
                return self.send_json(setup.install_video())
            return self.send_json(setup.finish(data.get("settings") or {}))
        if path == "/api/departments/run":
            return self.send_json({"job": agent.start_job("team", agent.run_department, data.get("department", ""),
                                                          data.get("team", ""), (data.get("input") or "").strip())})
        if path == "/api/bots/run":
            bid = data.get("id")
            topic, brand = (data.get("input") or "").strip(), data.get("brand") or ""
            b = store.brand(brand) if brand else None
            if b:  # the whole team works for the chosen brand, on its usual brief (with the topic, when one is given)
                n = agent.next_reel_n(brand)
                tasks = [t for t in (b.get("tasks") or []) if (t.get("task") or "").strip()] or store.reel_tasks(brand)
                k = (n - 1) % max(1, len(tasks))
                t = tasks[k] if tasks else {"task": "Make today's Reel for %s." % b["name"]}
                brief = store.task_text(brand, t["task"], k)
                task = ("TOPIC (given by the owner, use it instead of picking your own): %s\n\nThe usual brief: %s" % (topic, brief)
                        if topic else brief)
                return self.send_json({"job": agent.start_job("bot", agent.run_team, bid, "", bool(data.get("solo")),
                                                              {"brand": brand, "task": task, "folder": t.get("folder", ""),
                                                               "fmt": tools.video_format(topic) if topic else None,
                                                               "n": n, "avoid": agent.todays_titles(brand)})})
            return self.send_json({"job": agent.start_job("bot", agent.run_team, bid, topic,
                                                          bool(data.get("solo")))})

        # brands
        if path == "/api/brands/save":
            br = data.get("brand") or {}
            if not br.get("id"):
                br["id"] = store.new_id("brand")
            if br.get("folder") == "My Business" and br.get("name") not in ("", "My Business") and \
                    not os.path.isdir(os.path.join(store.STUDIO_DIR, "My Business")):  # the starter brand, renamed before it made anything
                br["folder"] = ""
            if not str(br.get("folder") or "").strip():  # every page/brand gets its own folder for its videos and files
                br["folder"] = re.sub(r"[^\w &'.-]+", "", str(br.get("name") or "Brand")).strip(" .")[:50] or "Brand"
            ending = br.pop("ending", None)
            if ending is not None:  # the guide's ending line lives with the other endings (Rules tab)
                rd = rules.data()
                if str(ending).strip():
                    rd["endings"][br["id"]] = {"mode": "custom", "text": str(ending).strip()[:200], "button": ""}
                else:
                    rd["endings"].pop(br["id"], None)
                rules.save(rd)
            items = store.brands()
            if any(b["id"] == br["id"] for b in items):
                items = [br if b["id"] == br["id"] else b for b in items]
            else:
                items.append(br)
            store.save_brands(items)
            return self.send_json({"brands": items})
        if path == "/api/brands/logo":  # a picture chosen in the brand guide, saved in the office's data folder
            import base64
            raw = str(data.get("data") or "")
            raw = raw.split(",", 1)[1] if raw.startswith("data:") else raw
            ext = os.path.splitext(str(data.get("name") or ""))[1].lower()
            if ext not in (".png", ".jpg", ".jpeg", ".webp"):
                return self.send_json({"error": "Use a PNG, JPG or WebP picture."}, 400)
            blob = base64.b64decode(raw or b"")
            if not blob or len(blob) > 8 * 1024 * 1024:
                return self.send_json({"error": "That picture is empty or over 8 MB."}, 400)
            folder = os.path.join(store.DATA_DIR, "brand-logos")
            os.makedirs(folder, exist_ok=True)
            bid = re.sub(r"[^\w-]+", "", str(data.get("id") or "new"))[:40] or "new"
            for old in os.listdir(folder):
                if os.path.splitext(old)[0] == bid:
                    os.remove(os.path.join(folder, old))
            p = os.path.join(folder, bid + ext)
            with open(p, "wb") as f:
                f.write(blob)
            return self.send_json({"path": p})
        if path == "/api/video/styles/save":  # the owner's own look, built on a preset
            st = data.get("style") or {}
            if not str(st.get("name") or "").strip():
                return self.send_json({"error": "Give your style a name."}, 400)
            if st.get("direction"):  # the owner's own written direction: the video director follows it exactly
                if not str(st.get("direction") or "").strip():
                    return self.send_json({"error": "Write your video direction."}, 400)
                st["id"] = st.get("id") or store.new_id("style")
                st = dict({k: str(st.get(k) or "").strip()[:200] for k in ("id", "name")},
                          direction=str(st.get("direction") or "").strip()[:8000])
            else:
                if st.get("base") not in [x[0] for x in store.VIDEO_STYLES]:
                    st["base"] = "matte"
                st["id"] = st.get("id") or store.new_id("style")
                st = {k: str(st.get(k) or "").strip()[:600] for k in ("id", "name", "base", "accent", "bg", "ink", "font", "notes")}
            items = [x for x in store.settings().get("custom_styles") or [] if x.get("id") != st["id"]] + [st]
            store.save_settings({"custom_styles": items})
            return self.send_json({"custom_styles": items, "id": "custom:" + st["id"]})
        if path == "/api/video/styles/delete":
            items = [x for x in store.settings().get("custom_styles") or [] if "custom:" + x.get("id", "") != data.get("id")]
            store.save_settings({"custom_styles": items})
            return self.send_json({"custom_styles": items})
        if path == "/api/brands/delete":
            items = [b for b in store.brands() if b["id"] != data.get("id")]
            store.save_brands(items)
            return self.send_json({"brands": items})

        # email
        if path == "/api/email/add":
            user = (data.get("user") or "").strip()
            pw = (data.get("password") or "").replace(" ", "")
            acc = {"label": data.get("label") or user, "user": user,
                   "host": data.get("host") or tools.guess_host(user), "port": int(data.get("port") or 993)}
            tools.fetch_emails(acc, 1, password=pw)  # test login first
            tools.keychain_set(user, pw)
            s = store.settings()
            accounts = [a for a in s["email_accounts"] if a["user"] != user] + [acc]
            store.save_settings({"email_accounts": accounts})
            return self.send_json({"ok": True, "accounts": accounts})
        if path == "/api/email/remove":
            user = data.get("user")
            tools.keychain_delete(user)
            accounts = [a for a in store.settings()["email_accounts"] if a["user"] != user]
            store.save_settings({"email_accounts": accounts})
            return self.send_json({"ok": True, "accounts": accounts})
        if path == "/api/email/folder":  # an account's own folder of dated summaries
            acc = next((a for a in store.settings().get("email_accounts") or [] if a["user"] == data.get("user")), None)
            if not acc:
                return self.send_json({"error": "That email account isn't connected."}, 404)
            f = tools.inbox_folder(acc)
            os.makedirs(f, exist_ok=True)
            return self.send_json({"path": f})
        if path == "/api/email/summary":
            def job(step):
                summary, mails, parts = tools.summarize_emails(data.get("instruction", ""), step=step, account=data.get("account", ""))
                return {"text": summary, "emails": mails, "accounts": parts}
            return self.send_json({"job": agent.start_job("email", job)})

        self.send_error(404)


WINDOW = {"p": None, "url": ""}


def focus_window():
    """'Hey GRIT': bring the GRIT window to the front, or open it again if it was closed."""
    p = WINDOW["p"]
    if p is None or p.poll() is not None:
        return open_window(WINDOW["url"] or "http://127.0.0.1:%d/" % PORT)
    if sys.platform != "darwin":
        return
    subprocess.Popen(["osascript", "-e", 'tell application "System Events" to set frontmost of (first process whose unix id is %d) to true' % p.pid],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def open_window(url):
    """Open a compact app-style window (Chrome app mode if available, else the default browser)."""
    if sys.platform != "darwin":
        import webbrowser
        print("Open", url)
        webbrowser.open(url)
        return
    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if os.path.exists(chrome):
        profile = os.path.join(store.DATA_DIR, "window-profile")
        WINDOW["p"] = subprocess.Popen([chrome, "--app=" + url, "--window-size=440,760", "--window-position=1000,60",
                          "--user-data-dir=" + profile, "--autoplay-policy=no-user-gesture-required", "--no-first-run", "--no-default-browser-check"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        subprocess.Popen(["open", url])


def main():
    os.makedirs(store.DATA_DIR, exist_ok=True)
    from core import factory
    factory.restore_carry()  # first start after a factory reset: the product key comes back, nothing else
    url = "http://127.0.0.1:%d/" % PORT
    if "--wait-free" in sys.argv:  # restarting: give the old office a moment to close
        import socket
        import time
        for _ in range(75):
            try:
                socket.create_connection(("127.0.0.1", PORT), timeout=0.3).close()
                time.sleep(0.2)
            except OSError:
                break
    try:
        store.settings()  # applies the owner's chosen save folder before anything saves
    except Exception:
        pass
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:
        print("GRIT AI Office is already running →", url)
        if "--no-window" not in sys.argv:
            open_window(url)
        return
    agent.start_scheduler()
    from core import maintain
    maintain.started()
    from core import license
    license.start_background()  # renews this computer's product key activation now and then
    maintain.log("Office started · version %s · %s mode" % (maintain.version(), "custom" if maintain.running_custom() else "standard"))
    threading.Thread(target=maintain.keep_checking, daemon=True).start()
    from core import spy
    threading.Thread(target=spy.keep_watching, daemon=True).start()  # Zane's daily round of competitors  # reads one small file every few hours: is there a newer version?
    WINDOW["url"] = url
    wake.focus_window = focus_window
    if store.settings().get("wake_word"): wake.start()   # "Hey GRIT": prepares the offline voice model; the window does the listening
    threading.Thread(target=tools.ensure_edge_tts, daemon=True).start()  # natural voice package, first run only
    print("GRIT AI Office running →", url)
    if "--no-window" not in sys.argv:
        threading.Timer(0.8, open_window, [url]).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
