"""the owner's standing rules, in plain English, editable in the app (Rules tab) or by telling GRIT in chat
("remove the CTA at the end of the video from now on", "change the ending to: call us on ...").

data/rules.json:
  rules   [{id, scope, text, added}]  scope = "all" | "brand:<id>" | "bot:<id>"
  endings {brand id or "*": {"mode": "off" | "custom", "text": "...", "button": "..."}}   (missing = the brand's default)

Every AI call made for a bot (writers, planners, research, the video editor, chat) gets the rules that apply to it added
to its instructions, marked as overriding anything else. The ending line is also a real setting, because the video code
adds and draws the ending itself (it would come back otherwise)."""
import json
import re
import threading
import time
from contextlib import contextmanager

from . import store

MARK = "STANDING RULES FROM THE OWNER"
_local = threading.local()
_lock = threading.Lock()


def data():
    d = store.load("rules", {})
    d.setdefault("rules", [])
    d.setdefault("endings", {})
    return d


def save(d):
    with _lock:
        store.save("rules", d)


# ── who the current AI call is working for (set when a bot starts its work) ──
def set_scope(brand=None, bot=None):
    _local.brand, _local.bot = brand or None, bot or None


def scope():
    return getattr(_local, "brand", None), getattr(_local, "bot", None)


@contextmanager
def quiet():
    """AI calls that must not see the rules (e.g. the one that edits them)."""
    old = getattr(_local, "off", False)
    _local.off = True
    try:
        yield
    finally:
        _local.off = old


def applicable(brand=None, bot=None):
    d = data()
    keys = {"all"} | ({"brand:" + brand} if brand else set()) | ({"bot:" + bot} if bot else set())
    return [r for r in d["rules"] if r.get("scope", "all") in keys and (r.get("text") or "").strip()]


def block(brand=None, bot=None):
    """The rules text added to an AI call, or '' when there are none."""
    if brand is None and bot is None:
        brand, bot = scope()
    lines = ["- " + r["text"].strip() for r in applicable(brand, bot)]
    e = ending(brand)
    if e and e.get("mode") == "off":
        lines.append("- No call to action at the end of videos or scripts (no 'follow', 'join', 'subscribe' or similar "
                     "closing line): finish on the last real point.")
    elif e and e.get("mode") == "custom" and e.get("text"):
        lines.append("- The closing call to action of every video or script is exactly: \"%s\" (never another one)." % e["text"])
    if not lines:
        return ""
    return ("\n\n%s (always follow these; they override anything above that disagrees):\n%s\n" % (MARK, "\n".join(lines)))


ENDING_PATTERNS = [r"'Join the Claude, Codex, Antigravity and Grok Build group to build with AI\.?'",
                   r"\"Join the Claude, Codex, Antigravity and Grok Build group to build with AI\.?\"",
                   r"'(?:Follow|Subscribe to) [^'\n]{1,70}'", r"\"(?:Follow|Subscribe to) [^\"\n]{1,70}\"",
                   r"\"Follow / visit grittech\.io\"", r"\"Join the group\"", r"\"Follow Legendopedia\""]


def rewrite_endings(text, brand=None):
    """The built-in instructions name each brand's ending line; swap them for the owner's ending setting."""
    if brand is None:
        brand = scope()[0]
    e = ending(brand)
    if not e or not isinstance(text, str):
        return text
    new = "(no call to action: finish on the last real point)" if e.get("mode") == "off" else "'%s'" % e.get("text", "")
    for p in ENDING_PATTERNS:
        text = re.sub(p, lambda m: new, text)
    return text


def add_to_prompt(prompt):
    if getattr(_local, "off", False) or not isinstance(prompt, str) or MARK in prompt:
        return prompt
    try:
        return rewrite_endings(prompt) + block()
    except Exception:
        return prompt


def add_to_messages(messages):
    if getattr(_local, "off", False) or not messages:
        return messages
    try:
        b = block()
        if not b or any(MARK in (m.get("content") or "") for m in messages if isinstance(m.get("content"), str)):
            return messages
        out = [dict(m, content=rewrite_endings(m["content"])) if isinstance(m.get("content"), str) else dict(m) for m in messages]
        sys_i = next((i for i, m in enumerate(out) if m.get("role") == "system"), None)
        if sys_i is None:
            out.insert(0, {"role": "system", "content": b.strip()})
        else:
            out[sys_i]["content"] = (out[sys_i].get("content") or "") + b
        return out
    except Exception:
        return messages


# ── the ending line (call to action) ──
def ending(brand=None):
    """None = the brand's normal ending; {"mode": "off"} = no ending; {"mode": "custom", "text", "button"}."""
    e = data()["endings"]
    return e.get(brand or "") or e.get("*")


def ending_line(brand, default):
    """The closing sentence to use: '' when the ending is switched off, the custom one, or the default."""
    e = ending(brand)
    if not e:
        return default
    if e.get("mode") == "off":
        return ""
    return e.get("text") or default


def ending_off(brand):
    e = ending(brand)
    return bool(e and e.get("mode") == "off")


def ending_custom(brand):
    e = ending(brand)
    return e if e and e.get("mode") == "custom" and e.get("text") else None


def is_ending_sentence(say, brand):
    """Does this spoken line look like the closing call to action?"""
    c = ending_custom(brand)
    if c and say.strip().lower().rstrip(".!") == c["text"].strip().lower().rstrip(".!"):
        return True
    return bool(re.search(r"\b(follow|join|subscribe)\b[^.!?]{0,60}\b(for more|group|channel|page|us|me|to build|legendopedia|"
                          r"grittech|club|community)\b", say or "", re.I))


def end_scene_fix(scenes, key, sents=None):
    """After a style planner: an ending scene the rules don't allow becomes an ordinary scene; a custom ending carries
    its text and button. key = the scene field holding the layout (build / grit / legend)."""
    brand = scope()[0]
    for sc in scenes:
        g = sc.get(key) or {}
        if g.get("layout") != "cta":
            continue
        if ending_off(brand):
            g["layout"] = "title" if key == "legend" else "hook"
            say = (sents[sc["s"]]["say"] if sents and 0 <= sc.get("s", -1) < len(sents) else "")
            g["lines"] = g.get("lines") or ([say[:18].rsplit(" ", 1)[0] if len(say) > 18 else say] if say else [])
        elif ending_custom(brand):
            e = ending_custom(brand)
            g["custom"] = {"text": e["text"], "button": e.get("button") or ""}
            if key in ("grit", "legend"):  # these end screens show their headline lines: use the ending text
                words, lines, cur = e["text"].split(), [], ""
                for w in words:
                    if len(cur) + len(w) + 1 > 18 and cur:
                        lines.append(cur); cur = w
                    else:
                        cur = (cur + " " + w).strip()
                lines.append(cur)
                g["lines"] = lines[:3]
    return scenes


# ── changing the rules from chat ──
WANTS = re.compile(r"\b(from now on|going forward|from today|in future|in the future|always|never|don'?t ever|no more|"
                   r"stop (adding|putting|using|making|showing|writing|saying)|change the (cta|ending|call to action|rule)|"
                   r"remove the (cta|ending|call to action)|(add|remove|delete|change|update|edit|show|list) (a |my |the |all )?rules?|"
                   r"my rules|new rule|every time)\b", re.I)


def wants_change(text):
    t = text or ""
    return bool(WANTS.search(t)) and not re.search(r"^\s*(what|why|how|can|could|is|are|does|do)\b.*\?\s*$", t, re.I)


def summary():
    d = data()
    out = []
    names = {b["id"]: b["name"] for b in store.brands()}
    bots = {b["id"]: b["name"] for b in store.bots()}
    label = lambda s: ("Everything" if s == "all" else names.get(s[6:], s[6:]) if s.startswith("brand:")
                       else bots.get(s[4:], s[4:]) if s.startswith("bot:") else s)
    for r in d["rules"]:
        out.append("• [%s] %s" % (label(r.get("scope", "all")), r["text"]))
    for k, e in d["endings"].items():
        who = "every brand" if k == "*" else names.get(k, k)
        out.append("• [Ending, %s] %s" % (who, "none (switched off)" if e.get("mode") == "off" else "\"%s\"" % e.get("text", "")))
    return "\n".join(out) if out else "No rules yet. Tell me one, e.g. \"from now on, no call to action at the end of videos\"."


def _ask(prompt):
    from . import gemini, groq, llm
    with quiet():
        for fn in (lambda: groq.generate(prompt, 0.2, json_mode=True) if groq.available() else None,
                   lambda: gemini.generate(prompt, 0.2, json_mode=True) if gemini.has_key() else None):
            try:
                raw = fn()
                if raw:
                    raw = raw.strip()
                    return json.loads(raw[raw.find("{"): raw.rfind("}") + 1])
            except Exception:
                pass
        return llm.chat([{"role": "user", "content": prompt}], schema={"type": "object"}, temperature=0.2, timeout=300)


PROMPT = """You manage the standing rules of AI Office, the owner's AI team app. Turn his message into rule changes.

BRANDS (id: name): %s
TEAM (id: name, job): %s
CURRENT RULES (id, scope, text):
%s
CURRENT ENDINGS (call to action at the end of videos/scripts; missing = each brand's own default ending): %s

HIS MESSAGE: %s

Return JSON:
{"ops": [{"op": "add"|"remove"|"replace", "id": "<rule id for remove/replace>", "scope": "all"|"brand:<id>"|"bot:<id>",
          "text": "<the rule, one clear plain-English instruction to the bots, for add/replace>"}],
 "ending": null | {"brand": "*"|"<brand id>", "mode": "off"|"custom"|"default", "text": "<exact closing sentence for custom>",
                   "button": "<2-3 word button label for the end screen, e.g. 'Call now'>"},
 "show": true|false,
 "reply": "<one or two short sentences telling the owner exactly what changed>"}

Notes:
- Anything about the call to action / CTA / ending line / "join the group" / "follow" line at the end goes in "ending",
  not in ops. "remove the CTA" = mode off. "change the CTA to call" = mode custom with a natural closing sentence (if he
  gave no number or details, write a general one like "Call us today to get started.", and say so in the reply).
  "put the CTA back" = mode default. Brand "*" unless he names a brand or a bot that works for one brand.
- Scope: a brand if he names one, a bot if he names a team member, else "all".
- Removing or changing a rule: use the existing rule's id. Don't duplicate a rule that already exists.
- If he only asks to see his rules, return no ops, ending null and show true.
- Keep his meaning exactly; never add rules he didn't ask for."""


def change(text):
    """Apply a plain-English rule change; returns what to tell the owner."""
    d = data()
    brands = ", ".join("%s: %s" % (b["id"], b["name"]) for b in store.brands()) or "(none)"
    team = ", ".join("%s: %s (%s)" % (b["id"], b["name"], (b.get("role") or b.get("tool") or "")[:40]) for b in store.bots()) or "(none)"
    cur = "\n".join("%s | %s | %s" % (r["id"], r.get("scope", "all"), r["text"]) for r in d["rules"]) or "(none)"
    plan = _ask(PROMPT % (brands, team, cur, json.dumps(d["endings"]), text)) or {}
    changed = False
    for op in plan.get("ops") or []:
        kind, rid = op.get("op"), op.get("id")
        sc = op.get("scope") or "all"
        if not re.match(r"^(all|brand:\S+|bot:\S+)$", sc):
            sc = "all"
        if kind == "remove":
            before = len(d["rules"])
            d["rules"] = [r for r in d["rules"] if r["id"] != rid]
            changed |= len(d["rules"]) != before
        elif kind == "replace" and op.get("text"):
            for r in d["rules"]:
                if r["id"] == rid:
                    r.update(text=op["text"].strip(), scope=sc)
                    changed = True
        elif kind == "add" and (op.get("text") or "").strip():
            d["rules"].append({"id": store.new_id("rule"), "scope": sc, "text": op["text"].strip(), "added": time.strftime("%Y-%m-%d")})
            changed = True
    e = plan.get("ending")
    if isinstance(e, dict) and e.get("mode") in ("off", "custom", "default"):
        key = e.get("brand") or "*"
        if e["mode"] == "default":
            d["endings"].pop(key, None)
            if key == "*":
                d["endings"] = {}
        elif e["mode"] == "off" or (e.get("text") or "").strip():
            d["endings"][key] = {"mode": e["mode"], "text": (e.get("text") or "").strip(),
                                 "button": (e.get("button") or "").strip()[:24]}
        changed = True
    if changed:
        save(d)
    reply = (plan.get("reply") or "").strip()
    if plan.get("show") and not changed:
        return "Your rules:\n" + summary()
    if not changed:
        return reply or "I couldn't tell which rule to change. Try e.g. \"from now on, no call to action at the end of videos\"."
    return (reply or "Done.") + " You can see and edit all rules in the Rules tab."
