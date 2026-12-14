"""Mateo's outreach desk: personal emails to leads, follow-ups and replies, in one pipeline.

Leads come from Aiko's Leads.xlsx (read every run), or the owner adds or pastes them. For each lead with an email
address Mateo reads their public website, then writes a short personal email (two subject lines) and two follow-ups.
The owner sends from their own mail app ("Open in Mail"); the office never sends anything. Replies are spotted by
reading the connected inboxes (read-only, as the Inbox tab does). Everything lives in data/outreach.json and is copied
to Outreach.xlsx in Mateo's work folder.
"""
import datetime
import json
import os
import re
import threading
import urllib.parse

from . import store

STAGES = ("new", "draft", "sent", "replied", "won", "lost", "no_email")
LOCK = threading.RLock()
RUNNING = {"on": False, "step": ""}
DEFAULTS = {"offer": "", "sender": "", "signature": "", "tone": "friendly", "follow1": 3, "follow2": 7, "brand": "", "language": ""}
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


def _path():
    os.makedirs(store.DATA_DIR, exist_ok=True)
    return os.path.join(store.DATA_DIR, "outreach.json")


def load():
    try:
        with open(_path(), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        d = {}
    d.setdefault("leads", {})
    d["settings"] = dict(DEFAULTS, **(d.get("settings") or {}))
    return d


def save(d):
    tmp = _path() + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    os.replace(tmp, _path())


def _key(lead):
    e = (lead.get("email") or "").strip().lower()
    if e:
        return e
    w = re.sub(r"^https?://(www\.)?", "", (lead.get("website") or "").strip().lower()).strip("/")
    return w or re.sub(r"\W+", "-", (lead.get("business") or "").lower()).strip("-")


def today():
    return datetime.date.today().isoformat()


def _clean_lead(row, source):
    g = lambda *ks: next((str(row.get(k) or "").strip() for k in ks if str(row.get(k) or "").strip()), "")
    email = g("email", "Email", "E-mail", "email address")
    m = EMAIL.search(email)
    lead = {"business": g("business", "Business", "Company", "Name", "name")[:120], "contact": g("contact", "Contact name", "Contact")[:80],
            "email": m.group(0).lower() if m else "", "phone": g("phone", "Phone")[:40], "website": g("website", "Website", "URL")[:200],
            "city": g("city", "City", "Area")[:60], "why": g("why", "Why they fit", "Notes")[:300], "source": source}
    if not lead["business"]:
        lead["business"] = (lead["website"] and re.sub(r"^https?://(www\.)?", "", lead["website"]).split("/")[0]) or lead["email"] or "Lead"
    return lead


# ── leads in ──

def leads_files():
    """Aiko's Leads.xlsx: in her own folder, and in each team run's folder (Files › Department › Team › date)."""
    from . import brief
    out = []
    own = brief._work_file("data", "Leads.xlsx")
    if own:
        out.append(own)
    root = store.STUDIO_DIR
    try:
        for dept in os.listdir(root):
            dp = os.path.join(root, dept)
            for team in (os.listdir(dp) if os.path.isdir(dp) else []):
                tp = os.path.join(dp, team)
                for run in (os.listdir(tp) if os.path.isdir(tp) else []):
                    f = os.path.join(tp, run, "Leads.xlsx")
                    if os.path.isfile(f):
                        out.append(f)
    except OSError:
        pass
    return out


def leads_file():
    return (leads_files() or [""])[0]


def sync_leads():
    """Every lead in Aiko's Leads.xlsx files joins the pipeline once (nothing already there is changed)."""
    files = leads_files()
    if not files:
        return 0
    from . import hire
    xl = hire._xl()
    added = 0
    for path in files:
        try:
            wb = xl.load_workbook(path, read_only=True, data_only=True)
        except Exception:
            continue
        rows = []
        for ws in wb.worksheets:
            it = ws.iter_rows(values_only=True)
            head = [str(h or "").strip() for h in next(it, [])]
            for r in it:
                if any(v not in (None, "") for v in r):
                    rows.append(dict(zip(head, r)))
        added += add_leads(rows, "Aiko · Leads.xlsx")
    return added


def add_leads(rows, source="added by you"):
    n = 0
    with LOCK:
        d = load()
        for row in rows:
            lead = _clean_lead(row, source)
            k = _key(lead)
            if not k or k in d["leads"]:
                continue
            lead.update(stage="new" if lead["email"] else "no_email", added=today(), history=[{"date": today(), "what": "Added (%s)" % source}])
            d["leads"][k] = lead
            n += 1
        save(d)
    return n


def parse_pasted(text):
    """Lines like 'Business, email, website' or a pasted table; emails are found anywhere in the line."""
    rows = []
    for line in (text or "").splitlines():
        line = line.strip()
        if not line:
            continue
        cells = [c.strip() for c in re.split(r"\t|;|,|\s\|\s", line) if c.strip()]
        em = EMAIL.search(line)
        web = next((c for c in cells if re.match(r"(?i)^(https?://|www\.)|^[\w-]+\.(com|ae|net|org|co|io|shop|store)(/|$)", c) and "@" not in c), "")
        name = next((c for c in cells if "@" not in c and c != web), "")
        rows.append({"business": name, "email": em.group(0) if em else "", "website": web})
    return rows


# ── writing ──

def _research(lead, step):
    if not lead.get("website"):
        return ""
    from . import tools
    url = lead["website"] if re.match(r"(?i)^https?://", lead["website"]) else "https://" + lead["website"]
    step("Reading %s's website" % lead["business"])
    return tools.fetch_text(url, 1800)


def write_one(lead, settings, step=None):
    """Subject lines, the email and two follow-ups for one lead, from facts on their own website."""
    from . import llm, tools
    step = step or (lambda s: None)
    facts = _research(lead, step)
    b = store.brand(settings.get("brand") or "") or (store.brands() or [None])[0]
    step("Writing to %s" % lead["business"])
    sysmsg = ("You write short, personal cold emails for a small business owner. Rules: under 110 words; start with one specific, "
              "true detail about the lead's business taken ONLY from WEBSITE FACTS (if there are none, use the WHY THEY FIT note or keep it general, "
              "never invent); say plainly how we can help them; end with ONE simple question; no hype, no exclamation marks, no fake "
              "familiarity; %s tone. Sign off with the sender's name. Follow-ups are 2-3 sentences, polite, add one new reason, "
              "and refer to the first email. %s Return JSON.") % (settings.get("tone") or "friendly",
                                                                  ("Write in %s." % settings["language"]) if settings.get("language") else "Write in English.")
    user = {"lead": {k: lead.get(k, "") for k in ("business", "contact", "city", "why")}, "website_facts": facts[:1800],
            "our_business": tools.brand_card(b)[:1200] if b else "", "our_offer": settings.get("offer") or "",
            "sender": settings.get("sender") or store.owner() or ""}
    schema = {"type": "object", "properties": {k: {"type": "string"} for k in ("subject", "subject_b", "body", "follow1", "follow2", "hook")},
              "required": ["subject", "subject_b", "body", "follow1", "follow2", "hook"]}
    out = llm.chat([{"role": "system", "content": sysmsg}, {"role": "user", "content": json.dumps(user, ensure_ascii=False)}],
                   schema=schema, temperature=0.6, timeout=300)
    sig = (settings.get("signature") or "").strip()
    add_sig = lambda t: (t.rstrip() + ("\n\n" + sig if sig and sig not in t else "")).strip()
    return {"subject": out["subject"].strip()[:120], "subject_b": out["subject_b"].strip()[:120], "body": add_sig(out["body"]),
            "follow1": add_sig(out["follow1"]), "follow2": add_sig(out["follow2"]), "hook": (out.get("hook") or "").strip()[:200],
            "researched": bool(facts), "written": today(), "subject_pick": "a"}


def write_drafts(step=None, limit=25, only=None):
    step = step or (lambda s: None)
    d = load()
    if only:  # (re)write one lead's emails, whatever its stage
        todo = [only] if (d["leads"].get(only) or {}).get("email") else []
    else:
        todo = [k for k, l in d["leads"].items() if l.get("stage") == "new" and l.get("email")][:limit]
    done, problems = 0, []
    for i, k in enumerate(todo, 1):
        step("Email %d of %d" % (i, len(todo)))
        lead = load()["leads"].get(k)
        try:
            mail = write_one(lead, d["settings"], step)
        except Exception as e:
            problems.append("%s: %s" % (lead.get("business"), str(e)[:100]))
            continue
        with LOCK:
            d2 = load()
            l2 = d2["leads"].get(k)
            if not l2:
                continue
            l2.update(mail=mail, stage="draft" if l2.get("stage") == "new" else l2.get("stage"))
            l2.setdefault("history", []).append({"date": today(), "what": "Email written" + (" (rewritten)" if only else "")})
            save(d2)
        done += 1
    export_excel()
    return done, problems


# ── the pipeline ──

def follow_due(lead, settings, on=None):
    """Which follow-up is due now (1 or 2), or 0."""
    if lead.get("stage") != "sent" or not lead.get("sent"):
        return 0
    on = on or datetime.date.today()
    days = (on - datetime.date.fromisoformat(lead["sent"])).days
    if lead.get("follow2_sent"):
        return 0
    if lead.get("follow1_sent"):
        return 2 if (on - datetime.date.fromisoformat(lead["follow1_sent"])).days >= max(1, int(settings["follow2"]) - int(settings["follow1"])) else 0
    return 1 if days >= int(settings["follow1"]) else 0


def mark(key, what, extra=None):
    """The owner's buttons: sent, follow1, follow2, replied, won, lost, reopen, notes, edit."""
    with LOCK:
        d = load()
        l = d["leads"].get(key)
        if not l:
            return None
        t = today()
        if what == "sent":
            l.update(stage="sent", sent=t)
        elif what in ("follow1", "follow2"):
            l[what + "_sent"] = t
        elif what in ("replied", "won", "lost"):
            l["stage"] = what
            l[what + "_on"] = t
        elif what == "reopen":
            l["stage"] = "draft" if l.get("mail") else ("new" if l.get("email") else "no_email")
        elif what == "edit":
            m = l.setdefault("mail", {})
            for k in ("subject", "subject_b", "body", "follow1", "follow2", "subject_pick"):
                if k in (extra or {}):
                    m[k] = str(extra[k])[:5000]
            for k in ("email", "contact", "notes", "business", "website"):
                if k in (extra or {}):
                    l[k] = str(extra[k])[:500]
            if l.get("email") and l.get("stage") == "no_email":
                l["stage"] = "new"
        elif what == "delete":
            d["leads"].pop(key, None)
            save(d)
            return {}
        label = {"sent": "Marked as sent", "follow1": "Follow-up 1 sent", "follow2": "Follow-up 2 sent", "replied": "Replied",
                 "won": "Won", "lost": "Not interested", "reopen": "Reopened", "edit": "Edited"}.get(what)
        if label and what != "edit":
            l.setdefault("history", []).append({"date": t, "what": label})
        save(d)
        return l


def check_replies(step=None):
    """Read the connected inboxes (read-only) for mail from leads we've emailed. Returns how many new replies."""
    from . import tools
    step = step or (lambda s: None)
    accounts = store.settings().get("email_accounts") or []
    if not accounts:
        return 0, "Connect an inbox (Inbox › Accounts) and Mateo spots replies by himself."
    d = load()
    waiting = {l["email"]: k for k, l in d["leads"].items() if l.get("stage") == "sent" and l.get("email")}
    domains = {l["email"].split("@")[1]: k for k, l in d["leads"].items() if l.get("stage") == "sent" and l.get("email")
               and l["email"].split("@")[1] not in ("gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com")}
    if not waiting:
        return 0, ""
    found, notes = 0, []
    for a in accounts:
        step("Looking for replies in %s" % (a.get("label") or a["user"]))
        try:
            mails = tools.fetch_emails(a, 60)
        except Exception as e:
            notes.append("%s: %s" % (a.get("label") or a["user"], str(e)[:80]))
            continue
        for m in mails:
            addr = (m.get("from_addr") or "").lower()
            k = waiting.get(addr) or domains.get(addr.split("@")[-1])
            if k:
                with LOCK:
                    d2 = load()
                    l = d2["leads"].get(k)
                    if l and l.get("stage") == "sent":
                        l.update(stage="replied", replied_on=today(), reply={"subject": m.get("subject", ""), "snippet": m.get("snippet", "")[:400],
                                                                             "date": m.get("date", ""), "account": m.get("account", "")})
                        l.setdefault("history", []).append({"date": today(), "what": "Reply spotted in %s" % m.get("account", "your inbox")})
                        save(d2)
                        found += 1
    return found, "; ".join(notes)


def counts():
    d = load()
    s = d["settings"]
    ls = list(d["leads"].values())
    c = {st: len([l for l in ls if l.get("stage") == st]) for st in STAGES}
    emailed = len([l for l in ls if l.get("sent")])
    return {"leads_total": len(ls), "drafts": c["draft"], "emails": len([l for l in ls if l.get("mail")]), "sent": emailed,
            "replied": c["replied"] + c["won"] + len([l for l in ls if l.get("stage") == "lost" and l.get("replied_on")]),
            "won": c["won"], "followups_due": len([l for l in ls if follow_due(l, s)])}


def board():
    d = load()
    s = d["settings"]
    rows = []
    for k, l in d["leads"].items():
        due = follow_due(l, s)
        rows.append(dict({kk: l.get(kk, "") for kk in ("business", "contact", "email", "website", "city", "why", "stage", "sent", "added", "source", "notes")},
                         key=k, due=due, subject=((l.get("mail") or {}).get("subject", "")), researched=(l.get("mail") or {}).get("researched", False)))
    order = {"replied": 0, "draft": 2, "sent": 3, "new": 4, "won": 5, "no_email": 6, "lost": 7}
    rows.sort(key=lambda r: (0 if r["due"] else 1, order.get(r["stage"], 9), r.get("added", "")))
    c = counts()
    c["reply_rate"] = int(round(100.0 * c["replied"] / c["sent"])) if c["sent"] else None
    return {"rows": rows, "counts": c, "settings": s, "running": dict(RUNNING), "leads_file": bool(leads_file()),
            "inbox": bool(store.settings().get("email_accounts"))}


def lead(key):
    d = load()
    l = d["leads"].get(key)
    if not l:
        return None
    return dict(l, key=key, due=follow_due(l, d["settings"]), mailto=mailto(l, d["settings"]))


def mailto(l, s=None):
    m = l.get("mail") or {}
    if not (l.get("email") and m):
        return {}
    subj = m.get("subject_b") if m.get("subject_pick") == "b" and m.get("subject_b") else m.get("subject", "")
    out = {"first": "mailto:%s?%s" % (l["email"], urllib.parse.urlencode({"subject": subj, "body": m.get("body", "")}, quote_via=urllib.parse.quote))}
    for n in ("1", "2"):
        if m.get("follow" + n):
            out["follow" + n] = "mailto:%s?%s" % (l["email"], urllib.parse.urlencode({"subject": "Re: " + subj, "body": m["follow" + n]}, quote_via=urllib.parse.quote))
    return out


# ── running ──

def run(step=None):
    """Mateo's round: new leads in, emails written, replies spotted, follow-ups listed. Returns a short report."""
    step = step or (lambda s: None)
    if RUNNING["on"]:
        return "Mateo is already working."
    RUNNING.update(on=True)
    up = lambda s: (RUNNING.update(step=s), step(s))
    try:
        up("Checking Aiko's leads")
        try:
            added = sync_leads()
        except Exception as e:
            added = 0
            up("Couldn't read Leads.xlsx: %s" % e)
        written, problems = write_drafts(up)
        replies, note = check_replies(up)
        c = counts()
        lines = ["%d new lead%s, %d email%s written, %d new repl%s." % (added, "" if added == 1 else "s", written, "" if written == 1 else "s",
                                                                       replies, "y" if replies == 1 else "ies"),
                 "Ready to send: %d · Sent: %d · Replies: %d · Follow-ups due: %d" % (c["drafts"], c["sent"], c["replied"], c["followups_due"])]
        if problems:
            lines.append("Couldn't write: " + "; ".join(problems[:5]))
        if note:
            lines.append(note)
        lines.append("Open Mateo's desk to read, edit and send them from your own mail app. Nothing was sent.")
        return "\n".join(lines)
    finally:
        RUNNING.update(on=False, step="")
        export_excel()


def start():
    if RUNNING["on"]:
        return False
    threading.Thread(target=run, daemon=True).start()
    return True


def export_excel():
    """Outreach.xlsx in Mateo's work folder: the whole pipeline, for the owner's records."""
    try:
        from . import hire
        b = next((x for x in store.bots() if x.get("tool") == "outreach"), None)
        if not b:
            return ""
        folder = hire.work_folder(b)
        d = load()
        cols = ["Business", "Contact name", "Email", "Website", "City", "Stage", "Subject", "Email text", "Follow-up 1", "Follow-up 2",
                "Sent", "Follow-up 1 sent", "Follow-up 2 sent", "Replied", "Notes"]
        rows = []
        for l in d["leads"].values():
            m = l.get("mail") or {}
            rows.append([l.get("business", ""), l.get("contact", ""), l.get("email", ""), l.get("website", ""), l.get("city", ""),
                         {"new": "New", "draft": "Ready to send", "sent": "Sent", "replied": "Replied", "won": "Won", "lost": "Not interested",
                          "no_email": "No email"}.get(l.get("stage"), l.get("stage")),
                         m.get("subject", ""), m.get("body", ""), m.get("follow1", ""), m.get("follow2", ""), l.get("sent", ""),
                         l.get("follow1_sent", ""), l.get("follow2_sent", ""), l.get("replied_on", ""), l.get("notes", "")])
        hire.sheet_set_rows(folder, "Outreach.xlsx", "Pipeline", cols, rows)
        return os.path.join(folder, "Outreach.xlsx")
    except Exception:
        return ""
