"""Greenday designs each scene himself: Gemini picks animation components from the style library for every voice-over
line and writes a small Remotion scene for it. Each scene is type-checked and test-rendered; a scene that still fails
after one fix falls back to the built-in drawn scene, so a video always gets made."""
import json
import os
import re
import subprocess
import time

from . import gemini, store, stylelib

BATCH = 5            # scenes written per Gemini call
MAX_DOCS = 9000      # characters of component docs per batch

LOOKS = {  # the brand look every generated scene uses
    "grittech": {"bg": "#171C18", "ink": "#EEF2EA", "sub": "#9AA394", "accent": "#A6FF4D",
                 "font": "'JetBrains Mono', 'SF Mono', Menlo, monospace", "mood": "dark matte, embossed, techy, calm and premium"},
    "dcc": {"bg": "#0E0F13", "ink": "#FFFFFF", "sub": "#A3ACB9", "accent": "#FFD23F",
            "font": "'SF Pro Display', Inter, system-ui, sans-serif", "mood": "bold, punchy, comic timing, meme energy"},
    "legendopedia": {"bg": "#E4E5E8", "ink": "#1C1D21", "sub": "#6B717B", "accent": "",
                     "font": "'SF Pro Display', Inter, system-ui, sans-serif", "mood": "light matte, documentary, cinematic, respectful"},
}
DEFAULT_LOOK = LOOKS["legendopedia"]

RULES = """REMOTION RULES (the scene is rendered frame by frame, so these are hard rules):
- Animate ONLY from useCurrentFrame() with interpolate() (always extrapolateLeft/Right: 'clamp') or spring({frame, fps}).
- No CSS transitions/animations/keyframes, no setTimeout/setInterval, no useEffect/useState for motion, no Math.random()
  (use random('seed') from 'remotion'), no fetch, no external URLs, no window/document access.
- Use <AbsoluteFill>, <Img>, <Sequence> from 'remotion'. Pictures: only <Img src={img('keyword')!} /> when img() returns a value.
- Frame is 1080 × 1920 at 30 fps. The scene lasts `dur` frames; the key word is heard at frame `k`: land the main motion
  there. Everything must be readable by frame Math.min(k + 12, dur - 8). Don't fade out yourself (the cut does it).
- Paint the full background yourself first (bg colour or a library background). Keep all text inside x 64-920, y 220-1540.
- On-screen text: max 7 words, headline 90-140 px, labels 44-60 px, weight 700-800 for headlines, font = props.font.
- Show the IDEA of the sentence (a metaphor, a diagram, a number, a before/after, an object), not the whole sentence as
  subtitles. Each scene must look different from the one before it.
- Library components: import { Name } from '../lib/<import path>' exactly as listed, pass only props from their docs, and
  pass brand colours/font through their colour and font props (accent, ink, background, fontFamily, theme) when they have them.
  They are built for a 1280 × 720 stage: ALWAYS place each one inside <LibStage scale={..} top={..} font={font}> from
  '../genkit' (it centres the stage; width on screen = 1280 × scale, so scale ≤ 0.84 keeps it inside the frame; text
  components read best at 0.8-0.84 with large text props; you may stack two stages at different tops). To start one
  later, wrap it in <Sequence from={n} layout="none">. Never import anything else.
- Plain Remotion is often better than a library component: big kinetic words, a counter, an icon or object drawn with
  divs/SVG, a split before/after, arrows, a checklist, a picture with a slow push-in. Make it look designed, not default."""

TEMPLATE = """import React from 'react';
import { AbsoluteFill, Img, Sequence, interpolate, spring, useCurrentFrame, useVideoConfig, Easing, random } from 'remotion';
import { LibStage, type GenProps } from '../genkit';
// + any library imports from '../lib/...'

export const Scene: React.FC<GenProps> = ({ dur, k, say, words, bg, ink, sub, accent, font, img }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  ...
  return <AbsoluteFill style={{ background: bg }}>...</AbsoluteFill>;
};"""


def look_for(brand_id, accent):
    from . import store
    lk = dict(LOOKS.get(store.style_key(brand_id) if brand_id else "", None) or LOOKS.get(brand_id or "", DEFAULT_LOOK))
    if not lk["accent"]:
        lk["accent"] = accent
    return lk


def gen_dir(project):
    return os.path.join(project, "src", "videos", "auto", "gen")


def reset(project, slug=""):
    """No generated scenes for this render (the drawn scenes are used)."""
    d = gen_dir(project)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.startswith("S_") and f.endswith(".tsx"):
            os.remove(os.path.join(d, f))
    _write_index(project, slug, [])


def _write_index(project, slug, ids):
    lines = ["// Written by Greenday before each render. Empty = every scene uses the built-in drawn scenes.",
             "import React from 'react';", "import type { GenProps } from '../genkit';"]
    lines += ["import { Scene as %s } from './S_%s';" % (_var(i), i) for i in ids]
    lines += ["export const GEN_SLUG = %s;" % json.dumps(slug if ids else ""),
              "export const GEN: Record<string, React.FC<GenProps>> = {%s};" % ", ".join("%s: %s" % (json.dumps(i), _var(i)) for i in ids)]
    with open(os.path.join(gen_dir(project), "index.ts"), "w") as f:
        f.write("\n".join(lines) + "\n")


def _var(sid):
    return "S_" + re.sub(r"\W", "_", sid)


def _json(raw):
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", (raw or "").strip())
    try:
        return json.loads(raw)
    except ValueError:
        return json.loads(re.sub(r",\s*([}\]])", r"\1", raw))


def _code(raw):
    raw = (raw or "").strip()
    m = re.search(r"```(?:tsx|typescript|ts|jsx)?\s*\n(.*?)```", raw, re.S)
    return (m.group(1) if m else raw).strip() + "\n"


def scene_table(scenes, tj):
    """One row per scene: id, roughly when it plays, and the line spoken."""
    sents = tj.get("sentences") or []
    rows = []
    for i, sc in enumerate(scenes):
        st = sents[sc["s"]] if sc.get("s", 0) < len(sents) else {}
        start = st.get("start", 0)
        nxt = scenes[i + 1] if i + 1 < len(scenes) else None
        end = (sents[nxt["s"]].get("start", start + 3) if nxt and nxt.get("s", 0) < len(sents) and nxt["s"] != sc["s"]
               else st.get("end", start + 3))
        img = os.path.splitext(os.path.basename(sc.get("image") or ""))[0].lower()
        rows.append({"id": sc["id"], "seconds": round(max(0.6, end - start), 1), "say": st.get("say", ""),
                     "key": sc.get("key", ""), "share": nxt is not None and nxt.get("s") == sc.get("s"),
                     "title": [str(t) for t in (sc.get("title") or [])][:3], "accent": [str(t) for t in (sc.get("accent") or [])][:2],
                     "image": img, "cta": sc.get("kind") == "cta"})
    return rows


# ───────────── the two Gemini steps ─────────────

def pick(rows, title, brief, look, catalog, images, brand_name):
    """Step 1: for every line, the idea to show and which library components (if any) to build it from."""
    prompt = (
        "You are the motion designer for %s's vertical Reels. The whole video must look like ONE designed piece from the "
        "first frame to the last, in the brand's look (%s). The topic never changes the look: a boxing story or a "
        "politics story still looks like this brand, not like a sports promo or a news channel.\n"
        "First write the ART DIRECTION every scene will follow: background treatment, where headlines sit and their type "
        "treatment, how numbers and pictures are framed, one motion language (how things enter and land), and how the "
        "accent colour is used. Then, for each voice-over line, decide what the viewer SEES so the meaning lands "
        "instantly (variety in CONTENT: a number, a picture, a comparison, an object, a word), and pick 0-1 library "
        "components only if they can be fully recoloured to the brand (colour/background/font props) and fit the art "
        "direction. Use a picture (by name) when one fits the line.\n\n"
        "Return JSON: {\"art\": \"the art direction, 3-5 short lines\", \"scenes\": [{\"id\": \"<id>\", \"idea\": "
        "\"one sentence: what is on screen and how it moves\", \"components\": [\"<library id>\"], \"image\": "
        "\"<picture name or empty>\"}]}\n\n"
        "REEL: %s\nBRIEF (scenes notes may help):\n%s\n\nPICTURES AVAILABLE: %s\n\nLINES:\n%s\n\nLIBRARY (id | what it does):\n%s"
        % (brand_name, look["mood"], title, brief[:3500], ", ".join(i["name"] for i in images) or "(none)",
           "\n".join("%s (%.1fs, key word: %s): %s" % (r["id"], r["seconds"], r["key"] or "-", r["say"]) for r in rows),
           stylelib.index_text(catalog)))
    data = _json(gemini.generate(prompt, 0.6, json_mode=True, lite=True))
    known = {c["id"] for c in catalog}
    out = {"_art": str(data.get("art") or "")[:900]}
    for s in data.get("scenes") or []:
        if isinstance(s, dict) and s.get("id"):
            out[s["id"]] = {"idea": str(s.get("idea", ""))[:400], "image": str(s.get("image") or ""),
                            "components": [c for c in (s.get("components") or []) if c in known][:1]}
    return out


def write_batch(project, rows, plan, look, catalog, images, brand_name, reference=""):
    """Step 2: the code for a few scenes at once."""
    by_id = {c["id"]: c for c in catalog}
    used = []
    for r in rows:
        for cid in plan.get(r["id"], {}).get("components", []):
            if cid not in used:
                used.append(cid)
    docs, size = [], 0
    for cid in used:
        c = by_id[cid]
        d = stylelib.doc(project, cid)
        head = ("## %s\nimport { %s } from '../lib/%s';\n" % (cid, c["export"], c["import"])) if c.get("import") else "## %s\n" % cid
        chunk = head + d[: max(1200, min(4500, MAX_DOCS - size))]
        size += len(chunk)
        docs.append(chunk)
        if size >= MAX_DOCS:
            break
    prompt = (
        "Write one Remotion scene file per line below for %s's vertical Reel. Each file must follow this template "
        "(TypeScript/TSX, export exactly `Scene`):\n%s\n\n%s\n\nBRAND LOOK: bg %s, ink %s, sub %s, accent %s, font %s; mood: %s. "
        "The props carry these values: use the props, not hard-coded colours.\n%s"
        "PICTURES (use with img('name')): %s\n\n"
        "LINES:\n%s\n\nCOMPONENT DOCS:\n%s\n\n"
        "Return JSON: {\"files\": {\"<id>\": \"<the whole .tsx file>\"}}"
        % (brand_name, TEMPLATE, RULES, look["bg"], look["ink"], look["sub"], look["accent"], look["font"], look["mood"],
           "ART DIRECTION (every scene follows it exactly, so the video looks like one piece):\n" + (plan.get("_art") or
           "Brand background, headline top-left at y 260, accent underline that sweeps in, pictures in large rounded frames "
           "with a slow push-in, everything enters with a short rise + fade on the same easing.") + "\n" +
           (("REFERENCE SCENE already made for this video — match its background, type sizes, positions, easing and accent "
             "use (new content, same design system):\n" + reference[:3500] + "\n") if reference else ""),
           ", ".join(i["name"] for i in images) or "(none)",
           "\n".join("- %s · %.1f s · key word '%s' · says: \"%s\"\n  idea: %s\n  components: %s%s" % (
               r["id"], r["seconds"], r["key"] or "-", r["say"], plan.get(r["id"], {}).get("idea", "(your call)"),
               ", ".join(plan.get(r["id"], {}).get("components", [])) or "(none: build it with plain Remotion)",
               ("\n  picture: " + plan[r["id"]]["image"]) if plan.get(r["id"], {}).get("image") else "") for r in rows),
           "\n\n".join(docs) or "(none)"))
    data = _json(gemini.generate(prompt, 0.35, json_mode=True, lite=True))
    files = data.get("files") if isinstance(data, dict) else None
    return {k: _code(v) for k, v in (files or {}).items() if isinstance(v, str) and "export const Scene" in v}


TEMPLATE_SCENE = """import React from 'react';
import { AbsoluteFill, Easing, Img, interpolate, useCurrentFrame } from 'remotion';
import type { GenProps } from '../genkit';
// The house scene: used for any line Greenday's designs didn't cover, so the whole video keeps one look.
const LINES: string[] = __LINES__;
const ACCENT_WORDS: string[] = __ACCENT__;
const PICTURE = __IMAGE__;
const IS_CTA = __CTA__;
const E = Easing.bezier(0.16, 1, 0.3, 1);
export const Scene: React.FC<GenProps> = ({ dur, k, bg, ink, sub, accent, font, img }) => {
  const f = useCurrentFrame();
  const pic = PICTURE ? img(PICTURE) : undefined;
  const land = Math.min(Math.max(4, k), Math.max(6, dur - 14));
  const sweep = interpolate(f, [land, land + 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: E });
  const size = LINES.join(' ').length > 26 ? 92 : 118;
  const top = pic ? 250 : 640;
  return (
    <AbsoluteFill style={{ background: bg }}>
      {pic ? (
        <div style={{ position: 'absolute', left: 64, top: top + LINES.length * size * 1.08 + 70, width: 952, height: 760, borderRadius: 44,
          overflow: 'hidden', boxShadow: '0 30px 80px rgba(0,0,0,0.28)',
          opacity: interpolate(f, [2, 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }),
          transform: `translateY(${interpolate(f, [2, 14], [60, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: E })}px)` }}>
          <Img src={pic} style={{ width: '100%', height: '100%', objectFit: 'cover',
            transform: `scale(${interpolate(f, [0, dur], [1.0, 1.08], { extrapolateRight: 'clamp' })})` }} />
        </div>
      ) : null}
      <div style={{ position: 'absolute', left: 72, top, width: 900, fontFamily: font }}>
        {LINES.map((line, i) => {
          const t = interpolate(f, [i * 4, i * 4 + 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: E });
          return (
            <div key={i} style={{ fontSize: size, fontWeight: 800, lineHeight: 1.08, letterSpacing: '-0.02em', color: ink,
              opacity: t, transform: `translateY(${(1 - t) * 40}px)` }}>
              {line.split(' ').map((w, j) => {
                const hot = ACCENT_WORDS.some((a) => a && w.toLowerCase().replace(/[^a-z0-9]/g, '') === a.toLowerCase().replace(/[^a-z0-9]/g, ''));
                return <span key={j} style={{ color: hot ? accent : ink, position: 'relative' }}>{w}{hot ? (
                  <span style={{ position: 'absolute', left: 0, bottom: -6, height: 10, borderRadius: 5, background: accent, width: `${sweep * 100}%` }} />) : null}{' '}</span>;
              })}
            </div>
          );
        })}
        {IS_CTA ? <div style={{ marginTop: 40, display: 'inline-block', padding: '18px 44px', borderRadius: 999, background: accent,
          color: bg, fontSize: 52, fontWeight: 800, opacity: sweep, transform: `scale(${0.9 + 0.1 * sweep})` }}>Follow</div> : null}
      </div>
      <div style={{ position: 'absolute', left: 72, top: top - 40, width: 120 * sweep, height: 8, borderRadius: 4, background: accent, opacity: 0.9 }} />
      <div style={{ position: 'absolute', right: 72, bottom: 420, color: sub, fontFamily: font, fontSize: 30, fontWeight: 600, opacity: 0 }}>.</div>
    </AbsoluteFill>
  );
};
"""


def template_code(row):
    """The house scene for a line: its headline words (accent on the key word) and its picture, in the brand look."""
    lines = [l for l in (row.get("title") or []) if l.strip()]
    if not lines:
        words = [w for w in re.findall(r"[A-Za-z0-9'’-]+", row.get("say", ""))][:6]
        lines = [" ".join(words[:3]), " ".join(words[3:6])] if len(words) > 3 else [" ".join(words) or "…"]
        lines = [l for l in lines if l]
    accent = row.get("accent") or ([row["key"].split()[0]] if row.get("key") else [])
    return (TEMPLATE_SCENE.replace("__LINES__", json.dumps(lines[:3])).replace("__ACCENT__", json.dumps(accent[:2]))
            .replace("__IMAGE__", json.dumps(row.get("image") or "")).replace("__CTA__", "true" if row.get("cta") else "false"))


def fix(code, errors, rows_by_id, sid):
    prompt = ("This Remotion scene file fails. Fix it and return only the whole corrected .tsx file in one ```tsx block.\n"
              "Keep `export const Scene: React.FC<GenProps>` and the imports' paths. If a library component's props are the "
              "problem, drop that component and build the motion with plain Remotion instead.\n\n%s\n\nLINE: %s\n\nERRORS:\n%s"
              "\n\nFILE:\n%s" % (RULES, rows_by_id.get(sid, {}).get("say", ""), errors[:2500], code))
    return _code(gemini.generate(prompt, 0.3, lite=True))


# ───────────── checks ─────────────

def _safe_static(code):
    """Refuse code that reaches outside the scene (network, files, other modules)."""
    bad = re.search(r"\b(fetch|XMLHttpRequest|WebSocket|eval|Function\(|require\(|process\.|window\.|document\.|localStorage)\b", code)
    if bad:
        return "uses %s" % bad.group(1)
    for spec in re.findall(r"""from\s+['"]([^'"]+)['"]""", code):
        if not (spec in ("react", "remotion") or spec == "../genkit" or spec.startswith("../lib/")):
            return "imports %s" % spec
        if ".." in spec[len("../lib/"):] if spec.startswith("../lib/") else False:
            return "imports %s" % spec
    return ""


def typecheck(project, env, ids):
    """tsc on the generated files only → {scene id: errors}."""
    cfg = os.path.join(project, "tsconfig.gen.json")
    json.dump({"extends": "./tsconfig.json", "compilerOptions": {"noEmit": True, "skipLibCheck": True},
               "files": ["src/videos/auto/gen/S_%s.tsx" % i for i in ids], "include": []}, open(cfg, "w"))
    p = subprocess.run(["npx", "tsc", "-p", "tsconfig.gen.json"], cwd=project, env=env, capture_output=True, text=True, timeout=600)
    errs = {}
    for line in (p.stdout + p.stderr).splitlines():
        m = re.match(r"src/videos/auto/gen/S_(.+?)\.tsx\(\d+,\d+\): error (.+)", line)
        if m:
            errs.setdefault(m.group(1), []).append(line.split(": error ", 1)[-1][:300])
    return {k: "\n".join(v[:8]) for k, v in errs.items()}


STILLS_JS = r"""
const {bundle} = require('@remotion/bundler');
const {renderStill, selectComposition} = require('@remotion/renderer');
const path = require('path');
(async () => {
  const [outDir, framesJson, browser] = process.argv.slice(2);
  const frames = JSON.parse(framesJson);
  const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
  const inputProps = {strictGen: true};
  const opts = browser ? {browserExecutable: browser} : {};
  const composition = await selectComposition({serveUrl, id: 'AutoEpisode', inputProps, ...opts});
  const result = {};
  for (const [id, frame] of Object.entries(frames)) {
    try {
      await renderStill({serveUrl, composition, frame, inputProps, output: path.join(outDir, id + '.jpg'), imageFormat: 'jpeg',
                         jpegQuality: 70, scale: 0.5, timeoutInMilliseconds: 60000, ...opts});
      result[id] = 'ok';
    } catch (e) { result[id] = String((e && e.message) || e).slice(0, 600); }
  }
  console.log('STILLS_RESULT ' + JSON.stringify(result));
})().catch((e) => { console.log('STILLS_FATAL ' + String((e && e.message) || e).slice(0, 1500)); process.exit(1); });
"""


def stills(project, env, frames, out_dir):
    """Bundle once, render one still per generated scene with strict checks → {id: 'ok' | error}."""
    os.makedirs(out_dir, exist_ok=True)
    script = os.path.join(project, "scripts", "gen_stills.cjs")
    with open(script, "w") as f:
        f.write(STILLS_JS)
    p = subprocess.run(["node", script, out_dir, json.dumps(frames), os.environ.get("GRIT_BROWSER", "")],
                       cwd=project, env=env, capture_output=True, text=True, timeout=1800)
    m = re.search(r"STILLS_RESULT (\{.*\})", p.stdout)
    if not m:
        fatal = re.search(r"STILLS_FATAL (.*)", p.stdout + p.stderr, re.S)
        raise RuntimeError((fatal.group(1) if fatal else (p.stdout + p.stderr)[-800:]).strip())
    return json.loads(m.group(1))


def scene_frames(project, env, slug):
    """Each scene's middle frame, read from the real cut table (Remotion computes it from the timings)."""
    p = subprocess.run(["npx", "tsx", "scripts/cuts.ts"], cwd=project, env=env, capture_output=True, text=True, timeout=300)
    m = re.search(r"CUTS (\[.*\])", p.stdout)
    if not m:
        raise RuntimeError("couldn't read the scene timings: " + (p.stderr or p.stdout)[-300:])
    return {s["id"]: s for s in json.loads(m.group(1))}


# ───────────── the whole step ─────────────

def design(project, env, slug, title, brief, scenes, tj, images, look, brand_name, step, notes_dir):
    """Write, check and keep the scenes Greenday designs. Returns (ids kept, report lines)."""
    reset(project, slug)
    if not gemini.has_key() or not store.settings().get("custom_scenes", True):
        return [], []
    catalog = stylelib.load_catalog(project)
    rows = scene_table(scenes, tj)
    rows = [r for r in rows if r["say"]]
    if not rows:
        return [], []
    report = []
    step("Designing %d scenes with Gemini (%d library components to choose from)" % (len(rows), len(catalog)))
    try:
        plan = pick(rows, title, brief, look, catalog, images, brand_name)
    except Exception as e:
        plan = {}
        report.append("⚠️ Scene plan failed (%s); writing them without the library." % str(e)[:80])
    codes = {}
    for b in range(0, len(rows), BATCH):
        part = rows[b:b + BATCH]
        step("Writing scenes %d-%d of %d" % (b + 1, b + len(part), len(rows)))
        reference = next((codes[r["id"]] for r in rows if r["id"] in codes), "")  # later batches match the first scene
        for attempt in range(2):
            try:
                codes.update(write_batch(project, part, plan, look, catalog, images, brand_name, reference))
                break
            except Exception as e:
                if attempt:
                    report.append("⚠️ Scenes %d-%d: %s" % (b + 1, b + len(part), str(e)[:80]))
                time.sleep(3)
    rows_by_id = {r["id"]: r for r in rows}
    d = gen_dir(project)
    designed = set(codes)
    for r in rows:  # every line without a design gets the house scene, so the look never switches mid-video
        if r["id"] not in codes:
            codes[r["id"]] = template_code(r)
    for sid, code in list(codes.items()):
        if sid not in rows_by_id or _safe_static(code):
            report.append("⚠️ %s dropped: %s" % (sid, _safe_static(code) or "unknown scene"))
            codes.pop(sid)
            continue
        with open(os.path.join(d, "S_%s.tsx" % sid), "w") as f:
            f.write(code)
    if not codes:
        reset(project, slug)
        return [], report + ["⚠️ No designed scenes came back; the built-in scenes are used."]

    # 1) types: one fix round, then drop what still fails
    step("Checking the scene code")
    errs = typecheck(project, env, list(codes))
    for sid, e in errs.items():
        try:
            new = fix(codes[sid], e, rows_by_id, sid)
            if not _safe_static(new):
                codes[sid] = new
                open(os.path.join(d, "S_%s.tsx" % sid), "w").write(new)
        except Exception:
            pass
    if errs:
        errs = typecheck(project, env, list(codes))
    for sid in list(errs):
        report.append("↩️ %s: code didn't compile, used the house scene" % sid)
        codes[sid] = template_code(rows_by_id[sid])
        designed.discard(sid)
        open(os.path.join(d, "S_%s.tsx" % sid), "w").write(codes[sid])
    if errs:
        for sid in typecheck(project, env, list(errs)):  # even the house scene failed: drawn scene
            codes.pop(sid, None)
            os.remove(os.path.join(d, "S_%s.tsx" % sid))
    _write_index(project, slug, list(codes))
    if not codes:
        return [], report

    # 2) test stills (strict): one fix round for scenes that crash, then drop
    step("Test-rendering one frame of each designed scene")
    prev = os.path.join(notes_dir, "scenes")
    for attempt in range(2):
        try:
            cuts = scene_frames(project, env, slug)
            frames = {sid: cuts[sid]["from"] + max(1, min(cuts[sid]["dur"] - 2, int(cuts[sid]["dur"] * 0.7))) for sid in codes if sid in cuts}
            res = stills(project, env, frames, prev)
        except Exception as e:
            report.append("⚠️ Couldn't test-render the scenes (%s); they keep the drawn scene as a safety net." % str(e)[:120])
            break
        bad = {sid: r for sid, r in res.items() if r != "ok"}
        if not bad:
            break
        for sid, e in bad.items():
            if attempt == 0:
                try:
                    new = fix(codes[sid], "Runtime error while rendering:\n" + e, rows_by_id, sid)
                    if not _safe_static(new) and not typecheck_one(project, env, sid, new):
                        codes[sid] = new
                        continue
                except Exception:
                    pass
            p = os.path.join(d, "S_%s.tsx" % sid)
            if sid in designed:  # a designed scene that crashes: the house scene takes its place
                report.append("↩️ %s: crashed when rendered, used the house scene" % sid)
                codes[sid] = template_code(rows_by_id[sid])
                designed.discard(sid)
                open(p, "w").write(codes[sid])
                continue
            report.append("↩️ %s: crashed when rendered, used the drawn scene" % sid)
            codes.pop(sid, None)
            if os.path.exists(p):
                os.remove(p)
        _write_index(project, slug, list(codes))
        if not codes:
            break
    # keep a copy of the scene code with the reel
    keep = os.path.join(notes_dir, "scene code")
    os.makedirs(keep, exist_ok=True)
    for sid, code in codes.items():
        open(os.path.join(keep, "S_%s.tsx" % sid), "w").write(code)
    with open(os.path.join(notes_dir, "scene plan.json"), "w") as f:
        json.dump({"plan": plan, "kept": list(codes)}, f, indent=1, ensure_ascii=False)
    used = sorted({c for sid in codes for c in plan.get(sid, {}).get("components", [])})
    report.insert(0, "🎨 %d of %d scenes designed by Greenday, the rest in the same house look%s." % (len(designed & set(codes)), len(rows),
                                                                      (" (library: %s)" % ", ".join(used[:8])) if used else ""))
    return list(codes), report


def typecheck_one(project, env, sid, code):
    path = os.path.join(gen_dir(project), "S_%s.tsx" % sid)
    old = open(path).read() if os.path.exists(path) else None
    open(path, "w").write(code)
    e = typecheck(project, env, [sid]).get(sid, "")
    if e and old is not None:
        open(path, "w").write(old)
    return e
