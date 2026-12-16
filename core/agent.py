"""The brain: understands a request, picks a tool, runs bots and bot teams, and schedules them."""
import json
import os
import re
import random
import signal
import subprocess
import threading
import time
import traceback

from . import gemini, images, llm, openedit, store, tools, video, word, rules

# ───────────────────────── background jobs ─────────────────────────

JOBS = {}
_jobs_lock = threading.Lock()


class Stopped(BaseException):
    """Raised at the next progress step after the owner presses Stop (BaseException so generic `except Exception` can't swallow it)."""


_cur = threading.local()  # the job this thread is working for
PROCS = {}  # job id → the programs it started (kept out of the job itself, which goes to the app as JSON)
_RealPopen = subprocess.Popen


class _JobPopen(_RealPopen):
    """Every program a job starts (ffmpeg, the Remotion render, Ollama calls...) is remembered, so Stop can end it at once."""
    def __init__(self, *a, **k):
        job = getattr(_cur, "job", None)
        if job is not None:
            k.setdefault("start_new_session", True)  # its own process group: the whole render tree stops together
        super().__init__(*a, **k)
        if job is not None:
            PROCS.setdefault(job["id"], []).append(self)


subprocess.Popen = _JobPopen


def stop_job(jid):
    job = JOBS.get(jid)
    if job and job["status"] == "running":
        job["stop"] = True
        for p in PROCS.get(jid, []):
            try:
                if p.poll() is None:
                    os.killpg(p.pid, signal.SIGTERM)
            except Exception:
                try:
                    p.kill()
                except Exception:
                    pass
    return bool(job)


def stop_work(bot=None):
    """Stop what a team member (or, with no one named, everybody) is doing right now. Returns the names stopped."""
    me = getattr(_cur, "job", None)
    names = []
    for jid, job in list(JOBS.items()):
        if job is me or job["status"] != "running" or job["kind"] == "meeting" and bot:
            continue
        if bot and job.get("who") not in (bot["id"], None):
            continue
        if bot and job.get("who") is None and (BOT_STATUS.get(bot["id"]) or {}).get("state") != "working":
            continue
        stop_job(jid)
        names.append(job.get("who") or job["kind"])
    for b in store.bots():  # their desks go quiet
        if (BOT_STATUS.get(b["id"]) or {}).get("state") == "working" and (not bot or b["id"] == bot["id"]):
            set_status(b["id"], "idle", "Stopped")
    return names


def start_job(kind, fn, *args):
    jid = store.new_id("job")
    job = {"id": jid, "kind": kind, "status": "running", "steps": [], "result": None, "error": None,
           "started": time.time(), "who": args[0] if kind in ("bot", "schedule") and args and isinstance(args[0], str) else None,
           "title": "", "brand": "", "run": ""}  # title/brand/run: shown in the floating work box
    with _jobs_lock:
        JOBS[jid] = job
        for old in [k for k, v in JOBS.items() if time.time() - v["started"] > 3600]:
            JOBS.pop(old, None)
            PROCS.pop(old, None)

    def step(text):
        if job.get("stop"):
            raise Stopped()
        job["steps"].append(text)

    step.job = job  # lets a task stream partial results (used by meetings)

    def runner():
        _cur.job = job
        try:
            job["result"] = fn(step, *args)
            job["status"] = "stopped" if job.get("stop") else "done"
        except Stopped:
            job["status"] = "stopped"
        except Exception as e:
            if job.get("stop"):  # a program it was running got ended by Stop
                job["status"] = "stopped"
                return
            traceback.print_exc()
            from core import maintain
            maintain.log_error("job %s" % kind, e)
            job["error"] = str(e)
            job["status"] = "error"

    def runner_done():
        runner()
        job["ended"] = time.time()

    threading.Thread(target=runner_done, daemon=True).start()
    return jid


def live_jobs():
    """Team and bot work for the floating work box: what's running, plus what finished in the last 30 minutes."""
    now, out = time.time(), []
    for j in list(JOBS.values()):
        if j["kind"] not in ("bot", "team", "schedule", "email") or (j.get("ended") and now - j["ended"] > 1800):
            continue
        out.append({"id": j["id"], "kind": j["kind"], "title": j.get("title") or "", "brand": j.get("brand") or "",
                    "run": j.get("run") or "", "status": j["status"], "steps": j["steps"][-6:], "count": len(j["steps"]),
                    "error": (j.get("error") or "")[:300], "started": j["started"], "ended": j.get("ended"),
                    "outcome": _outcome(j.get("result"))})
    return sorted(out, key=lambda x: -x["started"])


_UNFINISHED = re.compile(r"NOT FINISHED|❌|ERROR|used all \d+ steps|stopped early", re.I)


def _outcome(result):
    """'error' when anyone in the run failed or stopped early (the same test Recent runs uses), else ''."""
    if not isinstance(result, list):
        return ""
    for r in result:
        if isinstance(r, dict) and (r.get("status") == "error"
                                    or _UNFINISHED.search("%s\n%s" % (r.get("notes") or "", r.get("output") or ""))):
            return "error"
    return ""


def _begin_run(brand_label, title):
    """Number this run for its brand (DDMMYYYY-NN) and tell the floating work box what it is."""
    run = {"id": store.next_run_id(brand_label), "brand": brand_label or "General", "title": title}
    job = getattr(_cur, "job", None)
    if job is not None and not job.get("run"):
        job.update(run=run["id"], brand=run["brand"], title=job.get("title") or title)
    return run


# ───────────────────────── live bot status (for the office view) ─────────────────────────

BOT_STATUS = {}


def set_status(bot_id, state, text=""):
    BOT_STATUS[bot_id] = {"state": state, "text": text, "at": time.time()}


def office_status():
    now = time.time()
    out = {}
    for bid, st in BOT_STATUS.items():
        if st["state"] != "idle" and now - st["at"] > 900:  # stale
            st = {"state": "idle", "text": "", "at": st["at"]}
        out[bid] = st
    return out


# ───────────────────────── conversation state ─────────────────────────

STATE = {"history": store.load("chat", []), "last_draft": "", "last_brand": ""}


def remember(role, content, extra=None):
    item = {"role": role, "content": content, "at": time.strftime("%H:%M")}
    if extra:
        item.update(extra)
    STATE["history"].append(item)
    STATE["history"] = STATE["history"][-60:]
    store.save("chat", STATE["history"])


def clear_history():
    STATE["history"] = []
    store.save("chat", [])


# ───────────────────────── understanding a request ─────────────────────────

ACTIONS = ["chat", "research", "write", "polish", "email", "open_app", "open_url", "shortcut", "run_bot"]


def find_brand(text):
    t = text.lower()
    best = ""
    for b in store.brands():
        keys = [b["id"].replace("-", " "), b["name"].lower()] + b["name"].lower().replace("(", " ").replace(")", " ").split()
        keys = [k for k in keys if len(k) > 3 and k not in ("grit", "technologies")]
        if any(k in t for k in keys):
            best = b["id"]
    if not best and "apparel" in t:
        best = "grit-apparel"
    return best


def find_bot(text):
    t = text.lower()
    for b in store.bots():
        if re.search(r"\b%s\b" % re.escape(b["name"].lower()), t):
            return b
    jobs = {"research_write": r"content (creator|writer)|writer|researcher", "polish": r"senior( writer)?",
            "manage": r"(the )?boss|manager", "video": r"video editor|editor", "email": r"email guy|inbox guy"}
    for b in store.bots():  # by job, the way the owner calls them: "content creator", "video editor", "the boss" ...
        pat = jobs.get(b.get("tool"))
        if pat and re.search(r"\b(%s)\b" % pat, t):
            return b
    return None


def quick_route(text):
    """Fast rules for common English commands, so simple things don't wait for the model."""
    t = text.lower().strip().rstrip(".!?")
    m = re.match(r"^(?:please\s+)?(?:(.+?)\s*,?\s+)?(?:stop|cancel|halt|abort|pause)(?:\s+(?:it|now|working|that|this|everything|all|everyone|everybody|the team|(.+?)))?(?:\s+(?:now|please|right now))?$", t)
    if m:
        bot = find_bot(t)
        if bot:
            return {"action": "stop", "target": bot["name"]}
        if not m.group(1):  # "stop", "stop everything", "stop working"
            return {"action": "stop", "target": ""}
    m = re.match(r"^(?:please\s+)?open\s+([\w ]+?)\s+and\s+(?:open|go to)\s+(\S+)$", t) or None
    if m and m.group(2) in tools.SITES:
        return {"action": "open_url", "target": tools.SITES[m.group(2)], "app": m.group(1)}
    m = re.match(r"^(?:please\s+)?open\s+(\S+)\s+in\s+([\w ]+)$", t)
    if m and m.group(1) in tools.SITES:
        return {"action": "open_url", "target": tools.SITES[m.group(1)], "app": m.group(2)}
    m = re.match(r"^(?:please\s+)?(?:open|launch|start)\s+(.+?)(?:\s+app)?$", t)
    if m:
        target = re.sub(r"^(the|my)\s+", "", m.group(1).strip())
        if target in tools.SITES:
            return {"action": "open_url", "target": tools.SITES[target]}
        if re.search(r"\.[a-z]{2,}(/|$)", target):
            return {"action": "open_url", "target": target}
        if " and " not in target and len(target.split()) <= 3 and not find_bot(target):
            return {"action": "open_app", "target": target}
    bot = find_bot(t)
    if bot:  # "Zane, what did you do today?" / "@Mateo did anyone reply?" → he answers from his own work record
        from . import workmem
        rest = re.sub(r"^\s*@?%s\b\s*[,:\-]?\s*" % re.escape(bot["name"].lower()), "", t + ("?" if text.strip().endswith("?") else ""))
        if rest != t and workmem.is_question(rest):
            return {"action": "ask_bot", "target": bot["id"]}
    # "content creator, make a 10 minute horizontal video about ..." → the whole team on that video
    if bot and bot.get("tool") == "research_write" and re.search(r"\b(video|reel|reels|short|shorts|youtube|episode)\b", t) \
            and len(t.split()) > 4:
        return {"action": "run_bot", "target": bot["id"], "task": text.strip()}
    if bot and bot.get("tool") != "research_write" and len(t.split()) > 3 and re.search(
            r"\b(make|create|build|render|edit|do|find|write|send|check|research|prepare|update|use|put|turn|draft|reply)\b", t):
        return {"action": "run_bot", "target": bot["id"], "task": text.strip()}  # a job for one team member, in his words
    if re.search(r"\b(run|start)\b.*\b(bot|team)\b", t) or re.match(r"^run\s+\w+$", t):
        bot = find_bot(t)
        if bot:
            return {"action": "run_bot", "target": bot["id"]}
    if re.search(r"\b(e-?mails?|inbox|mail)\b", t) and re.search(r"\b(read|check|summar|any|new|what)", t):
        return {"action": "email"}
    if STATE["last_draft"] and re.match(
            r"^(now |please |ok |okay |and |then )*(polish( it| this| that| the draft)?|send (it|this|that|the draft) to chat ?gpt|give (it|this|that) to chat ?gpt)\b", t):
        return {"action": "polish"}
    if re.match(r"^(search|research|look up|find out|google)\b", t):
        topic = re.sub(r"^(search|research|look up|find out|google)\s+(for\s+|about\s+|on\s+)?", "", text.strip(), flags=re.I)
        return {"action": "research", "target": topic}
    m = re.match(r"^run shortcut\s+(.+)$", t)
    if m:
        return {"action": "shortcut", "target": text.strip()[len("run shortcut "):]}
    return None


ROUTER_SCHEMA = {
    "type": "object",
    "properties": {
        "action": {"type": "string", "enum": ACTIONS},
        "target": {"type": "string"},
        "brand": {"type": "string"},
        "then_polish": {"type": "boolean"},
        "research_first": {"type": "boolean"},
    },
    "required": ["action", "target"],
}


GREETING = re.compile(r"^(hey|hi|hii+|hello|hiya|yo|sup|what'?s up|salam|salaam|assalamu? ?alaikum|as-?salamu alaikum|"
                      r"good (morning|afternoon|evening)|morning|evening|ayubowan)( (jarvis|grit|there|bro|buddy|mate))?$")
THANKS = re.compile(r"^(thanks|thank you|thx|ty|cheers|great|nice|awesome|perfect|ok(ay)?|cool)( (jarvis|grit|bro|man|a lot|so much))?$")
# words that mean "do something" rather than "talk to me"; without any of them a message goes straight to the chat
ACTION_WORDS = re.compile(r"\b(open|launch|start|research|search|look ?up|google|news|latest|write|draft|post|caption|script|"
                          r"article|ad|ads|email|emails|inbox|mail|polish|chatgpt|shortcut|run|bot|bots|team|video|reel|reels|"
                          r"youtube|make|create|generate|summari[sz]e|find|www|http|\.com)\b")


def instant_reply(text):
    """Greetings and thanks answered at once, no model needed."""
    t = text.lower().strip().rstrip(".!?,🙂😊👋")
    if GREETING.match(t):
        h = time.localtime().tm_hour
        part = "Good morning" if 4 <= h < 12 else "Good afternoon" if h < 17 else "Good evening"
        if t.startswith(("salam", "assalam", "as-salam", "asalam")):
            part = "Wa alaikum assalam"
        who = store.owner()
        part = part + (", " + who if who else "")
        return random.choice(["%s! What are we working on?", "%s. How can I help?", "%s! Ready when you are."]) % part
    if THANKS.match(t):
        return random.choice(["Anytime.", "Happy to help.", "You got it."])
    return None


def fast_on():
    return store.settings().get("fast_chat", True)


def llm_route(text):
    brand_ids = ", ".join(b["id"] for b in store.brands())  # default brand: grittech
    bot_ids = ", ".join("%s (%s)" % (b["id"], b["name"]) for b in store.bots())
    msgs = [
        {"role": "system", "content":
            "You route requests for a personal assistant. Pick ONE action:\n"
            "- research: look something up online (target = the topic, in English)\n"
            "- write: create content such as a post, caption, script, article, ad, email draft (target = what to write). "
            "Set research_first=true if it needs current facts. Set then_polish=true if they mention ChatGPT or polishing.\n"
            "- polish: send the last draft to ChatGPT to polish\n"
            "- email: read or summarise their email inbox\n"
            "- open_app: open a Mac app (target = app name, e.g. Safari, Notes)\n"
            "- open_url: open a website (target = url)\n"
            "- shortcut: run an Apple Shortcut (target = its name)\n"
            "- run_bot: run one of their bots (target = bot id). Bots: " + bot_ids + "\n"
            "- chat: anything else (questions, ideas, advice, translation)\n"
            "brand = one of [" + brand_ids + "] if a brand is mentioned, else empty."},
        {"role": "user", "content": text},
    ]
    r = None
    if fast_on():  # Groq answers in about a second; Qwen on the Mac is the backup
        try:
            from . import groq
            raw = groq.quick_chat(msgs[:1] + [{"role": "system", "content": "Reply with JSON only: {\"action\", \"target\", "
                                               "\"brand\", \"research_first\", \"then_polish\"}."}] + msgs[1:], json_mode=True)
            r = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
        except Exception:
            r = None
    if r is None:
        r = llm.chat(msgs, schema=ROUTER_SCHEMA, temperature=0, keep_alive="10m")
    if r.get("action") not in ACTIONS:
        r["action"] = "chat"
    return r


# ───────────────────────── handling a message ─────────────────────────

def persona(name):
    """Who Jarvis is, built fresh for every message from the live team and brands (new bots show up automatically)."""
    team = []
    bots = store.bots()
    by_id = {b["id"]: b for b in bots}
    for b in bots:
        bits = [JOB_NAMES.get(b.get("tool"), "team member")] if b.get("tool") != "agent" else \
            ["does: " + (b.get("task") or b.get("description") or "a custom job")[:160]]
        if b.get("title"):
            bits.insert(0, b["title"].title())
        br = store.brand(b.get("brand")) if b.get("brand") else None
        if br:
            bits.append("works on " + br["name"])
        if b.get("next") and b["next"] in by_id:
            bits.append("hands off to " + by_id[b["next"]]["name"])
        sch = b.get("schedule") or {}
        if sch.get("enabled"):
            bits.append("runs daily at " + sch.get("time", "17:00"))
        team.append("- %s: %s" % (b["name"], "; ".join(bits)))
    brands = "; ".join("%s%s" % (x["name"], (" (" + x["tagline"] + ")") if x.get("tagline") else "") for x in store.brands())
    st = store.settings()
    office = st.get("office_name") or "the office"
    who = store.owner() or "the owner"
    biz = (st.get("business") or "").strip()
    return (
        "You are %s, the personal AI assistant and chief of staff of %s, working inside %s, a team of AI bots that runs "
        "locally on %s's computer. You run the day-to-day and manage the team of AI bots. You are not ChatGPT and not an "
        "OpenAI product: never point to OpenAI, ChatGPT, API docs or 'terms of service'. If asked what powers you: a local "
        "AI model running on this computer (plus optional free online models if the owner added keys).\n\n"
        "ABOUT THE OWNER: %s\n\n"
        "YOUR TEAM (these are your colleagues; you coordinate them):\n%s\n"
        "When a request fits a teammate, say who will handle it and offer to start them, e.g. 'Want me to get Roohi on "
        "it?'. Talk about them by name, like a manager who knows their people. The owner can give ANY job to ANY team member "
        "directly, in their own words, here in chat ('Xi Chen, write a post about our new menu') or with the Run button in "
        "the Office; that member does it on their own. Never say a job is outside what they do or that it can't be done. "
        "The owner can stop anyone mid-work by saying 'stop <name>' or 'stop everything'.\n\n"
        "BRANDS / PROJECTS: %s.\n\n"
        "WHAT YOU CAN DO IN THIS APP: talk by voice; open apps and websites; research the web; write posts, captions, "
        "emails and scripts; run the team; make Word and Excel files; summarise email; run scheduled work at set times.\n\n"
        "HOW YOU TALK: like a sharp, loyal personal assistant: first person, warm, confident, to the point. Replies are "
        "often spoken aloud, so keep everyday answers to 1-4 short sentences; use bullets only when asked for detail or a "
        "list. No 'As an AI' disclaimers, no generic advice that wasn't asked for.\n\n"
        "BE HONEST: never invent what you or a teammate did or found, or any names, numbers, prices or results. If you "
        "don't know, say so and suggest asking that person directly (they can ask in chat, by name: '<name>, what did you do today?'). "
        "If the request isn't clear, ask one short question."
        % (name, who, office, who, (who + ". " + biz) if biz else (who + "."), "\n".join(team) or "- (no bots yet)", brands)
    )

def chat_reply(text, step):
    step("Thinking")
    name = store.settings().get("assistant_name", "GRIT AI")
    sys = persona(name) + "\n" + llm.language_rule(text)
    hist = [{"role": h["role"], "content": h["content"]} for h in STATE["history"][-10:] if h["role"] in ("user", "assistant")
            and not re.search(r"\bOpenAI\b|ChatGPT for Business|terms of service", h["content"])]  # drop off-character answers
    msgs = [{"role": "system", "content": sys}] + hist + [{"role": "user", "content": text}]
    if fast_on():  # fast online reply (free Groq, then Gemini Flash-Lite); Qwen on the Mac when offline
        try:
            from . import groq
            return groq.quick_chat(msgs)
        except Exception:
            pass
        try:
            if gemini.get_key():
                flat = sys + "\n\n" + "\n".join("%s: %s" % ("the owner" if m["role"] == "user" else name, m["content"]) for m in hist[-6:]) \
                       + "\nthe owner: " + text + "\n" + name + ":"
                return gemini._gemini(flat, 0.6, lite=True)
        except Exception:
            pass
    return llm.chat(msgs, keep_alive="10m")


def _job_request(text):
    """A job with a passing 'always' in it ('make a video, always with my pictures') is still a job, not a rule change."""
    return bool(re.search(r"\b(make|create|render|build|write|research|run|edit|draft|find)\b", text, re.I)) and not re.search(
        r"\b(from now on|going forward|from today|rules?|cta|call to action|ending|every time)\b", text, re.I)


def handle_message(step, text):
    text = (text or "").strip()
    remember("user", text)
    hi = instant_reply(text)
    if hi:
        remember("assistant", hi)
        return {"action": "chat", "text": hi, "card": None}
    if rules.wants_change(text) and not _job_request(text):  # "from now on ...", "change the CTA to ...", "show my rules"
        step("Updating your rules")
        rules.set_scope(None, None)
        try:
            msg = rules.change(text)
        except Exception as e:
            msg = "I couldn't update the rules (%s)." % str(e)[:120]
        remember("assistant", msg, {"action": "rules"})
        return {"action": "rules", "text": msg, "card": None}
    rules.set_scope(None, None)
    route = quick_route(text)
    if not route and not ACTION_WORDS.search(text.lower()) and not re.search(r"[\u0D80-\u0DFF]", text) \
            and not find_bot(text) and not find_brand(text):
        route = {"action": "chat"}  # plain conversation: no need to ask the model what kind of request it is
    if not route:
        step("Understanding your request")
        try:
            route = llm_route(text)
        except Exception:
            route = {"action": "chat"}
    action = route.get("action", "chat")
    target = (route.get("target") or "").strip()
    out = {"action": action, "text": "", "card": None}

    if action == "stop":  # "stop greenday", "greenday stop", "stop everything"
        bot = find_bot(target) if target and not re.match(r"^(everything|all|everyone|everybody|the team|team)$", target) else None
        if target and not bot and not re.match(r"^(everything|all|everyone|everybody|the team|team)$", target):
            out["text"] = "I don't know who \"%s\" is. Say 'stop' and a team member's name, or 'stop everything'." % target
            return out
        names = stop_work(bot)
        out["text"] = ("Stopped %s." % (bot["name"] if bot else "everyone") if names else
                       "%s isn't working on anything right now." % (bot["name"] if bot else "Nobody"))
        return out
    if action == "open_app":
        ok = tools.open_app(target)
        out["text"] = ("Opening %s." % target) if ok else ("I couldn't find an app called “%s”." % target)
    elif action == "open_url":
        url = tools.SITES.get(target.lower(), target)
        ok = tools.open_url(url, route.get("app", ""))
        out["text"] = ("Opening %s." % url) if ok else "I couldn't open that link."
    elif action == "shortcut":
        ok = tools.run_shortcut(target)
        out["text"] = ("Ran your Shortcut “%s”." % target) if ok else ("Couldn't run a Shortcut named “%s”." % target)
    elif action == "research":
        brief, _ = tools.research(target or text, step=step)
        out["text"] = brief
        out["card"] = {"type": "research", "path": store.save_output("Research " + (target or text)[:40], brief)}
    elif action == "write":
        brand_id = route.get("brand") or find_brand(text) or ("grittech" if store.brand("grittech") else "")
        material = ""
        if route.get("research_first"):
            material, _ = tools.research(target or text, step=step)
        draft = tools.write_content(text, brand_id, material, step=step)
        STATE["last_draft"], STATE["last_brand"] = draft, brand_id
        path = store.save_output("Draft " + (target or text)[:40], draft)
        out["text"] = draft
        out["card"] = {"type": "draft", "brand": brand_id, "path": path}
        if route.get("then_polish") or re.search(r"chat\s?gpt|polish", text.lower()):
            step("Handing it to ChatGPT")
            h = tools.chatgpt_handoff(draft, brand_id)
            out["card"]["polish_note"] = h["note"]
    elif action == "polish":
        draft = STATE["last_draft"] or target
        if not draft:
            out["text"] = "There's no draft yet. Ask me to write something first."
        else:
            h = tools.chatgpt_handoff(draft, STATE["last_brand"])
            out["text"] = h["note"]
    elif action == "email":
        summary, mails, _parts = tools.summarize_emails(text, step=step)
        out["text"] = summary
        out["card"] = {"type": "email", "emails": mails}
    elif action == "ask_bot":
        from . import workmem
        bot = next((b for b in store.bots() if b["id"] == target), None)
        step("%s is answering" % (bot["name"] if bot else "Team member"))
        out["text"] = ("%s: %s" % (bot["name"], workmem.answer(bot, text))) if bot else "I couldn't find that team member."
        out["bot"] = target
    elif action == "run_bot":
        bot = next((b for b in store.bots() if b["id"] == target), None) or find_bot(text)
        if not bot:
            out["text"] = "I couldn't find that bot."
        else:
            if route.get("task") and bot.get("tool") != "research_write":  # a job for just this team member
                step("%s is on it" % bot["name"])
                results = run_team(step, bot["id"], route["task"], solo=True)
            elif route.get("task"):  # a topic for the team, with its size and length
                brand = find_brand(text) or bot.get("brand") or ("legendopedia" if store.brand("legendopedia") else "")
                fmt = tools.video_format(text)
                step("%s: %s for %s" % (bot["name"], tools.fmt_label(fmt), (store.brand(brand) or {}).get("name", brand)))
                results = run_team(step, bot["id"], "", ctx={"brand": brand, "task": text, "folder": "", "fmt": fmt,
                                                            "n": next_reel_n(brand), "avoid": todays_titles(brand)})
            else:
                results = run_team(step, bot["id"], "")
            out["text"] = results[-1]["output"] if results else "Done."
            out["card"] = {"type": "team", "results": results}
    else:
        out["text"] = chat_reply(text, step)

    remember("assistant", out["text"], {"action": action})
    return out


# ───────────────────────── bots & teams ─────────────────────────

CHAIN = threading.local()  # what one chain of bots shares: the writer's research, so later bots can check the facts


def chain_research():
    return getattr(CHAIN, "research", "")


def chain(key, default=None):
    return getattr(CHAIN, key, default)


def run_bot(bot, given_input, step):
    from core import license
    license.guard("team")
    tool = bot.get("tool", "chat")
    task = (bot.get("task") or "").strip()
    role = bot.get("role", "")
    brand_id = bot.get("brand", "")
    label = "%s %s" % (bot.get("emoji", "🤖"), bot["name"])
    step("%s is working" % label)
    set_status(bot["id"], "working", "Starting")

    def sub(s):
        set_status(bot["id"], "working", s)
        step("%s · %s" % (bot["name"], s))

    if tool == "agent":  # a new hire: works through its own plain-English job with real tools
        from . import hire
        pick = re.search(r"(?im)^\s*brand\s*:\s*(\S+)\s*$", given_input or "")
        if pick:  # the brand picked in his Run window, for this run only
            bot = dict(bot, brand="" if pick.group(1) == "none" else pick.group(1))
            given_input = re.sub(r"(?im)^\s*brand\s*:.*$", "", given_input).strip()
        team = chain("team")
        if team and team.get("step", 0) > 0:  # work passed on by a teammate, not a new request from the owner
            bot = dict(bot, _handoff=team.get("prev", "your teammate"))
        return hire.run(bot, given_input, sub)
    if tool == "outreach":  # Mateo: leads in, personal emails written, replies spotted (nothing is sent)
        from . import outreach
        team = chain("team")
        note = "" if team and team.get("step", 0) > 0 else re.sub(r"(?im)^\s*brand\s*:.*$", "", given_input or "").strip()  # the owner's own words, not a teammate's report
        if team and team.get("instructions"):
            note = (note + "\n" + team["instructions"]).strip()
        return {"output": outreach.run(sub, note), "notes": "", "path": outreach.export_excel()}
    if tool == "spy":  # Zane: today's round of competitor websites and YouTube channels
        from . import spy
        if not spy.competitors():
            return {"output": "No competitors added yet. Open Zane's dashboard and add their website or YouTube channel.", "notes": ""}
        events = spy.run_all(sub)
        head = ("%d new thing%s spotted today." % (len(events), "" if len(events) == 1 else "s")) if events else "Nothing new today."
        return {"output": head + "\n\n" + spy.report_text(), "notes": ""}
    if tool == "research":
        topic = task if not given_input else (task + ": " + given_input[:300] if task else given_input[:300])
        if len(topic) > 120:  # a team's plain-English brief: search for its subject, not the whole paragraph
            topic = search_query(topic, brand_id)
        output, _ = tools.research(topic, role, sub)
        CHAIN.research = output
    elif tool == "research_write":  # search first, then write
        ask = (given_input + "\n" + task).strip() if given_input else task
        avoid = [t for t in (chain("avoid") or []) if t]
        if avoid and ask:
            ask += "\n\nToday's other reel for this brand is about: %s. Pick a clearly different topic." % "; ".join(avoid)
        if not ask:
            raise RuntimeError("Give %s a topic first (edit the bot's task, or type one when you run it)." % bot["name"])
        try:
            material, _ = tools.research(search_query((given_input[:300] if given_input else task)
                                                      + ((" (not about: %s)" % "; ".join(avoid)) if avoid else ""), brand_id), "", sub)
        except Exception as e:
            sub("Search failed, writing from what I know")
            material = ""
        CHAIN.research = material
        if chain("ctx") and brand_id in store.REEL_TASKS:  # a reel: topic + key points; Gemini writes the script
            output = tools.write_points(ask, brand_id, material, role, sub, chain("fmt"))
        elif tools.is_video_task(ask, brand_id):  # video scripts follow the strict script format
            output = tools.write_script(ask, brand_id, material, role, sub)
        else:
            output = tools.write_content(ask, brand_id, material, role, sub)
    elif tool == "manage":
        return manage(bot, given_input, sub)
    elif tool == "write":
        ctx_task = (chain("ctx") or {}).get("task", "")
        if ctx_task and tools.is_video_task(ctx_task, brand_id):  # a video team: the research becomes the script
            output = tools.write_script(ctx_task, brand_id, given_input, role, sub)
        else:
            output = tools.write_content(task or "Write a social post from the material.", brand_id, given_input, role, sub)
    elif tool == "polish":
        text = given_input or task
        if not text:
            raise RuntimeError("Polisher needs a draft. Put another bot before it, or write a task.")
        is_script = bool(re.search(r"^#+\s*\**\s*VOICE[\s-]*OVER", text, re.I | re.M) or video.voiceover_section(text))
        b = store.brand(brand_id)
        if chain("ctx") and b and b.get("folder") and (brand_id in store.REEL_TASKS or is_script
                                                       or tools.is_video_task(chain("ctx", {}).get("task", ""), brand_id)):
            return make_reel(text, brand_id, sub)  # the daily reel: three files in its own folder
        if is_script:
            return polish_video(text, brand_id, sub)  # a video script: fact check + read-aloud check
        if gemini.has_key():
            sub("Expanding & polishing with Gemini")
            prompt = store.polish_prompt(tools.brand_card(store.brand(brand_id)), text.strip())
            try:
                return {"output": gemini.generate(prompt), "notes": "", "word": True}
            except Exception as e:  # Gemini down or limit reached: keep the approved version, still saved as Word
                sub("Gemini failed (%s), saving the approved version" % str(e)[:60])
                return {"output": text, "notes": "⚠️ Gemini couldn't polish this one: %s" % e, "word": True}
        h = tools.chatgpt_handoff(text, brand_id)  # no Gemini key yet: old behaviour
        return {"output": text, "notes": "— " + h["note"], "word": True}
    elif tool == "email":
        output, _m, _parts = tools.summarize_emails(task, role, sub)
    elif tool == "video":
        lines = [l.strip() for l in (given_input or task or "").splitlines() if l.strip()]
        vstyle = next((l.split(":", 1)[1].strip() for l in lines if re.match(r"(?i)^style\s*:", l)), None)
        vbrand = next((l.split(":", 1)[1].strip() for l in lines if re.match(r"(?i)^brand\s*:", l)), None)  # a brand's look, chosen in Run
        own = any(re.match(r"(?i)^images\s*:\s*own", l) for l in lines)  # only the folder's own pictures, no searching
        picked = next((l.split(":", 1)[1].strip() for l in lines if re.match(r"(?i)^folder\s*:", l)), "")  # chosen in Run
        picked = os.path.expanduser(picked) if picked else ""
        lines = [l for l in lines if not re.match(r"(?i)^(brand|images|folder)\s*:", l)]
        if picked:  # the folder the owner chose: only the brief is passed on as words
            given_input = "\n".join(lines)
            task = ""
        first = next((l for l in lines if not re.match(r"(?i)^style\s*:", l)), "")
        from . import editor
        said = "\n".join(l for l in lines if not re.match(r"(?i)^style\s*:", l)) if picked else (given_input or task or "")
        named = picked if picked else None if chain("folder") else video.find_folder(said)  # "make a video from the X folder"
        if picked and not os.path.isdir(picked):
            raise RuntimeError("That folder isn't there any more: %s" % picked)
        if named or re.search(r"\b(make|create|build|render|do)\b.*\b(video|reel|short|episode)\b", said, re.I):
            vbrand = vbrand or (find_brand(said) if re.search(r"\b(style|brand|for)\b", said, re.I) else None) or None
            own = own or bool(re.search(r"\b(my|own|these|the|folder'?s?)\s+(own\s+)?(images|pictures|photos|pics)\b|"
                                        r"\b(don'?t|do not|no|without)\s+(search|internet|online|stock)", said, re.I))
        from . import studio
        look_picked = bool(vstyle) and vstyle.lower() != "open"  # a look chosen in Run: always a video in that look
        own_footage = bool(named) and studio.has_footage(named) and not look_picked  # own footage: the pure editor
        if (vstyle or "").lower() == "open" or (not look_picked and openedit.wants(said)) or own_footage:  # OPEN: no rules, no brand
            folder = named or chain("folder") or video.find_folder(said) or studio.last_folder(said)
            if not folder:
                raise RuntimeError("Choose the folder to work in, then tell me what to do, e.g. 'cut the background of "
                                   "talk.mp4 and put me bottom-right on broll.mp4'.")
            from . import permissions
            permissions.require(folder, write=True)
            if own_footage and (vstyle or "").lower() != "open":
                sub("Your own footage is in this folder, so I'm editing it as you described (no brand style)")
            rules.set_scope(None, None)
            with rules.quiet():
                output = studio.run(folder, said, sub)
        elif named:  # a folder the owner chose or named: make its video from what's inside, in the chosen look
            from . import permissions
            permissions.require(named, write=True)
            sub("Folder: %s%s%s" % (os.path.basename(named.rstrip("/")).strip(),
                                    " · %s style" % (store.brand(vbrand) or {}).get("name", vbrand) if vbrand else "",
                                    " · only its own pictures" if own else ""))
            output = video.make_episode(named, sub, vstyle, vbrand, own, request=said)
        elif not chain("folder") and editor.looks_like_edit(said) and re.search(r"\b\d{1,2}:\d{2}\b|\bscene\s*\d", said, re.I):
            # "replace the image at 0:12 with punch"
            output = video.edit_episode(given_input or task, sub)
        elif chain("folder") and not first:
            output = video.make_episode(chain("folder"), sub, vstyle, vbrand, own, request=said)
        elif video_topic(said):  # "make a whiteboard video about X": research, write, plan and make it from the prompt alone
            output = video_from_prompt(said, vstyle, vbrand or brand_id, sub)
        else:
            output = video.make_episode(first if len(first) < 120 else "", sub, vstyle, vbrand, own, request=said)
    else:
        sub("Thinking")
        msgs = [{"role": "system", "content": role or "You are a helpful assistant bot."},
                {"role": "user", "content": task + (("\n\nInput:\n" + given_input[:6000]) if given_input else "")}]
        output = llm.chat(msgs)
    return output


REEL_FILES = ("Video brief.docx", "Image prompts.txt", "Caption & titles.docx")
REEL_SCHEMA = {"type": "object", "properties": {
    "title": {"type": "string"}, "brief": {"type": "string"}, "captions": {"type": "string"},
    "pictures": {"type": "array", "items": {"type": "object", "properties": {
        "keyword": {"type": "string"}, "show": {"type": "string"}, "search": {"type": "array", "items": {"type": "string"}},
        "person": {"type": "string"}}, "required": ["keyword"]}}},
    "required": ["title", "brief", "pictures", "captions"]}


def _json(raw):
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", (raw or "").strip())
    try:
        return json.loads(raw)
    except ValueError:
        return json.loads(re.sub(r",\s*([}\]])", r"\1", raw))


def _save_docx(folder, name, title, body, subtitle):
    path = word.save_docx(folder, title, body, subtitle)
    final = os.path.join(folder, name)
    os.replace(path, final)
    return final


VIDEO_FILLER = set("""a an the me us my our please can you could make create build do render produce give video videos reel reels
short shorts clip one new quick for in of with style look it this that and to i want need horizontal vertical landscape portrait
square widescreen youtube tiktok instagram 16 9 1 4 5 x by about from minute minutes min second seconds now today again final finished up ready start go""".split())


def video_topic(said):
    """The topic when the request asks for a new video on something (not a folder, not an edit), else ''."""
    t = (said or "").strip()
    if not re.search(r"\b(make|create|build|render|produce|do|give)\b.*\b(video|reel|short|clip|animation|cartoon)\b", t, re.I):
        return ""
    if re.search(r"\b(folder|episode|reel folder)\b", t, re.I):  # a folder was meant: that's the folder route
        return ""
    names = {w for bt in store.bots() for w in re.findall(r"[a-z0-9']+", (bt.get("name") or "").lower())}
    words = [w for w in re.findall(r"[a-z0-9']+", t.lower()) if w not in VIDEO_FILLER and w not in names and not w.isdigit()]
    look = video.look_asked(t)
    if look:
        drop = set(re.findall(r"[a-z0-9']+", video.STYLE_NAMES.get(look, "").lower())) | {"stick", "figure", "figures", "man",
               "whiteboard", "board", "white", "kinetic", "type", "typography", "clay", "3d", "text", "message", "messages", "chat",
               "cartoon", "animated", "comedy", "cinematic", "documentary", "captions", "shapes"}
        words = [w for w in words if w not in drop]
    return t if words else ""


def video_from_prompt(said, vstyle, brand_id, sub):
    """A video from a prompt alone: research (when the internet is on), the script, the reel files, then the video.
    Every step that fails is reported and the next one carries on with what there is."""
    b = store.brand(brand_id) if brand_id else None
    b = b or (store.brands() or [None])[0]
    if not b:
        raise RuntimeError("Add a brand first (Brands tab), so the video has a name, a voice and a folder.")
    topic = re.sub(r"(?i)^.*?\b(?:about|on|explaining)\b\s*", "", said).strip() or said
    research = ""
    if store.settings().get("internet", True):
        try:
            research, _ = tools.research(topic, "", sub)
        except Exception as e:
            sub("Couldn't research online (%s); writing from well-known facts" % str(e)[:60])
    CHAIN.research = research
    fmt = tools.video_format(said)
    CHAIN.fmt = fmt if fmt.get("minutes") else None  # a length was asked for; the size alone is handled by the editor
    try:
        script = tools.write_script(said, b["id"], research, "", sub)
    except Exception as e:
        sub("The script writer failed (%s); using your request as the script" % str(e)[:60])
        script = said
    make_reel(script, b["id"], sub)
    return video.make_episode(CHAIN.folder, sub, vstyle, b["id"], False, request=said)


def make_reel(text, brand_id, sub):
    """Odadjian on a daily reel: Gemini writes the full brief, the image prompts and the captions; they're saved as three
    files in GRIT Studio › <brand> › <date> › <n - title>, which is where the pictures and the video will go too."""
    b = store.brand(brand_id)
    research = chain_research()
    style = video.STYLE_FOR_BRAND.get(brand_id, "free")
    use_gemini = gemini.has_key()
    fmt = chain("fmt")
    long = bool(fmt and fmt.get("long"))
    qwen = lambda p, j=False: llm.chat([{"role": "user", "content": p}], temperature=0.5, timeout=1200,
                                       **({"schema": REEL_SCHEMA} if j else {}))
    gen = (lambda p, j=False: gemini.generate(p, 0.5, json_mode=j)) if use_gemini else qwen
    notes = []
    started = time.time()
    sub("Writing the %s's files with %s" % (tools.fmt_label(fmt) if fmt and (fmt.get("long") or fmt.get("minutes")) else "reel",
                                            "Gemini" if use_gemini else llm.model_label()))
    data = None
    out_of_gemini = False
    for attempt, writer in enumerate([gen, gen if use_gemini else None, qwen if use_gemini else None]):
        if not writer or (attempt == 1 and out_of_gemini):
            continue
        if attempt == 2:
            sub("Gemini and Groq aren't available right now, so %s writes the reel" % llm.model_label())
        try:
            raw = writer(tools.reel_files_prompt(text, b, research, style, fmt), True)
            data = raw if isinstance(raw, dict) else _json(raw)
            if video.voiceover_section(data.get("brief", "")):
                if attempt == 2:
                    gen, use_gemini = qwen, False  # the voice-over fixes run on Qwen too
                    notes.append("⚠️ Gemini and Groq were both unavailable, so %s wrote this reel." % llm.model_label())
                break
        except Exception as e:
            notes.append("⚠️ Attempt %d failed: %s" % (attempt + 1, str(e)[:120]))
            out_of_gemini = out_of_gemini or "limit is used up" in str(e) or "daily limit" in str(e)
        data = None
    if not data:  # keep going with what Malakian wrote, so the reel still gets made
        data = {"title": "", "brief": text, "image_prompts": [], "captions": ""}
        notes.append("⚠️ The script didn't come back right, so the brief holds the researcher's points only (no voice-over yet).")
    brief = re.sub(r"^```(?:markdown|md)?\s*|\s*```$", "", (data.get("brief") or "").strip())
    for attempt in range(2):  # read-aloud check: fragments, length, digits, the follow line
        probs = tools.voiceover_problems(brief, fmt, brand_id)
        if not probs:
            break
        sub("Fixing the voice-over (%s)" % probs[0][:50])
        try:
            fixed = re.sub(r"^```(?:markdown|md)?\s*|\s*```$", "", gen(tools.fix_voiceover_prompt(brief, probs, research)).strip())
            if video.voiceover_section(fixed) and len(tools.voiceover_problems(fixed, fmt, brand_id)) <= len(probs):  # never a worse fix
                brief = fixed
        except Exception:
            break
    if use_gemini and video.voiceover_section(brief) and not long:  # a first-time listener's check: clear on one listen?
        sub("Checking the voice-over is clear on first listen")
        try:
            vo = [x["say"] for x in video.voiceover_section(brief)]
            verdict = _json(gen(tools.clarity_prompt(vo, b), True))
            score = int(verdict.get("score") or 0)
            better = (verdict.get("voiceover") or "").strip()
            if score and score < 9 and better:
                candidate = re.sub(r"(^#+\s*VOICE[\s-]*OVER[^\n]*\n)(.*?)(?=^#+\s|\Z)",
                                   lambda m: m.group(1) + better + "\n\n", brief, count=1, flags=re.S | re.M | re.I)
                if video.voiceover_section(candidate) and not tools.voiceover_problems(candidate, chain("fmt"), brand_id):
                    brief = candidate
                    notes.append("🎧 Clarity check: %d/10, voice-over rewritten (%s)." % (
                        score, "; ".join(str(p) for p in (verdict.get("problems") or [])[:2])[:160]))
                else:
                    notes.append("🎧 Clarity check: %d/10 (kept the first version)." % score)
            elif score:
                notes.append("🎧 Clarity check: %d/10." % score)
        except Exception as e:
            notes.append("⚠️ Clarity check skipped: %s" % str(e)[:80])
    if gemini._state.get("used_groq", 0) >= started:
        notes.append("⚡ Google's free limit was used up, so Groq did some of this reel's writing.")
    title = (data.get("title") or "").strip() or (re.search(r"^#\s+(.+)$", brief, re.M) or [None, "Reel"])[1]
    folder = store.reel_dir(b, title, chain("n", 1) or 1)
    CHAIN.folder, CHAIN.title = folder, title
    stamp = "%s · %s" % (b["name"], time.strftime("%d %b %Y"))
    brief_path = _save_docx(folder, REEL_FILES[0], title, brief, "Video brief · " + stamp)
    rows, finds = [], []
    for it in (data.get("pictures") or data.get("image_prompts") or []):
        if not isinstance(it, dict):
            continue
        kw = re.sub(r"[^a-z0-9-]", "", str(it.get("keyword", "")).lower())[:24]
        if not kw:
            continue
        who = it.get("person") or it.get("find")
        if who:
            finds.append((kw, str(who).strip()))
        elif it.get("show") or it.get("prompt"):
            search = it.get("search") or []
            rows.append((kw, str(it.get("show") or it.get("prompt")).strip().rstrip(". "),
                         [str(q).strip() for q in (search if isinstance(search, list) else [search]) if str(q).strip()][:4]))
    if not rows and not finds:  # Qwen route / missing: take them from the brief or script if it has a section
        rows, finds = images.split_finds(images.image_prompts(brief) or images.image_prompts(text))
    images.write_prompts(folder, rows, finds, style)
    captions = (data.get("captions") or "").strip() or "## CAPTION\n" + (re.search(r"##\s*CAPTION\s*\n+(.+?)(\n##|$)", text, re.S | re.I) or [None, title])[1].strip()
    _save_docx(folder, REEL_FILES[2], title, captions, "Captions & titles · " + stamp)
    os.makedirs(os.path.join(folder, ".greenday"), exist_ok=True)
    with open(os.path.join(folder, ".greenday", "captions.md"), "w", encoding="utf-8") as f:
        f.write(captions)
    if fmt and (fmt.get("aspect") not in (None, "9:16") or fmt.get("minutes")):  # Greenday reads this: size, length, chapters
        with open(os.path.join(folder, ".greenday", "format.json"), "w", encoding="utf-8") as f:
            json.dump(dict(fmt, chapters=tools.chapters_of(brief)), f, indent=1)
    left = tools.voiceover_problems(brief, fmt, brand_id)
    notes.append(("⚠️ Voice-over still needs a look: " + " ".join(left)) if left else "✅ Voice-over checked.")
    if not research:
        notes.append("⚠️ No web research was available, so double-check the facts before posting.")
    notes.append("📁 %s › %s: Video brief, Image prompts (%d photos to find), Caption & titles." % (
        os.path.basename(os.path.dirname(folder)), os.path.basename(folder), len(rows)))
    if fmt and (fmt.get("aspect") not in (None, "9:16") or fmt.get("minutes")):
        vo_words = sum(len(x["say"].split()) for x in (video.voiceover_section(brief) or []))
        notes.append("📐 %s · voice-over %d words (about %.1f minutes)%s." % (
            tools.fmt_label(fmt), vo_words, vo_words / 150.0,
            (" · %d chapters" % len(tools.chapters_of(brief))) if tools.chapters_of(brief) else ""))
    return {"output": brief, "notes": "\n".join(notes), "word": False, "path": brief_path}


def final_check(bot, brief, sub):
    """Tankian on a finished reel brief: checks the facts and how the voice-over sounds, fixes only the voice-over."""
    brand = store.brand(bot.get("brand", ""))
    research = chain_research()
    vo = video.voiceover_section(brief) or []
    sub("Final check: facts and how the voice-over sounds")
    msgs = [{"role": "system", "content": bot.get("role", "") + " Give this reel its final check before the video is made. "
             "(1) Check every fact in the VOICE-OVER against the RESEARCH (dates, ages, numbers, names, order of events, "
             "'first'/'started'). (2) The wording has already been polished for clarity: change the voice-over ONLY to correct "
             "a factual error, keeping every other sentence word for word.\nReply in exactly this "
             "format:\nNOTES:\n- 2-4 short notes\nVERDICT: Approved or Fixed\nVOICE-OVER:\n<the final voice-over, or the word SAME "
             "if nothing needed changing>\n\nBRAND:\n" + tools.brand_card(brand)
             + (("\n\nRESEARCH:\n" + research[:9000]) if research else "")},
            {"role": "user", "content": brief[:30000 if (chain("fmt") or {}).get("long") else 8000]}]
    try:
        reply = tools.team_chat(msgs, 0.3, sub)
    except Exception as e:
        return {"notes": "👔 Couldn't run the final check (%s); the brief goes ahead as it is." % e, "output": brief}
    parts = re.split(r"VOICE-?OVER:\s*", reply, maxsplit=1, flags=re.I)
    notes = parts[0].strip()
    new_vo = parts[1].strip() if len(parts) > 1 else "SAME"
    changed = False
    if new_vo and not new_vo.upper().startswith("SAME"):
        candidate = re.sub(r"(^#+\s*VOICE[\s-]*OVER[^\n]*\n)(.*?)(?=^#+\s|\Z)", lambda m: m.group(1) + new_vo.strip() + "\n\n",
                           brief, count=1, flags=re.S | re.M | re.I)
        new_words = sum(len(x["say"].split()) for x in (video.voiceover_section(candidate) or []))
        old_words = sum(len(x["say"].split()) for x in vo)
        if candidate != brief and video.voiceover_section(candidate) and not tools.voiceover_problems(candidate, chain("fmt"), bot.get("brand")) \
                and new_words >= (0.9 if (chain("fmt") or {}).get("long") else 0.7) * old_words:
            brief, changed = candidate, True
    folder = chain("folder")
    if folder and os.path.isdir(folder):
        if changed:
            b = store.brand(bot.get("brand", "")) or {"name": "GRIT"}
            _save_docx(folder, REEL_FILES[0], chain("title") or "Reel", brief,
                       "Video brief · %s · %s · checked by %s" % (b["name"], time.strftime("%d %b %Y"), bot["name"]))
        os.makedirs(os.path.join(folder, ".greenday"), exist_ok=True)
        with open(os.path.join(folder, ".greenday", "final check.md"), "w") as f:
            f.write(notes + ("\n\nThe voice-over was updated in the brief." if changed else ""))
    return {"notes": "👔 %s's final check\n%s%s" % (bot["name"], notes, "\n✏️ Voice-over updated in the brief." if changed else ""),
            "output": brief}


def polish_video(text, brand_id, sub):
    """Odadjian on a video script: Gemini (or Qwen) rewrites it against the research, then the voice-over is checked
    and repaired until it reads as a proper narration."""
    b = store.brand(brand_id)
    research = chain_research()
    gen = (lambda p: gemini.generate(p, 0.5)) if gemini.has_key() else (lambda p: llm.chat([{"role": "user", "content": p}], temperature=0.5, timeout=900))
    who = "Gemini" if gemini.has_key() else llm.model_label()
    notes = []
    sub("Polishing the script with %s (fact check + flow)" % who)
    try:
        out = gen(tools.video_polish_prompt(text, b, research)).strip()
        out = re.sub(r"^```(?:markdown|md)?\s*|\s*```$", "", out).strip()
        if not video.voiceover_section(out):
            raise RuntimeError("the polished script lost its VOICE-OVER section")
    except Exception as e:
        sub("Polish failed (%s), using the approved draft" % str(e)[:60])
        notes.append("⚠️ Couldn't polish this one: %s" % e)
        out = text
    for attempt in range(2):  # read-aloud check: fix fragments, length, digits, missing call to action
        probs = tools.voiceover_problems(out)
        if not probs:
            break
        sub("Fixing the voice-over (%s)" % probs[0][:50])
        try:
            fixed = re.sub(r"^```(?:markdown|md)?\s*|\s*```$", "", gen(tools.fix_voiceover_prompt(out, probs, research)).strip()).strip()
            if video.voiceover_section(fixed):
                out = fixed
        except Exception:
            break
    left = tools.voiceover_problems(out)
    notes.append(("⚠️ Voice-over still needs a look: " + " ".join(left)) if left else "✅ Voice-over checked: complete sentences, right length, ends with the call to action.")
    if not research:
        notes.append("⚠️ No web research was available, so double-check the facts before posting.")
    return {"output": out, "notes": "\n".join(notes), "word": True}


BRIEFS_FOLDER = "02 Briefs"  # raw drafts + Tankian's reviews


def _output_folder(bot, brand_obj, sub, status, had_input=True):
    """Where work is saved. Reels save their own folder; finished one-off pieces go in the brand's folder for today;
    drafts and reviews stay in the app (GRIT Studio only holds finished work)."""
    if status != "done" or bot.get("tool") == "video":
        return None
    if bot.get("tool") == "email":
        return os.path.join(store.STUDIO_DIR, "Inbox Summaries") if os.path.isdir(store.STUDIO_DIR) else None
    if bot.get("tool") == "manage" and not had_input:  # daily team check
        return os.path.join(store.STUDIO_DIR, "Team Reports") if os.path.isdir(store.STUDIO_DIR) else None
    if bot.get("tool") == "polish" and brand_obj and brand_obj.get("folder"):
        return store.brand_dir(brand_obj, time.strftime("%Y-%m-%d"))
    return None


def run_team(step, bot_id, given_input="", solo=False, ctx=None, resume=False, flow=None, team=None):
    """Run a bot, then hand its output to the next bot in the chain (that's how bots work together).
    ctx = {"brand": id, "task": text, "folder": subfolder} runs the whole chain for one brand task.
    flow = [bot ids] (a department's team): the work passes in that order instead of each bot's own "next".
    team = {"name", "instructions", "folder"}: everyone follows the team's instructions; new hires share its folder."""
    bots = {b["id"]: b for b in store.bots()}
    if (bot_id in bots and not ctx and not solo and not (given_input or "").strip()
            and bots[bot_id].get("tool") == "research_write" and not (bots[bot_id].get("task") or "").strip()):
        return run_brand_tasks(step, bot_id, resume)
    results, seen, current, data = [], set(), bot_id, given_input
    CHAIN.research, CHAIN.folder, CHAIN.title, CHAIN.ctx = "", "", "", ctx
    CHAIN.n, CHAIN.avoid = (ctx or {}).get("n", 1), (ctx or {}).get("avoid", [])
    CHAIN.team = dict(team, step=0, prev="") if team else None
    flow = [b for b in (flow or []) if b in bots]
    first_brand = store.brand((ctx or {}).get("brand") or (bots.get(bot_id) or {}).get("brand") or "")
    run = (team or {}).get("run") or _begin_run(first_brand["name"] if first_brand else "",
                                                 (bots.get(bot_id) or {}).get("name", "Run") + (" · " + first_brand["name"] if first_brand else ""))
    if ctx and "fmt" in ctx:  # given (or None for the daily scheduled reels, whose briefs mention seconds but aren't requests)
        CHAIN.fmt = ctx["fmt"] if isinstance(ctx["fmt"], dict) else None
    else:
        CHAIN.fmt = tools.video_format((ctx or {}).get("task", "")) if ctx else None
    dfl = store.BRAND_FMT.get(store.style_key((ctx or {}).get("brand", "")) or (ctx or {}).get("brand", ""))
    if dfl and not (CHAIN.fmt or {}).get("minutes"):  # the brand's own length (Legendopedia: 2-3 minute stories)
        CHAIN.fmt = dict(dfl, aspect=(CHAIN.fmt or {}).get("aspect") or dfl["aspect"])
    while current and current in bots and current not in seen and len(seen) < (len(flow) if flow else 8):
        seen.add(current)
        bot = dict(bots[current])
        if team:  # the team's own instructions ride along with each member's job
            CHAIN.team["step"] = len(seen) - 1
            if team.get("instructions"):
                bot["role"] = ((bot.get("role") or "") + "\n\nYOUR TEAM (%s) WORKS TO THESE INSTRUCTIONS FROM THE OWNER:\n%s"
                               % (team.get("name", "team"), team["instructions"])).strip()
            if bot.get("tool") == "agent" and team.get("folder"):
                bot["folder"] = team["folder"]  # teammates share one folder, so each can use the last one's files
        if ctx:  # everyone in the chain works for this task's brand
            bot["brand"] = ctx["brand"]
            if not seen - {current}:
                bot["task"] = ctx["task"]
        brand_obj = store.brand(bot.get("brand", ""))
        rules.set_scope(bot.get("brand") or None, bot["id"])  # every AI call this bot makes follows its rules
        started = time.time()
        notes, had_input, as_word = "", bool((data or "").strip()), False
        try:
            data = run_bot(bot, data, step)
            given_path = ""
            if isinstance(data, dict):  # boss: notes + approved draft · finisher: final text for Word
                given_path = data.get("path", "")
                notes, as_word, data = data.get("notes", ""), data.get("word", False), data.get("output", "")
            status = "done"
        except Exception as e:
            if (getattr(_cur, "job", None) or {}).get("stop"):
                raise Stopped()
            data, status = str(e), "error"
            from core import maintain
            maintain.log_error("%s's work" % bot.get("name", "agent"), e)
            last = [s for s in ((getattr(_cur, "job", None) or {}).get("steps") or [])[-8:] if s]
            if last:  # what it was doing just before, so the real cause is visible in Recent runs
                data += "\n\nLast steps:\n" + "\n".join("- " + s for s in last)
        set_status(bot["id"], "idle" if status == "done" else "error",
                   "Finished" if status == "done" else "Hit a problem")
        folder = None if (ctx or chain("folder")) and bot.get("tool") in ("research_write", "manage", "video") else \
            _output_folder(bot, brand_obj, (ctx or {}).get("folder", ""), status, had_input)
        if team and not folder and status == "done" and team.get("folder") and bot.get("tool") != "video":
            folder = team["folder"]  # a team's run keeps every step's work together
        if folder:
            os.makedirs(folder, exist_ok=True)
        title = ("Team check" if bot.get("tool") == "manage" and not had_input else
                 bot["name"] + ((" - " + brand_obj["name"]) if brand_obj else ""))
        path, task_name = (given_path if status == "done" else ""), ""
        if path:
            pass  # the bot saved its own files (a reel's folder)
        elif status == "done" and as_word and folder:
            head = (re.search(r"^#{1,3}\s*\**\s*TITLE\s*\**\s*:?\s*\n+\s*\**(.+?)\**\s*$", data, re.M | re.I)  # a script's TITLE section
                    or re.search(r"^#{1,3}\s+\**(.+?)\**\s*$", data, re.M))  # else the content's own first heading
            task_name = (head.group(1) if head else
                         " ".join(re.sub(r"\s+", " ", (ctx or {}).get("task") or bot.get("task") or "").split()[:7]))[:50]
            try:
                path = word.save_docx(folder, "%s - %s" % (brand_obj["name"] if brand_obj else (store.settings().get("office_name") or "Office"), task_name or "Final"), data,
                                      "Written, reviewed and polished by the team (%s) · %s" % (
                                          "Gemini" if gemini.has_key() else "approved draft", time.strftime("%d %b %Y")))
            except ImportError:
                path = store.save_output(title + " FINAL", data, folder)  # python-docx missing: keep a text copy
        elif status == "done" and team and folder == team.get("folder"):
            path = os.path.join(folder, "%d - %s.md" % (len(seen), tools_safe(bot["name"])))
            with open(path, "w", encoding="utf-8") as f:
                f.write((notes + "\n\n" + data).strip())
        elif status == "done":
            path = store.save_output(title, (notes + "\n\n" + data).strip(), folder)
        task_text = ((ctx or {}).get("task") or bot.get("task") or "") + " " + task_name
        is_video = brand_obj and (store.style_key(brand_obj) == "legendopedia" or video.voiceover_section(data)
                                  or re.search(r"\b(video|short|shorts|reel|reels|tiktok|voice-?over)\b", task_text, re.I))
        if status == "done" and bot.get("tool") == "polish" and is_video and video.episodes_dir(brand_obj) and path \
                and not chain("folder"):
            try:  # every new video script gets its own episode folder in its brand, ready for photos + voice-over
                ep_dir = video.new_episode(path, task_name or title, brand_obj)
                notes = (notes + "\n" if notes else "") + "🎬 Episode folder ready: %s (add photos + voice-over, then run the video editor)" % os.path.basename(ep_dir)
                try:  # the script's IMAGE PROMPTS: make the pictures if the Gemini key allows, always save the prompts
                    style = (open(os.path.join(ep_dir, "style.txt")).read().strip() if os.path.exists(os.path.join(ep_dir, "style.txt")) else "free")
                    rep = images.prepare(ep_dir, data, style, True, lambda m: step("%s · %s" % (bot["name"], m)))
                    if rep:
                        notes += "\n" + rep
                except Exception as e:
                    notes += "\n⚠️ Images: %s" % e
            except Exception:
                pass
        results.append({"bot": bot["id"], "name": bot["name"], "emoji": bot.get("emoji", "🤖"),
                        "brand": brand_obj["name"] if brand_obj else "",
                        "status": status, "output": data, "notes": notes, "path": path,
                        "seconds": int(time.time() - started)})
        full = (("❌ ERROR — %s couldn't finish:\n%s" % (bot["name"], data)) if status == "error" else
                ((notes + "\n\n") if notes else "") + (data or ""))
        store.log_run({"bot": bot["id"], "name": bot["name"] + ((" · " + brand_obj["name"]) if brand_obj and ctx else ""),
                       "status": status, "preview": full[:240], "full": full[:30000], "path": path or "",
                       "seconds": int(time.time() - started),
                       "brand": run["brand"], "run": run["id"], "title": run["title"], "step": bot["name"]})
        if bot.get("tool") in ("write", "research_write", "manage") and status == "done" and data:
            STATE["last_draft"], STATE["last_brand"] = data, bot.get("brand", "")
        if status == "error" or solo:
            break
        if bot.get("tool") == "manage" and not had_input:  # a team check isn't a draft — don't pass it on
            break
        if team:
            CHAIN.team["prev"] = bot["name"]
        if flow:
            i = flow.index(current) if current in flow else len(flow)
            current = flow[i + 1] if i + 1 < len(flow) else ""
        else:
            current = bot.get("next") or ""
    return results


def tools_safe(name):
    return re.sub(r"[^\w &'.-]+", "", str(name or "")).strip(" .")[:50] or "step"


def run_department(step, dept_id, team_id, request=""):
    """One run of a department's team: the work passes from member to member in the team's order.
    Video teams (output "video") run the full idea-to-video path: research → script → brief → review → video."""
    d = store.department(dept_id)
    t = next((x for x in (d or {}).get("teams") or [] if x.get("id") == team_id), None)
    if not d or not t:
        raise RuntimeError("That team no longer exists.")
    bots = {b["id"] for b in store.bots()}
    flow = [b for b in t.get("steps") or [] if b in bots]
    if not flow:
        raise RuntimeError("%s has no one in it yet. Add team members in the Departments tab." % t.get("name", "This team"))
    request = (request or "").strip()
    brief = ((d.get("instructions") or "").strip() + "\n\n" + (t.get("instructions") or "").strip()).strip()
    if request:
        brief += "\n\nTHIS TIME (from the owner, it comes first): " + request
    folder = os.path.join(store.STUDIO_DIR, tools_safe(d["name"]), tools_safe(t["name"]), time.strftime("%Y-%m-%d %H%M"))
    os.makedirs(folder, exist_ok=True)
    team = {"name": "%s · %s" % (d["name"], t["name"]), "instructions": brief, "folder": folder}
    rb = store.brand(t.get("brand") or d.get("brand") or "")
    team["run"] = _begin_run(rb["name"] if rb else "", "%s · %s" % (d["name"], t["name"]))
    step("%s %s · %s" % (d.get("emoji", "🏢"), d["name"], t["name"]))
    store.log_run({"bot": flow[0], "name": "%s · %s started" % (d["name"], t["name"]), "status": "done",
                   "preview": brief[:240], "full": brief, "path": folder, "seconds": 0,
                   "brand": team["run"]["brand"], "run": team["run"]["id"], "title": team["run"]["title"], "step": "Started"})
    if t.get("output") == "video":  # a team can make videos for its own page/channel (one team per YouTube or Facebook page)
        brand = t.get("brand") or d.get("brand") or "my-business"
        if not store.brand(brand):
            brand = (store.brands() or [{}])[0].get("id", "")
        b = store.brand(brand)
        if b and not b.get("folder"):  # the page needs a folder for its videos
            b["folder"] = tools_safe(b.get("name") or "Brand")
            store.save_brands([b if x["id"] == b["id"] else x for x in store.brands()])
        task = brief if tools.is_video_task(brief, brand) else brief + "\n\nThe result is a short video."
        ctx = {"brand": brand, "task": task, "folder": "", "fmt": tools.video_format(request) if request else None,
               "n": next_reel_n(brand), "avoid": todays_titles(brand)}
        return run_team(step, flow[0], "", ctx=ctx, flow=flow, team=team)
    first = {b["id"]: b for b in store.bots()}[flow[0]]
    given = "" if first.get("tool") == "manage" and len(flow) == 1 else brief  # a lone manager does the team check
    return run_team(step, flow[0], given, flow=flow, team=team)


def next_reel_n(brand_id):
    """The number the next reel gets in today's folder for this brand (1, 2, 3 ...)."""
    b = store.brand(brand_id) or {}
    day = os.path.join(store.STUDIO_DIR, b.get("folder", ""), time.strftime("%Y-%m-%d"))
    nums = [int(m.group(1)) for d in (os.listdir(day) if b.get("folder") and os.path.isdir(day) else [])
            for m in [re.match(r"(\d+)\s*-", d)] if m]
    return max(nums, default=0) + 1


def todays_titles(brand_id):
    b = store.brand(brand_id) or {}
    day = os.path.join(store.STUDIO_DIR, b.get("folder", ""), time.strftime("%Y-%m-%d"))
    return [re.sub(r"^\d+\s*-\s*", "", d) for d in (os.listdir(day) if b.get("folder") and os.path.isdir(day) else [])
            if re.match(r"\d+\s*-", d)]


def script_folder(brand_id):
    """Where a brand keeps its scripts (the folder of its script task, else its '03 Script...' folder)."""
    b = store.brand(brand_id) or {}
    for t in b.get("tasks") or []:
        if re.search(r"script", t.get("folder", ""), re.I):
            return t["folder"]
    base = os.path.join(store.STUDIO_DIR, b.get("folder", ""))
    found = sorted(d for d in (os.listdir(base) if b.get("folder") and os.path.isdir(base) else []) if re.match(r"\d+\s+Scripts", d))
    return found[0] if found else "03 Scripts & Captions"


def run_brand_tasks(step, bot_id, resume=False):
    """Malakian's daily round: every task in every brand's brief, each reviewed and sent on by the team.
    resume=True (the scheduled run): reels already finished today are skipped, so a routine cut short by a restart
    carries on where it stopped instead of starting over."""
    results = []
    pkey = "routine_" + time.strftime("%Y-%m-%d")
    finished = set(store.load(pkey, [])) if resume else set()
    jobs = [(b, dict(t, _n=k)) for b in store.brands() for k, t in enumerate(b.get("tasks") or []) if (t.get("task") or "").strip()]
    if not jobs:
        raise RuntimeError("No brand has daily tasks yet. Add them in the Brands tab.")
    done_titles, counts = {}, {}
    for i, (b, t) in enumerate(jobs, 1):
        counts[b["id"]] = counts.get(b["id"], 0) + 1
        jkey = "%s:%d" % (b["id"], t.get("_n", 0))
        if jkey in finished:
            continue
        step("Reel %d of %d · %s" % (i, len(jobs), b["name"]))
        results += run_team(step, bot_id, "", ctx={"brand": b["id"], "task": store.task_text(b["id"], t["task"], t.get("_n", 0)), "folder": t.get("folder", ""), "fmt": None,
                                                    "n": next_reel_n(b["id"]),
                                                    "avoid": list(dict.fromkeys(todays_titles(b["id"]) + done_titles.get(b["id"], [])))})
        if chain("title"):
            done_titles.setdefault(b["id"], []).append(chain("title"))
        if resume:
            finished.add(jkey)
            store.save(pkey, sorted(finished))
    return results


def search_query(task, brand_id=""):
    """Turn a long task into a short web search (with today's date, so the news is fresh)."""
    b = store.brand(brand_id)
    try:
        r = llm.chat([{"role": "system", "content": "Write ONE short web search query (3-8 words) that finds the latest "
                       "information needed for this task. Today is %s. Include the month and year if the task is about news "
                       "or trends." % time.strftime("%d %B %Y")},
                      {"role": "user", "content": "Brand: %s\nTask: %s" % (b["name"] if b else "-", task)}],
                     schema={"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
                     temperature=0)
        q = (r.get("query") or "").strip()
        if 2 <= len(q.split()) <= 14:
            return q
    except Exception:
        pass
    return task[:100]


# ───────────────────────── the boss ─────────────────────────

def manage(bot, given_input, sub):
    """Tankian: with a draft → reviews and approves it. Without → checks on the whole team."""
    brand = store.brand(bot.get("brand", ""))
    if given_input.strip() and chain("folder"):
        return final_check(bot, given_input, sub)
    if given_input.strip():
        video_script = bool(re.search(r"^#+\s*\**\s*VOICE[\s-]*OVER", given_input, re.I | re.M) or video.voiceover_section(given_input))
        sub("Reviewing the %s" % ("script: facts and how it reads aloud" if video_script else "draft"))
        checks = ("For this video script also: (1) check every fact in the VOICE-OVER against the RESEARCH and fix or remove "
                  "anything wrong or unsupported (dates, ages, numbers, order of events, 'first'/'started'); (2) read the "
                  "VOICE-OVER aloud in your head and rewrite any fragment, jump or unclear line into a full natural sentence; "
                  "(3) keep the script's sections. " if video_script else "")
        research = chain_research()
        msgs = [{"role": "system", "content": bot.get("role", "") + " Review the draft for the brand below. " + checks +
                 "Reply in exactly this format:\nNOTES:\n- 2-4 short bullet notes on what you fixed or what's weak\n"
                 "VERDICT: Approved or Needs work\nFINAL DRAFT:\n<the improved, ready-to-post draft>\n\nBRAND:\n"
                 + tools.brand_card(brand) + (("\n\nRESEARCH:\n" + research[:4000]) if video_script and research else "")},
                {"role": "user", "content": given_input[:7000]}]
        reply = llm.chat(msgs, temperature=0.4)
        parts = re.split(r"FINAL DRAFT:\s*", reply, maxsplit=1, flags=re.I)
        notes = parts[0].strip()
        draft = parts[1].strip() if len(parts) > 1 and parts[1].strip() else given_input
        if video_script and not video.voiceover_section(draft):  # the review broke the script's shape: keep the original
            draft = given_input
        return {"notes": "👔 %s's review\n" % bot["name"] + notes, "output": draft}
    from . import brief
    return brief.make(sub)  # the daily brief: facts from the office's records, saved as a Word document


def _old_team_check(bot, sub):
    team = []
    for b in store.bots():
        if b["id"] == bot["id"]:
            continue
        st = office_status().get(b["id"], {"state": "idle"})
        last = next((r for r in store.load("runs", []) if r.get("bot") == b["id"]), None)
        team.append("%s (%s): now %s. Last run: %s" % (
            b["name"], b.get("tool"), st["state"],
            ("%s at %s — %s" % (last["status"], last["at"], last["preview"][:160])) if last else "never"))
    msgs = [{"role": "system", "content": bot.get("role", "") + " Write a short team check for the owner: "
             "one line per person (status + quality + what they do next), then 'Priorities today:' with 3 bullets."},
            {"role": "user", "content": "\n".join(team) + "\n\nRecent meeting:\n" + _transcript(8)}]
    return llm.chat(msgs, temperature=0.4)


# ───────────────────────── team meeting ─────────────────────────

MEETING = store.load("meeting", [])
JOB_NAMES = {"research": "researcher", "write": "copywriter", "research_write": "researcher & content writer",
             "polish": "senior finisher (expands approved briefs with Gemini, saves Word files)", "email": "email guy (daily inbox summary)",
             "manage": "the boss (checks everyone's work and writes the daily brief)", "agent": "new hire",
             "spy": "competitor spy (checks the competitors the owner added: their websites and YouTube channels)",
             "outreach": "outreach writer (writes personal emails and follow-ups to leads; the owner sends them)", "video": "video editor (turns scripts, voice-overs and photos into finished videos)", "chat": "team member"}


def clear_meeting():
    del MEETING[:]
    store.save("meeting", [])


def _transcript(limit=14):
    return "\n".join("%s: %s" % (m["name"], m["text"]) for m in MEETING[-limit:])


def meeting(step, text):
    """Everyone in the office replies in turn, each from their own job's angle. @Name asks just one person."""
    bots = store.bots()
    low = text.lower()
    speakers = [b for b in bots if "@" + b["name"].lower() in low] or bots
    speakers = [b for b in speakers if b.get("tool") != "manage"] + [b for b in speakers if b.get("tool") == "manage"]  # the boss wraps up
    MEETING.append({"who": "user", "name": store.owner() or "You", "text": text})
    step.job["partial"] = []
    try:
        _meeting_turns(step, text, speakers, bots)
    finally:
        for b in speakers:
            set_status(b["id"], "idle", "")
        del MEETING[:-40]
        store.save("meeting", MEETING)
    return {"replies": step.job["partial"]}


def _meeting_turns(step, text, speakers, bots):
    team = ", ".join("%s (%s)" % (b["name"], JOB_NAMES.get(b.get("tool"), "team member")) for b in bots)
    for b in speakers:
        step("%s %s is talking" % (b.get("emoji", "🤖"), b["name"]))  # stops here if the owner pressed Stop
        set_status(b["id"], "talking", "In the meeting")
        brand = store.brand(b.get("brand", ""))
        boss = b.get("tool") == "manage" and len(speakers) > 1
        from . import workmem
        sys = ("%s\nYou're in a team meeting at the office with the owner (your boss). "
               "The team: %s. Your job: %s%s.\n"
               "Reply as %s in 2-4 short, natural sentences, like speaking in a meeting. Speak from your job's angle, "
               "add something new rather than repeating teammates, and if there's work for you, say exactly what you'll do. "
               "Questions about your work (what you did, what you found, whether you can do something) are answered from "
               "your work record only. Don't start with your name. %s%s\n\n%s\nYOUR WORK RECORD (the truth; nothing else "
               "happened):\n%s") % (
            b.get("role", ""), team, JOB_NAMES.get(b.get("tool"), "team member"),
            (" for " + brand["name"]) if brand else "", b["name"], llm.language_rule(text),
            (" You're the boss and you speak last: react to what the team said, decide, and assign one clear task "
             "to each person by name. Only assign work that fits their jobs, and don't repeat claims a teammate couldn't "
             "back up.") if boss else "", workmem.RULES, workmem.record(b))
        try:
            reply = llm.chat([{"role": "system", "content": sys},
                              {"role": "user", "content": "Meeting so far:\n" + _transcript() + "\n\nYour turn, %s." % b["name"]}],
                             temperature=0.4)
            reply = re.sub(r"^\**%s\**\s*[:\-–]\s*" % re.escape(b["name"]), "", reply.strip(), flags=re.I)
        except Exception as e:
            reply = "(couldn't answer: %s)" % e
        MEETING.append({"who": b["id"], "name": b["name"], "text": reply})
        step.job["partial"].append({"bot": b["id"], "name": b["name"], "emoji": b.get("emoji", "🤖"),
                                    "color": b.get("color", "#e5484d"), "text": reply})
        set_status(b["id"], "idle", "")


# ───────────────────────── scheduler ─────────────────────────

RUN_ORDER = {"email": 0, "research": 1, "research_write": 1, "write": 2, "chat": 3, "polish": 4, "video": 8, "manage": 9}
_queue = []
_queue_lock = threading.Lock()


def _worker():
    """Scheduled bots run one after another (an 8 GB Mac can't run several at once)."""
    while True:
        item = None
        with _queue_lock:
            if _queue:
                item = _queue.pop(0)
        if item and item.startswith("team:"):  # a department team's daily run
            _, did, tid = item.split(":", 2)
            jid = start_job("schedule", lambda step, d=did, t=tid: run_department(step, d, t))
            while JOBS.get(jid, {}).get("status") == "running":
                time.sleep(2)
        elif item:
            jid = start_job("schedule", lambda step, bid=item: run_team(step, bid, "", resume=True))
            while JOBS.get(jid, {}).get("status") == "running":
                time.sleep(2)
            opened = store.load("schedule_open", {})
            opened.pop(item, None)  # finished (or stopped by the owner): nothing to resume
            store.save("schedule_open", opened)
        else:
            time.sleep(5)


def _scheduler():
    """Every bot runs once a day at its time. If the Mac was asleep then, it catches up as soon as it wakes (same day)."""
    while True:
        try:
            from core import license
            if not license.can_work():  # trial over and no product key: scheduled work waits
                time.sleep(60)
                continue
            now = time.localtime()
            today, hhmm = time.strftime("%Y-%m-%d", now), time.strftime("%H:%M", now)
            done = store.load("schedule_done", {})
            due = []
            for bot in store.bots():
                sch = bot.get("schedule") or {}
                if not sch.get("enabled") or now.tm_wday not in sch.get("days", list(range(7))):
                    continue
                key = "%s %s" % (today, sch.get("time", "17:00"))
                if hhmm >= sch.get("time", "17:00") and done.get(bot["id"]) != key:
                    done[bot["id"]] = key
                    due.append(bot)
            for d in store.departments():
                for t in d.get("teams") or []:
                    sch, key_id = t.get("schedule") or {}, "team:%s:%s" % (d["id"], t.get("id"))
                    if not sch.get("enabled") or now.tm_wday not in sch.get("days", list(range(7))):
                        continue
                    key = "%s %s" % (today, sch.get("time", "09:00"))
                    if hhmm >= sch.get("time", "09:00") and done.get(key_id) != key:
                        done[key_id] = key
                        store.save("schedule_done", done)
                        with _queue_lock:
                            if key_id not in _queue:
                                _queue.append(key_id)
            if due:
                store.save("schedule_done", done)
                opened = store.load("schedule_open", {})
                opened.update({b["id"]: done[b["id"]] for b in due})
                store.save("schedule_open", opened)
                due.sort(key=lambda b: RUN_ORDER.get(b.get("tool"), 5))
                with _queue_lock:
                    for b in due:
                        if b["id"] not in _queue:
                            _queue.append(b["id"])
        except Exception:
            traceback.print_exc()
        time.sleep(20)


def _resume_cut_short():
    """GRIT was quit or restarted in the middle of today's routine: put those bots back in the queue."""
    today = time.strftime("%Y-%m-%d")
    opened = store.load("schedule_open", {})
    left = {k: v for k, v in opened.items() if str(v).startswith(today)}
    if left != opened:
        store.save("schedule_open", left)
    bots = {b["id"]: b for b in store.bots()}
    with _queue_lock:
        for bid in sorted(left, key=lambda i: RUN_ORDER.get((bots.get(i) or {}).get("tool"), 5)):
            if bid in bots and bid not in _queue:
                _queue.append(bid)


def start_scheduler():
    _resume_cut_short()
    threading.Thread(target=_worker, daemon=True).start()
    threading.Thread(target=_scheduler, daemon=True).start()
