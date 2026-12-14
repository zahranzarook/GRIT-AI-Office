"""James's daily brief: one well-organised page on what the office did in the last day.

The facts come from the office's own records (runs, files, leads, emails, Zane's competitor timeline, schedules),
laid out the same way every time. The local model only writes the short "In short" lines and the priorities, from
those facts; if no model answers, plain sentences are used. Saved as a dated Word document in Files › Reports.
"""
import datetime
import json
import os
import re

from . import store

HOURS = 24


def _when(s):
    try:
        return datetime.datetime.strptime(s, "%Y-%m-%d %H:%M")
    except (TypeError, ValueError):
        return None


def _first_line(text):
    t = re.sub(r"^❌\s*ERROR\s*[—-]\s*[^:]+:\s*", "", (text or "").strip())
    return (t.splitlines() or [""])[0][:160]


def _sheet_rows(path):
    try:
        from . import hire
        xl = hire._xl()
        wb = xl.load_workbook(path, read_only=True, data_only=True)
        return sum(max(0, ws.max_row - 1) for ws in wb.worksheets)
    except Exception:
        return None


def _work_file(bot_id, name):
    from . import hire
    b = next((x for x in store.bots() if x["id"] == bot_id), None)
    if not b:
        return ""
    f = (b.get("folder") or "").strip()
    f = os.path.expanduser(f) if f else os.path.join(hire.team_root(), hire.safe_name(b.get("name", "")))
    p = os.path.join(f, name)
    return p if os.path.isfile(p) else ""


def counts():
    """Totals that grow over time (leads, emails); the brief shows how much they grew since the last brief."""
    out = {}
    try:
        from . import outreach
        files = outreach.leads_files()  # Aiko's own sheet and each team run's
        if files:
            out["leads"] = sum(_sheet_rows(f) or 0 for f in files)
        out.update(outreach.counts())
    except Exception:
        mails = _work_file("inbox", "Outreach.xlsx")
        if mails:
            out["emails"] = _sheet_rows(mails)
    return {k: v for k, v in out.items() if v is not None}


def facts(now=None):
    now = now or datetime.datetime.now()
    since = now - datetime.timedelta(hours=HOURS)
    bots = {b["id"]: b for b in store.bots()}
    runs = [r for r in store.load("runs", []) if (_when(r.get("at")) or datetime.datetime.min) >= since]
    # one line per piece of work: a team run (many steps) or a single person's run
    groups = {}
    for r in reversed(runs):  # oldest first
        key = r.get("run") or ("%s %s" % (r.get("bot"), r.get("at")))
        g = groups.setdefault(key, {"title": r.get("title") or r.get("name", ""), "brand": r.get("brand") or "", "at": r.get("at", ""),
                                    "steps": [], "status": "done", "files": [], "problem": ""})
        g["steps"].append(r.get("step") or r.get("name", ""))
        if r.get("status") == "error":
            g["status"], g["problem"] = "error", g["problem"] or _first_line(r.get("full") or r.get("preview"))
        if r.get("path") and r.get("status") == "done" and r.get("step") != "Started" and re.search(r"\.\w{2,5}$", r["path"]):
            g["files"].append(r["path"])
        g["end"] = r.get("at", "")
    work = list(groups.values())
    people = {}
    for r in runs:
        if r.get("bot") in bots and r.get("step") != "Started":
            p = people.setdefault(r["bot"], {"done": 0, "error": 0})
            p["error" if r.get("status") == "error" else "done"] += 1
    team = []
    for bid, b in bots.items():
        if b.get("tool") == "manage":
            continue  # James writes the brief; he isn't idle
        p = people.get(bid)
        team.append({"name": b["name"], "job": (b.get("title") or "").title(), "done": p["done"] if p else 0,
                     "errors": p["error"] if p else 0})
    # Zane: what competitors did
    spied = []
    try:
        from . import spy
        day = since.date().isoformat()
        for c in spy.competitors():
            for e in spy.history(c["id"]).get("events", []):
                if e.get("date", "") >= day and e.get("kind") not in ("start", "problem"):
                    spied.append({"who": c["name"], "text": e["text"], "kind": e["kind"]})
    except Exception:
        pass
    order = {"offer": 0, "price": 1, "video": 2, "page": 3, "growth": 4}
    spied.sort(key=lambda e: order.get(e["kind"], 9))
    # what's coming up next
    tomorrow = (now + datetime.timedelta(days=1)).date()
    wd = tomorrow.weekday()
    coming = []
    for d in store.departments():
        for t in d.get("teams", []):
            s = t.get("schedule") or {}
            if s.get("enabled") and wd in (s.get("days") or []):
                coming.append({"time": s.get("time", ""), "what": "%s · %s" % (d["name"], t["name"])})
    for b in bots.values():
        s = b.get("schedule") or {}
        if s.get("enabled") and wd in (s.get("days") or []):
            coming.append({"time": s.get("time", ""), "what": b["name"] + (" · " + b["title"].title() if b.get("title") else "")})
    coming.sort(key=lambda x: x["time"])
    # growth since the last brief
    now_counts = counts()
    before = store.load("brief_counts", {})
    grew = {k: v - before.get(k, v) for k, v in now_counts.items() if isinstance(v, int)}
    return {"date": now, "since": since, "work": work, "team": team, "spied": spied, "coming": coming, "tomorrow": tomorrow,
            "counts": now_counts, "grew": grew,
            "videos": len([w for w in work if w["status"] == "done" and any(re.search(r"\.(mp4|mov)$", f or "", re.I) or "Video" in (s or "")
                                                                            for f in w["files"] for s in w["steps"])])}


def _ai_lines(f):
    """'In short' and three priorities, written by the local model from the facts only."""
    from . import llm
    data = {"finished": [w["title"] + (" (" + w["brand"] + ")" if w["brand"] else "") for w in f["work"] if w["status"] == "done"],
            "problems": ["%s: %s" % (w["title"], w["problem"]) for w in f["work"] if w["status"] == "error"],
            "competitors": ["%s: %s" % (e["who"], e["text"]) for e in f["spied"][:8]],
            "new_leads": f["grew"].get("leads"), "new_emails": f["grew"].get("emails"),
            "idle": [t["name"] for t in f["team"] if not t["done"] and not t["errors"]],
            "tomorrow": [c["time"] + " " + c["what"] for c in f["coming"]]}
    try:
        out = llm.chat([{"role": "system", "content": "You are James, the office manager, writing the owner's daily brief. Use ONLY the facts given. "
                         "Plain, direct English, no hype. JSON: {\"summary\": \"2-3 short sentences: what got done, what went wrong, "
                         "what matters most\", \"priorities\": [\"3 short, concrete actions for tomorrow, each naming who or what\"]}"},
                        {"role": "user", "content": json.dumps(data, ensure_ascii=False)[:5000]}],
                       schema={"type": "object", "properties": {"summary": {"type": "string"}, "priorities": {"type": "array", "items": {"type": "string"}}},
                               "required": ["summary", "priorities"]}, temperature=0.3, timeout=240)
        if out.get("summary"):
            return out["summary"].strip(), [p.strip() for p in out.get("priorities") or [] if p.strip()][:3]
    except Exception:
        pass
    done = len(data["finished"])
    s = "%d piece%s of work finished" % (done, "" if done == 1 else "s")
    s += (", %d hit a problem." % len(data["problems"])) if data["problems"] else ", nothing went wrong."
    if data["competitors"]:
        s += " Competitors made %d change%s worth a look." % (len(data["competitors"]), "" if len(data["competitors"]) == 1 else "s")
    pr = (["Fix: " + p for p in data["problems"][:2]] + ["Check what competitors changed (Zane's dashboard)" if data["competitors"] else ""]
          + ["Give work to: " + ", ".join(data["idle"][:4]) if data["idle"] else ""])
    return s, [p for p in pr if p][:3]


def text(f, summary, priorities):
    done = [w for w in f["work"] if w["status"] == "done"]
    bad = [w for w in f["work"] if w["status"] == "error"]
    L = ["## In short", summary, "", "## At a glance",
         "- Work finished: **%d**%s" % (len(done), ("  ·  problems: **%d**" % len(bad)) if bad else ""),
         ]
    if "leads" in f["counts"]:
        L.append("- Leads: **%d** in total (%s since the last brief)" % (f["counts"]["leads"], "%+d" % f["grew"].get("leads", 0)))
    if "emails" in f["counts"]:
        L.append("- Outreach emails: **%d** in total (%s since the last brief)" % (f["counts"]["emails"], "%+d" % f["grew"].get("emails", 0)))
    for k, lab in (("sent", "Emails sent"), ("replied", "Replies"), ("followups_due", "Follow-ups due")):
        if k in f["counts"]:
            L.append("- %s: **%d**" % (lab, f["counts"][k]))
    if f["spied"]:
        L.append("- Competitor changes spotted by Zane: **%d**" % len(f["spied"]))
    if bad:
        L += ["", "## Needs your attention"] + ["- **%s**%s: %s" % (w["title"], " (%s)" % w["brand"] if w["brand"] else "", w["problem"]) for w in bad]
    L += ["", "## Done"]
    if done:
        by = {}
        for w in done:
            by.setdefault(w["brand"] or "General", []).append(w)
        for brand, ws in by.items():
            L.append("**%s**" % brand)
            for w in ws:
                files = [os.path.basename(p) for p in w["files"] if p][-2:]
                L.append("- %s · %s%s" % (w["end"][-5:], w["title"], (" → " + ", ".join(files)) if files else ""))
    else:
        L.append("- Nothing finished in the last %d hours." % HOURS)
    if f["spied"]:
        L += ["", "## Competitors"] + ["- **%s**: %s" % (e["who"], e["text"]) for e in f["spied"][:8]]
        if len(f["spied"]) > 8:
            L.append("- …and %d more in Zane's dashboard" % (len(f["spied"]) - 8))
    L += ["", "## The team"]
    for t in f["team"]:
        if t["done"] or t["errors"]:
            L.append("- **%s** (%s): %d finished%s" % (t["name"], t["job"], t["done"], (", %d problem%s" % (t["errors"], "" if t["errors"] == 1 else "s")) if t["errors"] else ""))
    idle = [t["name"] for t in f["team"] if not t["done"] and not t["errors"]]
    if idle:
        L.append("- No work today: %s" % ", ".join(idle))
    L += ["", "## Coming up (%s)" % f["tomorrow"].strftime("%a %d %b")]
    L += ["- %s · %s" % (c["time"], c["what"]) for c in f["coming"]] or ["- Nothing scheduled. Turn on a schedule in a team or a person's settings."]
    if priorities:
        L += ["", "## Priorities for tomorrow"] + ["%d. %s" % (i, p) for i, p in enumerate(priorities, 1)]
    return "\n".join(L)


def make(step=None):
    """Build, save and return the brief: {"output": text, "path": docx}."""
    step = step or (lambda s: None)
    step("Collecting what everyone did")
    f = facts()
    step("Writing the brief")
    summary, priorities = _ai_lines(f)
    body = text(f, summary, priorities)
    folder = os.path.join(store.STUDIO_DIR, "Reports")
    os.makedirs(folder, exist_ok=True)
    title = "Daily brief %s" % f["date"].strftime("%a %d %b %Y")
    sub = "James, office manager · %s → %s" % (f["since"].strftime("%d %b %H:%M"), f["date"].strftime("%d %b %H:%M"))
    try:
        from . import word
        path = word.save_docx(folder, title, body, sub)
    except ImportError:
        path = store.save_output(title, body, folder)
    store.save("brief_counts", f["counts"])
    return {"output": "# " + title + "\n" + sub + "\n\n" + body, "notes": "", "path": path}
