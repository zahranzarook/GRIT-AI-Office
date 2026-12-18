"""New hires: bots that are not tied to a fixed job. the owner describes the job in plain English, the designer turns it into
a bot (name, title, instructions, schedule, files), and on every run the bot works through its task step by step with
real tools: web search, reading pages, and making/updating files in its own work folder (Excel workbooks with a new tab
per run, Word documents, text/CSV, and Numbers/Pages copies on the Mac). It keeps short notes between runs.

The thinking runs on the free online models (Gemini Flash-Lite, then Groq's big model) and falls back to Qwen on the Mac."""
import datetime
import json
import os
import re
import subprocess
import sys
import time

from . import gemini, llm, store, tools

MAX_STEPS = 30
NOTES_FILE = ".grit-notes.md"


# ───────────────────────── where a hire works ─────────────────────────

def team_root():
    root = store.settings().get("team_folder") or os.path.join(store.STUDIO_DIR, "Team")
    os.makedirs(root, exist_ok=True)
    return root


def safe_name(s, n=60):
    s = re.sub(r"[\\/:*?\"<>|\n\r\t]+", " ", str(s or "")).strip(" .")
    return re.sub(r"\s+", " ", s)[:n] or "file"


def work_folder(bot):
    f = (bot.get("folder") or "").strip()
    f = os.path.expanduser(f) if f else os.path.join(team_root(), safe_name(bot.get("name", "New hire")))
    from . import permissions
    permissions.require(f, write=True)  # only folders the owner gave the office
    os.makedirs(f, exist_ok=True)
    return f


def _inside(folder, name):
    """A path inside the hire's folder (sub-folders allowed, nothing outside it)."""
    name = str(name or "").replace("\\", "/").strip().lstrip("/")
    parts = [safe_name(p, 80) for p in name.split("/") if p not in ("", ".", "..")]
    if not parts:
        raise ValueError("Give a file name.")
    path = os.path.realpath(os.path.join(folder, *parts))
    if not path.startswith(os.path.realpath(folder) + os.sep):
        raise ValueError("Files must stay inside the work folder.")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


# ───────────────────────── spreadsheets (Excel .xlsx; Numbers opens them too) ─────────────────────────

def _xl():
    try:
        import openpyxl  # noqa: F401
    except ImportError:
        from . import runtime
        if runtime.ms_store():  # the Store version ships its packages and installs none
            raise RuntimeError(runtime.STORE_NOTE)
        user = [] if (os.environ.get("PIP_TARGET") or sys.prefix != getattr(sys, "base_prefix", sys.prefix)) else ["--user"]
        subprocess.run([sys.executable, "-m", "pip", "install", "--quiet"] + user + ["openpyxl"], capture_output=True, timeout=600)
        import importlib
        importlib.invalidate_caches()
    import openpyxl
    return openpyxl


def _norm(v):
    v = str(v or "").strip().lower()
    v = re.sub(r"^https?://(www\.)?", "", v).rstrip("/")
    return re.sub(r"[\s\-()+.]", "", v) if re.fullmatch(r"[\d\s\-()+.]{6,}", v) else v


def _tab_name(t):
    t = re.sub(r"[\[\]:*?/\\]", " ", str(t or "Sheet")).strip()[:31]
    return t or "Sheet"


def _style_tab(ws):
    from openpyxl.styles import Alignment, Font, PatternFill
    if ws.max_row >= 1:
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F2A1A")
            c.alignment = Alignment(vertical="center")
        ws.freeze_panes = "A2"
        if ws.max_column and ws.max_row > 1:
            ws.auto_filter.ref = ws.dimensions
    for col in ws.columns:
        width = max((len(str(c.value or "")) for c in col[:200]), default=8)
        ws.column_dimensions[col[0].column_letter].width = max(10, min(60, width + 2))


def sheet_add_rows(folder, file, tab, columns, rows, unique_by=""):
    """Add rows to a tab (made if missing). unique_by: a column whose value must be new across ALL tabs."""
    xl = _xl()
    path = _inside(folder, file if str(file).lower().endswith(".xlsx") else str(file) + ".xlsx")
    wb = xl.load_workbook(path) if os.path.exists(path) else xl.Workbook()
    if not os.path.exists(path):
        wb.remove(wb.active)
    tab = _tab_name(tab)
    columns = [str(c) for c in (columns or [])]
    if tab in wb.sheetnames:
        ws = wb[tab]
        head = [c.value for c in ws[1]] if ws.max_row >= 1 else []
        if not head or all(h is None for h in head):
            ws.append(columns)
            head = columns
        for c in columns:  # new columns go on the right
            if c not in head:
                ws.cell(row=1, column=len(head) + 1, value=c)
                head.append(c)
    else:
        ws = wb.create_sheet(tab)
        head = columns
        ws.append(head)
    seen = set()
    if unique_by:
        for w in wb.worksheets:
            h = [c.value for c in w[1]] if w.max_row >= 1 else []
            if unique_by in h:
                k = h.index(unique_by)
                for r in w.iter_rows(min_row=2, values_only=True):
                    if k < len(r) and r[k]:
                        seen.add(_norm(r[k]))
    added = skipped = 0
    for r in rows or []:
        if isinstance(r, dict):
            vals = [r.get(c, "") for c in head]
        else:
            vals = list(r) + [""] * max(0, len(head) - len(r))
            vals = [vals[columns.index(c)] if c in columns and columns.index(c) < len(vals) else "" for c in head]
        if unique_by and unique_by in head:
            key = _norm(vals[head.index(unique_by)])
            if not key or key in seen:
                skipped += 1
                continue
            seen.add(key)
        ws.append(["" if v is None else (v if isinstance(v, (int, float)) else str(v)) for v in vals])
        added += 1
    _style_tab(ws)
    wb.save(path)
    return path, "Added %d row(s) to '%s' in %s (%d duplicate(s) skipped). That tab now has %d rows; tabs: %s." % (
        added, tab, os.path.basename(path), skipped, ws.max_row - 1, ", ".join(wb.sheetnames))


def sheet_set_rows(folder, file, tab, columns, rows):
    """Replace a tab's contents (e.g. a Summary tab)."""
    xl = _xl()
    path = _inside(folder, file if str(file).lower().endswith(".xlsx") else str(file) + ".xlsx")
    wb = xl.load_workbook(path) if os.path.exists(path) else xl.Workbook()
    if not os.path.exists(path):
        wb.remove(wb.active)
    tab = _tab_name(tab)
    if tab in wb.sheetnames:
        idx = wb.sheetnames.index(tab)
        wb.remove(wb[tab])
        ws = wb.create_sheet(tab, idx)
    else:
        ws = wb.create_sheet(tab)
    ws.append([str(c) for c in columns or []])
    for r in rows or []:
        ws.append([r.get(c, "") for c in columns] if isinstance(r, dict) else list(r))
    _style_tab(ws)
    wb.save(path)
    return path, "Wrote %d row(s) to '%s' in %s." % (len(rows or []), tab, os.path.basename(path))


def read_sheet(path, tab="", limit=60):
    xl = _xl()
    wb = xl.load_workbook(path, read_only=True, data_only=True)
    names = wb.sheetnames
    ws = wb[_tab_name(tab)] if tab and _tab_name(tab) in names else wb[names[-1]]
    rows = list(ws.iter_rows(values_only=True))
    out = ["Workbook %s · tabs: %s · showing '%s' (%d rows)" % (os.path.basename(path), ", ".join(
        "%s (%d)" % (n, max(0, wb[n].max_row - 1)) for n in names), ws.title, max(0, len(rows) - 1))]
    for r in rows[:limit]:
        out.append(" | ".join("" if v is None else str(v) for v in r))
    if len(rows) > limit:
        out.append("… %d more rows" % (len(rows) - limit))
    return "\n".join(out)


# ───────────────────────── Numbers / Pages copies (Mac) ─────────────────────────

def export_apple(path):
    """Save a Numbers copy of an .xlsx, or a Pages copy of a .docx, next to it (needs the Numbers / Pages app)."""
    ext = os.path.splitext(path)[1].lower()
    app, new_ext = {".xlsx": ("Numbers", ".numbers"), ".docx": ("Pages", ".pages")}.get(ext, (None, None))
    if not app:
        raise ValueError("Only .xlsx (→ Numbers) and .docx (→ Pages) can be converted.")
    if sys.platform != "darwin":
        raise RuntimeError("%s copies are made on the Mac only." % app)
    out = os.path.splitext(path)[0] + new_ext
    script = ('tell application "%s"\nset d to open POSIX file "%s"\ndelay 1\nsave d in POSIX file "%s"\nclose d saving no\nend tell'
              % (app, path.replace('"', '\\"'), out.replace('"', '\\"')))
    r = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=180)
    if r.returncode != 0 or not os.path.exists(out):
        raise RuntimeError("%s couldn't save it (%s). Is %s installed? Allow AI Office to control it in System Settings › "
                           "Privacy & Security › Automation." % (app, (r.stderr or "").strip()[:120], app))
    return out


# ───────────────────────── the tools a hire can use ─────────────────────────

TOOL_HELP = """TOOLS (reply with exactly one per step):
- search {"query": str, "n": 8}: web search; returns titles, links, snippets.
- read_page {"url": str}: the page's text plus any emails/phone numbers found on it.
- list_files {}: what's in your work folder (workbooks show their tabs and row counts).
- read_file {"name": str, "tab": str?}: read a file from your folder (txt, md, csv, docx, or a workbook tab).
- sheet_add_rows {"file": "Leads.xlsx", "tab": str, "columns": [str], "rows": [[...] or {col: value}], "unique_by": str?}:
    add rows to a tab (created if missing). unique_by = a column that must be new across ALL tabs (e.g. "Website"), so
    repeats from earlier runs are skipped automatically.
- sheet_set_rows {"file": str, "tab": str, "columns": [str], "rows": [...]}: replace a whole tab. (For a running Summary
    tab with one row per run, use sheet_add_rows instead so earlier runs stay.)
- write_doc {"name": str, "title": str, "text": markdown}: a Word document (.docx).
- write_file {"name": str, "content": str}: a text, markdown or CSV file.
- note {"text": str}: remember something for your next run (what you covered, what to try next).
- finish {"summary": str}: you're done; a short report for the owner (what you did, numbers, file names)."""


def _contacts(text):
    emails = sorted(set(re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", text)))[:10]
    phones = sorted(set(m.strip() for m in re.findall(r"(?:\+971|00971|0)[\s-]?(?:\d[\s-]?){7,10}\d", text)))[:10]
    return emails, phones


def run_tool(name, args, folder, ctx):
    a = args if isinstance(args, dict) else {}
    if name == "search":
        res = tools.web_search(str(a.get("query", ""))[:200], max(3, min(int(a.get("n") or 8), 12)))
        return "\n".join("%d. %s\n   %s\n   %s" % (i + 1, r["title"], r["url"], r.get("snippet", "")[:220])
                         for i, r in enumerate(res)) or "No results."
    if name == "read_page":
        url = str(a.get("url", ""))
        if not url.startswith("http"):
            return "Give a full https:// link."
        text = tools.fetch_text(url, 7000) or ""
        emails, phones = _contacts(text)
        return ("%s\n\nEmails on page: %s\nPhones on page: %s" % (text[:6000] or "(no readable text)",
                                                                ", ".join(emails) or "none", ", ".join(phones) or "none"))
    if name == "list_files":
        out = []
        for root, dirs, files in os.walk(folder):
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for f in sorted(files):
                if f.startswith(".") or f.startswith("~$"):
                    continue
                p = os.path.join(root, f)
                rel = os.path.relpath(p, folder)
                if f.lower().endswith(".xlsx"):
                    try:
                        out.append(read_sheet(p, limit=0).splitlines()[0].replace("Workbook ", ""))
                        continue
                    except Exception:
                        pass
                out.append("%s (%d KB)" % (rel, os.path.getsize(p) // 1024))
        return "\n".join(out) or "The folder is empty."
    if name == "read_file":
        p = _inside(folder, a.get("name", ""))
        if not os.path.exists(p):
            return "No such file."
        if p.lower().endswith(".xlsx"):
            return read_sheet(p, a.get("tab", ""))
        if p.lower().endswith(".docx"):
            from docx import Document
            return "\n".join(x.text for x in Document(p).paragraphs)[:7000]
        return open(p, encoding="utf-8", errors="ignore").read()[:7000]
    if name == "sheet_add_rows":
        path, msg = sheet_add_rows(folder, a.get("file") or "Results.xlsx", a.get("tab") or "Sheet", a.get("columns") or [],
                                   a.get("rows") or [], a.get("unique_by") or "")
        ctx["files"].add(path)
        return msg
    if name == "sheet_set_rows":
        path, msg = sheet_set_rows(folder, a.get("file") or "Results.xlsx", a.get("tab") or "Summary", a.get("columns") or [],
                                   a.get("rows") or [])
        ctx["files"].add(path)
        return msg
    if name == "write_doc":
        from . import word
        title = safe_name(a.get("name") or a.get("title") or "Report").rsplit(".", 1)[0]
        path = _inside(folder, title + ".docx")
        tmp = word.save_docx(os.path.dirname(path), a.get("title") or title, str(a.get("text", "")), "")
        os.replace(tmp, path)
        ctx["files"].add(path)
        return "Saved %s." % os.path.relpath(path, folder)
    if name == "write_file":
        nm = str(a.get("name") or "notes.md")
        if not re.search(r"\.(md|txt|csv|json|html)$", nm, re.I):
            nm += ".md"
        path = _inside(folder, nm)
        open(path, "w", encoding="utf-8").write(str(a.get("content", "")))
        ctx["files"].add(path)
        return "Saved %s." % os.path.relpath(path, folder)
    if name == "note":
        with open(os.path.join(folder, NOTES_FILE), "a", encoding="utf-8") as f:
            f.write("- %s: %s\n" % (time.strftime("%d %b %Y"), str(a.get("text", ""))[:600]))
        return "Noted for next time."
    return "Unknown tool '%s'. Use one from the list." % name


# ───────────────────────── thinking ─────────────────────────

def _think(prompt):
    """Next action as JSON: Gemini Flash-Lite (big free limits) → Groq → Qwen."""
    errors = []
    if gemini.has_key():
        try:
            return gemini.generate(prompt, temperature=0.2, json_mode=True, lite=True)
        except Exception as e:
            errors.append("Gemini: %s" % str(e)[:60])
    try:
        from . import groq
        if groq.has_key():
            return groq.generate(prompt, temperature=0.2, json_mode=True)
    except Exception as e:
        errors.append("Groq: %s" % str(e)[:60])
    return llm.chat([{"role": "user", "content": prompt}], temperature=0.2)


def _parse(raw):
    if isinstance(raw, dict):
        return raw
    m = re.search(r"\{.*\}", str(raw or ""), re.S)
    if not m:
        raise ValueError("no JSON")
    return json.loads(m.group(0))


def run(bot, given_input, sub):
    """One run of a new hire. Returns {"notes", "output", "path"} for the team chain."""
    folder = work_folder(bot)
    today = datetime.date.today()
    notes_path = os.path.join(folder, NOTES_FILE)
    past = open(notes_path, encoding="utf-8").read()[-3000:] if os.path.exists(notes_path) else ""
    outs = bot.get("outputs") or {}
    want = [k for k, v in (("Excel workbook (.xlsx)", outs.get("excel")), ("Word document (.docx)", outs.get("word")),
                           ("Numbers copy", outs.get("numbers")), ("Pages copy", outs.get("pages"))) if v]
    brand = store.brand(bot.get("brand", "")) if bot.get("brand") else None
    ctx = {"files": set()}
    head = (
        "You are %s, %s on the owner's team. You work on your own, step by step, using tools.\n"
        "You run INSIDE the AI Office app on the owner's computer: you really can search the web, read live web pages, and create and "
        "update Excel/Word files in your work folder with the tools below. Never say you can't access files, the computer "
        "or the internet, never ask the owner to do the searching or the data entry, and never ask for confirmation: just do "
        "the work with your tools and finish with a summary. Any file named in your instructions lives in your work folder.\n\n"
        "YOUR INSTRUCTIONS:\n%s\n\nTHIS RUN'S TASK: %s\n%s"
        "TODAY: %s (week of %s).\nYOUR WORK FOLDER (all files go here): %s\n%s"
        "OUTPUT FORMATS THE OWNER WANTS: %s.\n%s\n\n"
        "RULES: Use only facts you actually found (search results or pages you read) and record the source link. Never "
        "invent names, phone numbers or emails. Collect only public business information. Be efficient: you have at most "
        "%d steps, so batch rows into one sheet_add_rows call where you can. Check your folder first if you've run "
        "before, so you continue rather than repeat. End with finish.\n\n%s\n\n"
        "Reply with JSON only: {\"thought\": \"one short sentence\", \"tool\": \"name\", \"args\": {...}}"
        % (bot["name"], bot.get("title") or "a team member", (bot.get("role") or "").strip() or "(none)",
           (bot.get("task") or "").strip() or "Do your job as described.",
           (("WORK HANDED TO YOU BY %s, YOUR TEAMMATE (build on it and do your own part of the job; any files it names "
             "are in your work folder):\n%s\n\n" % (bot["_handoff"], given_input[:4000])) if bot.get("_handoff") else
            ("THE OWNER'S REQUEST FOR THIS RUN (it OVERRIDES your usual focus: do exactly this and only this, e.g. 'cafes in "
             "Sharjah' means research only cafes in Sharjah; keep your rules, sources and file format):\n%s\n\n" % given_input[:4000]))
           if (given_input or "").strip() else "",
           today.strftime("%A %d %B %Y"), (today - datetime.timedelta(days=today.weekday())).strftime("%d %b %Y"), folder,
           ("NOTES FROM YOUR EARLIER RUNS:\n%s\n" % past) if past else "This is your first run.\n",
           ", ".join(want) or "whatever fits the task", ("BRAND: " + tools.brand_card(brand)) if brand else "",
           int(bot.get("max_steps") or MAX_STEPS), TOOL_HELP))
    log, summary, fails = [], "", 0
    steps = int(bot.get("max_steps") or MAX_STEPS)
    for n in range(1, steps + 1):
        recent = log[-8:]
        older = log[:-8]
        prompt = (head + "\n\nSTEPS SO FAR:\n" + ("\n".join("%d. %s %s → %s" % (i + 1, s["tool"], json.dumps(s["args"])[:100],
                                                                            s["obs"][:120].replace("\n", " ")) for i, s in enumerate(older)) + "\n" if older else "")
                  + "\n".join("%d. [%s] %s %s\nRESULT:\n%s" % (len(older) + i + 1, s["thought"], s["tool"], json.dumps(s["args"])[:600],
                                                             s["obs"][:3500]) for i, s in enumerate(recent))
                  + ("\n(none yet)" if not log else "") + "\n\nStep %d of %d. Your next action:" % (n, steps))
        try:
            act = _parse(_think(prompt))
        except Exception as e:
            fails += 1
            if fails >= 3:
                summary = "❌ ERROR: I stopped early because I couldn't reach a model to think with (%s)." % str(e)[:120]
                break
            continue
        tool, args = str(act.get("tool", "")).strip(), act.get("args") or {}
        sub(act.get("thought") or tool)
        if tool == "finish":
            summary = str(args.get("summary") or act.get("thought") or "Done.")
            break
        try:
            obs = run_tool(tool, args, folder, ctx)
        except Exception as e:
            obs = "That failed: %s" % str(e)[:300]
        log.append({"thought": str(act.get("thought", ""))[:200], "tool": tool, "args": args, "obs": str(obs)})
    else:
        summary = ("⚠️ NOT FINISHED: I ran out of my %d steps before completing the job. What I saved so far is below; run me "
                   "again and I'll continue from my notes (or give me more steps in Edit)." % steps)
    exports = []
    for p in sorted(ctx["files"]):
        if (p.endswith(".xlsx") and outs.get("numbers")) or (p.endswith(".docx") and outs.get("pages")):
            try:
                sub("Saving a %s copy of %s" % ("Numbers" if p.endswith(".xlsx") else "Pages", os.path.basename(p)))
                exports.append(export_apple(p))
            except Exception as e:
                exports.append("⚠️ " + str(e)[:160])
    made = [os.path.relpath(p, folder) for p in sorted(ctx["files"])] + [
        (os.path.relpath(x, folder) if not x.startswith("⚠️") else x) for x in exports]
    report = "%s\n\n📂 %s%s" % (summary.strip(), folder, ("\n" + "\n".join("• " + m for m in made)) if made else "")
    main = next((p for p in sorted(ctx["files"]) if p.endswith(".xlsx")), None) or next(iter(sorted(ctx["files"])), "") or ""
    return {"notes": "", "output": report, "path": main or folder}


# ───────────────────────── designing a hire from a description ─────────────────────────

DESIGN = """The owner of this AI office wants to hire a new AI team member. Design the bot from his
description. Reply with JSON only:
{"name": a short first name not already used (%s), "title": job title (2-4 words), "emoji": one emoji,
 "color": hex colour, "avatar": one of %s or "" ,
 "role": detailed instructions in the second person ("You ..."): what to do each run step by step, where to look,
   what to collect, quality bar, and exactly which files to create or update (names, tabs, columns),
 "task": one line: what each run does,
 "outputs": {"excel": bool, "word": bool, "numbers": bool, "pages": bool},
 "schedule": {"enabled": bool, "days": [0-6 where 0=Monday], "time": "HH:MM"},
 "brand": one of %s or "",
 "max_steps": 15-40}
If he asks for Excel/spreadsheet set excel; Numbers → excel + numbers; Word/document/report → word; Pages → word + pages.
Weekly with no day given → Monday 09:00; daily → every day 09:00; no schedule mentioned → enabled false.
For recurring sheets, tell the bot to add a NEW TAB each run named like "Week of 7 Dec 2026" and to use a unique column
(e.g. Website) so earlier finds aren't repeated, plus a "Summary" tab that gets one new row per run (date, new rows,
running total).

HIS DESCRIPTION: %s"""


def design(description):
    from_ui_avatars = ["m-boss", "m-curly", "m-beard", "m-beanie", "m-glasses", "f-long", "f-hijab", "f-bob", "f-pony", "f-bun"]
    taken = ", ".join(b["name"] for b in store.bots()) or "none"
    brands = ", ".join(b["id"] for b in store.brands()) or "none"
    prompt = DESIGN % (taken, ", ".join(from_ui_avatars), brands, description.strip()[:3000])
    raw = None
    for fn in (lambda: gemini.generate(prompt, temperature=0.4, json_mode=True),
               lambda: __import__("core.groq", fromlist=["groq"]).generate(prompt, temperature=0.4, json_mode=True),
               lambda: llm.chat([{"role": "user", "content": prompt}], temperature=0.4)):
        try:
            raw = _parse(fn())
            break
        except Exception:
            continue
    if not raw:
        raise RuntimeError("I couldn't reach a model to design the hire. Check your internet connection or that your local AI model (%s) is running." % llm.model_label())
    sch = raw.get("schedule") or {}
    bot = {
        "name": safe_name(raw.get("name") or "Sam", 24), "title": str(raw.get("title") or "New hire")[:40].upper(),
        "emoji": str(raw.get("emoji") or "🤖")[:4], "color": raw.get("color") if re.fullmatch(r"#[0-9a-fA-F]{6}", str(raw.get("color") or "")) else "#4a7fb5",
        "avatar": raw.get("avatar") if raw.get("avatar") in from_ui_avatars else "",
        "tool": "agent", "role": str(raw.get("role") or description).strip(), "task": str(raw.get("task") or "").strip(),
        "description": description.strip(), "outputs": {k: bool((raw.get("outputs") or {}).get(k)) for k in ("excel", "word", "numbers", "pages")},
        "brand": raw.get("brand") if store.brand(raw.get("brand") or "") else "", "next": "",
        "max_steps": max(10, min(int(raw.get("max_steps") or MAX_STEPS), 60)),
        "schedule": {"enabled": bool(sch.get("enabled")), "time": str(sch.get("time") or "09:00")[:5],
                     "days": [d for d in (sch.get("days") or [0, 1, 2, 3, 4, 5, 6]) if isinstance(d, int) and 0 <= d <= 6] or [0]},
    }
    bot["folder"] = os.path.join(team_root(), bot["name"])
    return bot
