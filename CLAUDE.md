# GRIT AI Office — notes for coding agents (Claude Code, Codex, …)

A local-first AI office: a team of AI agents running on the owner's computer through Ollama. Python 3.9+ backend
(standard library HTTP server) + one-page web UI. Product copy of the founder's personal app; it must stay unbranded
inside the office (the owner's office name and logo, not GRIT's).

## Start here
- `docs/ARCHITECTURE.md`: what exists, security findings, target architecture, roadmap and phase status.
- `docs/DATABASE.md`: tables and the migration rules.
- Run: `python3 app.py` (opens a window) or `python3 app.py --no-window`, then http://127.0.0.1:8790
- Tests: `python3 -m unittest discover -s tests -v` (each test uses a temporary data folder).

## Rules
- Python 3.9 compatible: no `match`, no `X | Y` type hints, no 3.10+ library calls.
- Make scoped changes; keep working features working; run the tests before calling anything done.
- Database changes = a new numbered migration in `core/db.py`. Never edit a shipped one.
- Never store API keys in files, the database or logs. Never print them.
- Never run model-written code or shell commands with the user's full rights.
- Only show tools and integrations that really work; never fake a success state.
- Local-first: nothing is sent to an online service unless the owner connected it, and the UI says when it is.

## Map
| Path | What |
| --- | --- |
| app.py | HTTP API + window |
| core/db.py | SQLite, migrations, backups, audit log |
| core/store.py | settings, agents, brands (on the database), starter agents, output folders |
| core/system_scan.py | OS, CPU, memory, disk, GPU, Ollama scan (Mac/Windows/Linux) |
| core/model_advisor.py + core/model_catalog.json | which model fits this computer |
| core/models.py | scan cache, model download (Ollama /api/pull), default model |
| core/llm.py | chat with the local model |
| core/agent.py | chat routing, jobs, team chains, meetings, schedules |
| core/hire.py | New hire designer + step-by-step tool agent |
| core/license.py + core/ed25519.py | product keys: a free trial key from the owner's grittech.io account starts the 7-day trial (activated online once, one trial per computer by an anonymous hardware hash, then offline; start day also in the password store; clock rollback ignored), then locked; `license.guard()` is called by the router, the team runner, the AI model and the video editor; the installers ship the whole office (app.py + core/*.py) compiled to machine code (packaging/compile_app.py, Cython; CI job "compiled" runs the tests on that build, so code must also compile with Cython); signed keys activated once online at pay.grittech.io/licence/* (one key, one computer; 30-day offline activation); two paid licences: Standard (edition 1) and Developer (edition 3, once called Pro); developer mode needs a Developer key. Custom mode on an installed (compiled) office downloads the readable code from pay.grittech.io/licence/source (Developer keys only; packaging/developer_source.py makes the zip, the release workflow attaches it to this private repo's release). Keys are made by the website's payment server or packaging/keys/grit_keys.py with GRIT's private signing key, which is never in this repo |
| core/story.py + video-engine/src/videos/auto/styles/Story.tsx | drawn video looks that need no pictures: Stick Figure Story, Clay 3D, Whiteboard Explainer, Kinetic Type, Text Message Story. The planner never fails (simple rules when the model can't plan); core/video.py falls back to Kinetic Type if any look's plan fails, and scripts/tts.py falls back to the computer's own voice, then silence |
| core/spy.py + ui/spy.js | Zane, the competitor spy (bot tool "spy"): once a day reads each competitor's website (robots.txt obeyed, ≤12 pages) and YouTube feed (numbers with an optional YouTube Data API key in the password store), diffs with the last snapshot into a timeline; history in data/spy/<id>.json; dashboard + Word/Excel export. Never logs in to social sites |
| core/outreach.py + ui/outreach.js | Mateo's outreach desk (bot tool "outreach"): leads from Aiko's Leads.xlsx (her folder and team run folders) or pasted; reads each lead's public site, writes email + 2 subject lines + 2 follow-ups; pipeline new→draft→sent→replied→won/lost; replies spotted read-only in connected inboxes; "Open in Mail" = mailto, the office never sends; data/outreach.json + Outreach.xlsx |
| core/workmem.py | each team member's work record (their runs over 7 days, Zane's competitors and checks, Mateo's desk) + honesty rules; used when the owner asks a team member something in a meeting or in chat ("Zane, what did you do today?" is answered, not run as a job) |
| core/brief.py | James's daily brief (tool "manage" without a draft): facts from runs, leads, outreach, Zane and schedules over the last 24 h; the model only writes "In short" and priorities; Word file in Files › Reports |
| core/maintain.py + ui/maintain.js | Standard/Custom mode, restore points, update check, Report a problem |
| packaging/ | installers (Mac .app/.dmg, Windows setup), launcher, version.json (version, update address, support email) |
| ui/app.js | the whole UI; `openEngine()` = This computer & AI models panel |
| ui/office3d.js | 3D office (bundled; source kept with the founder) |
