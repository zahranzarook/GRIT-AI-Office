"""What each team member really did: their work record, so they answer questions about it truthfully.

Used when the owner asks a team member something (in a meeting, or "Zane, what did you do today?" in the chat).
The record is built from the office's own data (runs, files, schedules, Zane's competitor checks, Mateo's outreach
desk); the model is told to answer only from it and to say plainly when something isn't there.
"""
import datetime
import os
import re

from . import store

DAYS = 7  # how far back a team member remembers their own work

RULES = (
    "HOW TO ANSWER (these rules come before everything else):\n"
    "1. Facts only from YOUR WORK RECORD below or from this conversation. Never invent work, brands, competitors, "
    "people, prices, numbers, dates, links, hashtags, file names, results or plans.\n"
    "2. Only your own work. You don't have your teammates' records. If you're asked what someone else did, found or "
    "made, say you don't have their record and that the owner can ask them by name. Never guess for them.\n"
    "3. Team work: when asked about work you did in a team, say what you received and from whom, what you did with "
    "it, and who you passed it to, exactly as your record shows. If your record doesn't show a hand-off, don't make one up.\n"
    "4. Be exact about how things went: 'done', 'failed' (and why, if the record says) or 'stopped'. Never call "
    "failed or stopped work done, and never say work is finished or started when it isn't in your record.\n"
    "5. Talking isn't working. In a conversation you can't start, finish or check anything: don't say 'I just "
    "checked' or 'I've updated it'. Say what you would do, and that the owner can start you (Run, or ask in chat).\n"
    "6. If the record doesn't have the answer, say so plainly in your own words ('I haven't checked them yet', "
    "'Nothing on that in my work so far') and offer what you can do instead.\n"
    "7. If you're not sure what the owner means, ask one short question instead of guessing.\n"
    "8. 'Can you do this?': answer honestly from your job. Say yes and how, or say it isn't your job and who in the "
    "team does it. Never promise things the office can't do (you never send emails, post on social media or log in to "
    "anyone's accounts).\n"
    "9. Your brand(s) only, by name. Never bring in a business, competitor or person that isn't in your record or the conversation.\n"
    "10. Opinions and ideas are fine when asked, but say they're suggestions, not things that happened.\n"
    "11. Keep it conversational: first person, 1-4 short sentences, no lists unless asked, no made-up enthusiasm.\n"
)


def _when(s):
    try:
        return datetime.datetime.strptime((s or "")[:16], "%Y-%m-%d %H:%M")
    except ValueError:
        try:
            return datetime.datetime.strptime((s or "")[:10], "%Y-%m-%d")
        except ValueError:
            return None


def _day_label(d, today):
    if d == today:
        return "Today"
    if d == today - datetime.timedelta(days=1):
        return "Yesterday"
    return d.strftime("%A %d %b")


def _runs(bot, now):
    """This person's own work over the last DAYS days, one line per piece of work, newest day first, with who handed
    the work to them and who they passed it to (from the order of the team run)."""
    since = now - datetime.timedelta(days=DAYS)
    groups = {}
    order = {}  # run id → [(time, bot id, name)] in the order the team worked
    names = {b["id"]: b["name"] for b in store.bots()}
    all_runs = store.load("runs", [])
    for r in all_runs:
        if r.get("run") and r.get("bot") and r.get("step") != "Started":
            at = _when(r.get("at"))
            if at and at >= since:
                order.setdefault(r["run"], []).append((at, r["bot"], names.get(r["bot"]) or (r.get("name") or "").split(" · ")[0]))
    for r in all_runs:
        if r.get("bot") != bot["id"]:
            continue
        at = _when(r.get("at"))
        if not at or at < since:
            continue
        key = r.get("run") or "%s %s" % (r.get("title"), r.get("at"))
        g = groups.setdefault(key, {"at": at, "title": r.get("title") or r.get("name") or "", "brand": r.get("brand") or "",
                                    "status": "done", "files": [], "problem": "", "run": r.get("run") or ""})
        g["at"] = min(g["at"], at)
        if r.get("status") == "error":
            g["status"] = "error"
            g["problem"] = g["problem"] or ((r.get("preview") or r.get("full") or "").strip().splitlines() or [""])[0][:140]
        elif r.get("status") == "stopped" and g["status"] != "error":
            g["status"] = "stopped"
        p = r.get("path") or ""
        if p and r.get("status") == "done" and re.search(r"\.\w{2,5}$", p):
            g["files"].append(os.path.basename(p))
    today = now.date()
    by_day = {}
    for g in sorted(groups.values(), key=lambda x: x["at"]):
        line = "%s %s" % (g["at"].strftime("%H:%M"), g["title"] or "work")
        if g["brand"]:
            line += " (brand: %s)" % g["brand"]
        line += {"done": "", "error": " - FAILED: " + (g["problem"] or "an error"), "stopped": " - stopped before it finished"}[g["status"]]
        if g["files"]:
            line += " - files: " + ", ".join(dict.fromkeys(g["files"]))[:200]
        seq = sorted(order.get(g["run"], []))
        mine = [i for i, x in enumerate(seq) if x[1] == bot["id"]]
        if mine:
            before = [x[2] for x in seq[:mine[0]] if x[1] != bot["id"]]
            after = [x[2] for x in seq[mine[-1] + 1:] if x[1] != bot["id"]]
            line += " - received from: " + (before[-1] if before else "the owner or a schedule (you started it)")
            line += " - passed to: " + (after[0] if after else "nobody (you were last" + (")" if g["status"] == "done" else ", or it stopped with you)"))
        by_day.setdefault(g["at"].date(), []).append(line)
    out = []
    for d in sorted(by_day, reverse=True):
        out.append("%s:\n  - %s" % (_day_label(d, today), "\n  - ".join(by_day[d][-8:])))
    return out


def _spy():
    from . import spy
    comps = spy.competitors()
    if not comps:
        return ["Competitors you watch: none yet. The owner hasn't added any competitor."]
    out = ["Competitors you watch (the ONLY ones you know about):"]
    since = (datetime.date.today() - datetime.timedelta(days=DAYS)).isoformat()
    for c in comps[:12]:
        h = spy.history(c["id"])
        snaps = h.get("snapshots") or []
        last = snaps[-1] if snaps else None
        where = ", ".join(x for x in (c.get("website"), c.get("youtube")) if x) or "no website or channel given"
        if not last:
            state = "not checked yet"
        else:
            probs = [x["error"] for x in (last.get("web"), last.get("yt")) if isinstance(x, dict) and x.get("error")]
            state = "last checked %s" % (last.get("at") or last.get("date"))
            if probs:
                state += "; problem: " + "; ".join(probs)[:200]
        out.append("- %s (%s): %s" % (c["name"], where, state))
        events = [e for e in h.get("events", []) if e.get("date", "") >= since and e.get("kind") != "start"]
        for e in events[-6:]:
            out.append("    %s: %s" % (e.get("date"), (e.get("text") or "")[:180]))
        if last and not events:
            out.append("    nothing new found in the last %d days" % DAYS)
    return out


def _outreach():
    from . import outreach
    d = outreach.load()
    c = outreach.counts()
    s = d["settings"]
    out = ["Outreach desk: %d leads, %d emails written, %d sent by the owner, %d replied, %d won, %d follow-ups due." % (
        c["leads_total"], c["emails"], c["sent"], c["replied"], c["won"], c["followups_due"])]
    out.append("Pitch set: " + ("yes: " + (s.get("offer") or "")[:160] if (s.get("offer") or "").strip() else "no (the owner hasn't written it yet)"))
    leads = sorted(d["leads"].values(), key=lambda l: l.get("added", ""), reverse=True)[:8]
    if leads:
        out.append("Latest leads: " + "; ".join("%s (%s)" % (l.get("business") or l.get("email") or "?", l.get("stage", "new")) for l in leads))
    out.append("You never send emails yourself: the owner sends them from their own mail app.")
    return out


def _brief():
    folder = os.path.join(store.STUDIO_DIR, "Reports")
    try:
        files = sorted((f for f in os.listdir(folder) if f.lower().endswith(".docx")),
                       key=lambda f: os.path.getmtime(os.path.join(folder, f)), reverse=True)
    except OSError:
        files = []
    return ["Latest daily brief: " + files[0]] if files else ["Daily brief: none written yet."]


def _teams(bot):
    """Who this person gets work from and passes it to, as the office is set up (not what happened)."""
    by_id = {b["id"]: b["name"] for b in store.bots()}
    out = []
    if bot.get("next") in by_id:
        out.append("you pass your work to %s" % by_id[bot["next"]])
    froms = [b["name"] for b in store.bots() if b.get("next") == bot["id"]]
    if froms:
        out.append("%s pass(es) work to you" % ", ".join(froms))
    for d in store.departments():
        for t in d.get("teams", []):
            steps = [x for x in (t.get("steps") or []) if x in by_id]
            if bot["id"] in steps:
                i = steps.index(bot["id"])
                out.append("in the team '%s' (%s): %s → you → %s" % (
                    t.get("name", ""), d.get("name", ""), by_id[steps[i - 1]] if i else "the owner's request",
                    by_id[steps[i + 1]] if i + 1 < len(steps) else "finished"))
    return out


def record(bot, now=None):
    """The whole work record for one team member, as plain text for the model."""
    now = now or datetime.datetime.now()
    out = ["Today is %s." % now.strftime("%A %d %B %Y, %H:%M")]
    if bot.get("tool") == "agent" and (bot.get("task") or bot.get("description")):
        out.append("Your job (as the owner described it): " + (bot.get("task") or bot.get("description"))[:400])
    teams = _teams(bot)
    out.append("How the team is set up: " + ("; ".join(teams) if teams else "you work on your own"))
    brand = store.brand(bot.get("brand", "")) if bot.get("brand") else None
    out.append("Your brand: " + (brand["name"] if brand else "none set (you work for whichever brand the owner names)"))
    sch = bot.get("schedule") or {}
    out.append("Your schedule: " + ("every day at %s" % sch.get("time", "17:00") if sch.get("enabled") else "none (you work when asked)"))
    tool = bot.get("tool")
    try:
        if tool == "spy":
            out += _spy()
        elif tool == "outreach":
            out += _outreach()
        elif tool == "manage":
            out += _brief()
    except Exception:
        pass
    work = _runs(bot, now)
    out.append("Your work in the last %d days:" % DAYS)
    out += work or ["  (nothing: you haven't done any work in the last %d days)" % DAYS]
    return "\n".join(out)


QUESTION = re.compile(
    r"(\?\s*$|^(what|whats|what's|did|do|does|have|has|had|can|could|would|will|are|is|were|was|how|why|when|where|which|who|any|tell me|show me)\b)",
    re.I)


def is_question(rest):
    """'Zane, what did you do today?' is a question to answer, not a job to run."""
    rest = (rest or "").strip()
    if not rest:
        return False
    if re.match(r"^(can|could|would|will) you (please )?(make|create|write|research|find|check|draft|build|prepare|do)\b.*[^?]$", rest, re.I):
        return False  # "can you write a post about X" (no question mark) is a polite job
    return bool(QUESTION.search(rest))


def answer(bot, question, history=None):
    """One team member answers the owner from their own work record."""
    from . import llm
    jobs = {"spy": "competitor spy: watches competitors' websites and YouTube channels",
            "outreach": "outreach writer: writes personal emails and follow-ups to leads; the owner sends them",
            "manage": "office manager: checks the team's work and writes the daily brief"}
    job = jobs.get(bot.get("tool")) or (bot.get("title") or bot.get("task") or "team member")
    sys = ("You are %s, %s, in the owner's AI office. %s\n\n%s\nYOUR WORK RECORD (the truth; nothing else happened):\n%s\n\n%s"
           % (bot["name"], job, (bot.get("role") or "")[:600], RULES, record(bot), llm.language_rule(question)))
    msgs = [{"role": "system", "content": sys}]
    for m in (history or [])[-6:]:
        msgs.append(m)
    msgs.append({"role": "user", "content": question})
    reply = llm.chat(msgs, temperature=0.3)
    return re.sub(r"^\**%s\**\s*[:\-–]\s*" % re.escape(bot["name"]), "", (reply or "").strip(), flags=re.I)
