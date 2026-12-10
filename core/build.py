"""Tech explainer style ('build', Build.tsx): software, apps and AI tools explained with real-software visuals.

The look is fixed by the brand guidelines: dark matte developer environment with a technical grid, muted green accent
(teal / blue / purple for variety), Inter + JetBrains Mono, occasional off-white sections, kinetic captions on top with
framed key words and a progress tracker. Greenday only decides, every 2-3 seconds, which real-software visual explains
the line best: hook · news · window · terminal · code · chat · flow · table · versus · stat · logos · steps · cta.
Icons come from Lucide, company and tool logos from Simple Icons (via grit.place_icon)."""
import json
import re

from . import beats, gemini, grit, llm

LAYOUTS = ("hook", "news", "window", "terminal", "code", "chat", "flow", "table", "versus", "stat", "logos", "steps", "cta",
           "rig", "app", "globe", "swarm", "journey")

PROMPT = """You are the motion designer of a channel that explains software, apps and AI tools. The look is FIXED (dark matte developer environment, muted green accent); you
choose, for each piece of the voice-over, the real-software visual that explains it best. Goal: a calm, smooth technical explainer that moves at the pace of the voice-over: a new scene every 6-7 seconds. Inside every scene, 3-5 elements build up one after another (a card, then its lines,
then arrows, icons or a diagram), so the screen is always moving and never one static picture. Each element lands on the
word it illustrates. Make the explanation clear and well built: name each step, show how the parts connect, and use many
elements rather than one large sentence.

The voice-over is cut into PIECES of about 6-7 seconds. Give EXACTLY ONE scene per piece ("c": the piece number). Inside a
scene, every item gets "word": the exact word from that piece when it appears, so visuals land on the words.

First, split the whole video into a TRACK of 4-6 short steps (1-2 words each, e.g. ["NEWS", "WHAT'S NEW", "HOW IT WORKS",
"TRY IT", "WHY IT MATTERS"]). Every scene gets "t": the index of the track step it belongs to (never going backwards).

RICH layouts (the main ones: several connected objects on screen at once, wired together and always moving, like a
top developer explainer). Use a rich layout for at least 2 scenes in every 3:
- rig: a system seen from inside, as a server board: a central chip (title, icon, unit = a short sub-label) wired to
  4-6 modules [{label, value: short mono detail, icon, word}] that light up one by one. For architecture, "what is
  inside X", parts of a product or stack.
- app: a phone running an app (app = screen title, e.g. "#weekend-trip") next to its server/database card (title,
  icon, label = status word), joined by a cable; items 3-5 messages or events [{label: sender or "", value: the short
  message text, word}] that appear in the phone and as new rows in the database. For anything a user does in an app.
- globe: places on a rotating planet joined by glowing arcs: items 2-4 places/servers [{label: place, value: short
  tag, icon, word}] + a metric card (title, value: a number from the script or 0, unit). For worldwide, network,
  distance, regions, global users.
- swarm: scale: hundreds of cells lighting up under a big counter. title, icon, value (a real number from the script,
  else a sensible round number only if the script says "millions/thousands"), unit, items 2-3 floating tags
  [{label, icon, word}]. For "many", growth, users, requests, data volume.
- journey: a request or process travelling through 3-4 stations top to bottom, each lighting up, with a live log:
  items [{label: station, value: what happens there (short mono text), icon, word}]. For "how it works", what
  happens when you click / send / open something.

Simple layouts (use for the rest):
- hook: the opening line or a big statement. lines (1-3 short lines, max 16 characters each) + accent (1 key word) +
  optional label (e.g. "AI NEWS", "CLAUDE CODE", "TUTORIAL") + optional icon.
- news: a release / announcement card. title (max 60 chars), source (e.g. "anthropic.com"), date (only if in the
  script), icon (logo of who released it), items: 2-3 short bullet facts [{label, word}].
- window: an app or settings screen being used. app (window title), items: 2-4 fields [{label, value, word}] typed in,
  plus optionally a final button {label, value: "@button", word} that the cursor clicks.
- terminal: commands being run. title ("terminal"), items: 2-6 lines [{label: the command or output, value: "out" for
  output lines, word}]. ONLY commands written in the voice-over or obviously generic ones (e.g. "npm install",
  "ollama run <model>" only if the script names it). Never invent flags or version numbers.
- code: a code or config file. file (e.g. "CLAUDE.md", "mcp.json", "app.py"), items: 3-8 short lines [{label, word}],
  hl: index of the line to highlight. Keep it illustrative and clearly simple; never fake a real product's API.
- chat: a prompt to an agent and its answer. app (e.g. "Claude Code", "Codex"), items: [{label: "You", value: prompt,
  word}, {label: agent name, value: short answer, word}].
- flow: a process or architecture, 2-4 nodes top to bottom (e.g. You → Agent → MCP server → GitHub). items [{icon, label,
  word}].
- table: a comparison or list of facts as a table. title, cols (2-3), items: rows [{label: "cell | cell | cell", word}],
  hl: highlighted row.
- versus: two tools or approaches side by side. left/right {icon, label, points: 2-3 short facts, word}. Fair, factual.
- stat: one number that matters (only real numbers from the script). value, prefix, suffix, unit (short label).
- logos: who or what is involved: 1-4 companies / tools. items [{icon: "logo:<Name>", label, word}].
- steps: a checklist or how-to, 2-5 short steps [{label, word}].
- cta: the final "Follow" line only.
Every scene may also have "tone": "dark" (always: the whole video stays on one dark green matte background, no light sections) and "accent": 1-2 key words from the piece (product names, numbers,
the one concept) that get framed in the captions.
Rules: start with hook (or news for an announcement), end with cta. Fill every scene: a rich layout always has its
full set of items (rig 4-6, app 3-5, globe 2-4, swarm 2-3, journey 3-4), each item landing on its own word. Never the same layout twice in a row. Prefer the
concrete software visuals (window, terminal, code, chat, flow, table) over text. Draw the explanation: at least one scene in
every three is a drawn diagram (flow, versus or steps) showing how the parts connect, and never more than two text-only
scenes in a row. Keep all on-screen text short. Icons: a
Lucide name (terminal, code, bot, workflow, git-branch, database, server, cloud, plug, key, shield-check, folder, file-code,
rocket, zap, cpu, brain-circuit, layers, gauge, users) or "logo:<Name>" (logo:Claude, logo:Anthropic, logo:OpenAI,
logo:Google, logo:Gemini, logo:xAI, logo:GitHub, logo:Cursor, logo:Ollama, logo:Python, logo:Docker, logo:Vercel ...).
Never imitate a real product's exact interface or show invented screenshots: windows are clean, generic mockups.

Return JSON {"track": [...], "scenes": [{"c": <piece number>, "t": 0, "layout": "...", "tone": "dark", "label": "",
"lines": [], "accent": [], "title": "", "source": "", "date": "", "app": "", "file": "", "icon": "", "items": [],
"cols": [], "hl": 0, "left": {}, "right": {}, "value": 0, "prefix": "", "suffix": "", "unit": ""}]}

PIECES (number, length, words):
%s"""


def _ask(ch, pics=None):
    prompt = PROMPT % beats.chunk_lines(ch)
    if gemini.has_key():
        try:
            raw = gemini.generate(prompt, 0.5, json_mode=True)
            return json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))
        except Exception:
            pass
    return llm.chat([{"role": "user", "content": prompt}], schema={"type": "object", "properties": {
        "track": {"type": "array", "items": {"type": "string"}}, "scenes": {"type": "array", "items": {"type": "object"}}},
        "required": ["scenes"]}, temperature=0.4, timeout=900)


_cut = grit._cut


def _short(text, n=16):
    return grit._short(text, n)


def plan(title, tj, imgs, project, env, step, target=None):
    """(accent, scenes, track) for the AutoEpisode composition, style 'build'."""
    sents = tj.get("sentences") or []
    step("Planning the builder-community scenes")
    grit.ensure_assets(project, env, step)
    ch = beats.chunks(sents, target or beats.TARGET, merge=True)
    track, items, missing = [], [], ch
    try:
        raw = beats.ask_all(_ask, ch, {}, not_cta="hook")
        track = [str(x).upper()[:14] for x in (raw.get("track") or [])][:6] if isinstance(raw, dict) else []
        items = raw.get("scenes") if isinstance(raw, dict) else None
        if not items:
            raise ValueError("empty plan")
        items, missing = beats.apply(items, ch, sents)
    except Exception as e:
        step("Scene plan fell back to the house layouts (%s)" % _cut(e, 60))
        items, missing = [], ch
    if not track:
        track = ["INTRO", "WHAT'S NEW", "HOW IT WORKS", "WHY IT MATTERS"]
    for c in missing:  # pieces the planner skipped
        items.append({"s": c["s"], "at": c["at"], "layout": "hook", "lines": [_short(c["text"])]})

    icon = lambda spec: grit.place_icon(project, spec or "sparkles", env, step)

    def its(x, n=6, with_icon=False):
        out = []
        for v in (x or [])[:n]:
            v = v if isinstance(v, dict) else {"label": str(v)}
            d = {"label": _cut(v.get("label") or "", 70), "value": _cut(v.get("value") or "", 160), "word": str(v.get("word") or "")}
            if with_icon:
                d["icon"] = icon(v.get("icon") or v.get("label"))
            out.append(d)
        return out

    def side(x):
        x = x if isinstance(x, dict) else {}
        return {"icon": icon(x.get("icon") or x.get("label")), "label": _cut(x.get("label") or "", 24),
                "points": [_cut(p, 48) for p in (x.get("points") or [])][:3], "word": str(x.get("word") or "")}

    order = lambda x: (int(x.get("s", 0) or 0), sents[int(x.get("s", 0) or 0)]["say"].find(x["at"]) if x.get("at") else -1)
    scenes, last, used, t_last = [], None, set(), 0
    for it in sorted([x for x in items if isinstance(x, dict) and str(x.get("s", "")).isdigit() and 0 <= int(x["s"]) < len(sents)], key=order):
        si = int(it["s"])
        at = str(it.get("at") or "").strip()
        if at and at.lower() not in sents[si]["say"].lower():
            at = ""
        key = (si, at.lower())
        if key in used or (not at and any(k[0] == si and not k[1] for k in used)):
            continue
        used.add(key)
        lay = it.get("layout") if it.get("layout") in LAYOUTS else "hook"
        if lay == last and lay != "cta":
            lay = "steps" if lay != "steps" and it.get("items") else "hook" if lay != "hook" else "logos" if it.get("items") else "hook"
        try:
            t = max(t_last, min(int(it.get("t") or 0), len(track) - 1))
        except (TypeError, ValueError):
            t = t_last
        t_last = t
        g = {"layout": lay, "tone": "dark", "t": t,
             "label": _cut(it.get("label") or "", 18), "lines": [_cut(l, 20) for l in (it.get("lines") or []) if str(l).strip()][:3],
             "accent": [_cut(a, 24) for a in (it.get("accent") or [])][:2]}
        if lay == "news":
            g.update({"title": str(it.get("title") or " ".join(g["lines"]) or _short(sents[si]["say"], 60))[:70],
                      "source": _cut(it.get("source") or "", 40), "date": _cut(it.get("date") or "", 20),
                      "icon": icon(it.get("icon")) if it.get("icon") else None, "items": its(it.get("items"), 3)})
        elif lay == "window":
            g.update({"app": _cut(it.get("app") or "app", 30), "items": its(it.get("items"), 5)})
        elif lay in ("terminal", "code"):
            g.update({"title": _cut(it.get("title") or "terminal", 30), "file": _cut(it.get("file") or "", 30),
                      "items": its(it.get("items"), 8 if lay == "code" else 6), "hl": int(it.get("hl") or 0) if str(it.get("hl") or "0").lstrip("-").isdigit() else 0})
        elif lay == "chat":
            g.update({"app": _cut(it.get("app") or "Agent", 24), "items": its(it.get("items"), 4)})
        elif lay in ("flow", "logos"):
            g["items"] = its(it.get("items"), 4, with_icon=True)
        elif lay in ("rig", "app", "globe", "swarm", "journey"):
            n_max = {"rig": 6, "app": 5, "globe": 4, "swarm": 3, "journey": 4}[lay]
            g["items"] = its(it.get("items"), n_max, with_icon=lay != "app")
            g.update({"title": _cut(it.get("title") or "", 26), "app": _cut(it.get("app") or "", 24), "unit": _cut(it.get("unit") or "", 30),
                      "label": _cut(it.get("label") or "", 18), "prefix": _cut(it.get("prefix") or "", 2), "suffix": _cut(it.get("suffix") or "", 3)})
            g["icon"] = icon(it.get("icon") or {"rig": "cpu", "app": "database", "globe": "globe", "swarm": "users", "journey": "workflow"}[lay])
            try:
                g["value"] = float(it.get("value") or 0)
            except (TypeError, ValueError):
                g["value"] = 0
            if len(g["items"]) < 2:  # a rich scene needs its parts; otherwise a simple card
                g = {"layout": "hook", "tone": "dark", "t": t, "lines": g["lines"] or [_short(sents[si]["say"])], "accent": g["accent"]}
        elif lay == "steps":
            g["items"] = its(it.get("items"), 5)
        elif lay == "table":
            g.update({"title": _cut(it.get("title") or "", 30), "cols": [_cut(c, 16) for c in (it.get("cols") or [])][:3],
                      "items": its(it.get("items"), 6), "hl": int(it.get("hl") or 0) if str(it.get("hl") or "0").lstrip("-").isdigit() else 0})
        elif lay == "versus":
            g.update({"left": side(it.get("left")), "right": side(it.get("right"))})
        elif lay == "stat":
            try:
                g["value"] = float(it.get("value") or 0)
            except (TypeError, ValueError):
                g["value"] = 0
            g.update({"prefix": _cut(it.get("prefix") or "", 2), "suffix": _cut(it.get("suffix") or "", 3), "unit": _cut(it.get("unit") or "", 30)})
            if not g["value"]:
                g = dict(g, layout="hook", lines=g["lines"] or [_short(sents[si]["say"])])
        if lay == "hook":
            if it.get("icon"):
                g["icon"] = icon(it.get("icon"))
            if not g["lines"]:
                g["lines"] = [_short(sents[si]["say"])]
        if g["layout"] in ("flow", "logos", "steps", "terminal", "code", "chat", "table") and not g.get("items"):
            g = {"layout": "hook", "tone": g["tone"], "t": t, "lines": g["lines"] or [_short(sents[si]["say"])], "accent": g["accent"]}
        sc = {"s": si, "beat": sents[si].get("beat", "story"), "kind": "build", "build": g}
        if at:
            sc["w"] = at
        scenes.append(sc)
        last = g["layout"]
    starts = {sc["s"] for sc in scenes}
    covered = set(starts)
    for c in ch:  # a piece that holds several short sentences covers all of them
        if c["s"] in starts:
            covered.update(range(c["s"], c.get("se", c["s"]) + 1))
    for i, st in enumerate(sents):  # every line gets at least one scene
        if i not in covered:
            scenes.append({"s": i, "beat": st.get("beat", "story"), "kind": "build",
                           "build": {"layout": "hook", "tone": "dark", "t": t_last, "lines": [_short(st["say"])], "accent": []}})
    scenes.sort(key=lambda sc: (sc["s"], 1 if sc.get("w") else 0))
    if scenes and sents and re.search(r"\b(follow|join)\b", sents[-1]["say"], re.I):  # the follow/join line is one ending scene
        lastl = [sc for sc in scenes if sc["s"] == len(sents) - 1]
        for sc in lastl[1:]:
            scenes.remove(sc)
        lastl[0]["build"] = {"layout": "cta", "tone": "dark", "t": len(track) - 1, "lines": [], "accent": []}
    from . import rules
    rules.end_scene_fix(scenes, "build", sents)  # the owner's ending setting
    for n, sc in enumerate(scenes, 1):
        sc["id"] = "s%d" % n
    return "#78977F", scenes, track
