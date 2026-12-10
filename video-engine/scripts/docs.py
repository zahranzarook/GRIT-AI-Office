#!/usr/bin/env python3
"""python3 scripts/docs.py <slug> <video-folder> <stories.json>
Writes out/<slug>/script.md and out/<slug>/storyboard.md from the real timing table, voice timings and cue list.
Optional out/<slug>/scenes.json (you write it): [{"id": "hook", "visual": "...", "animation": "...", "text": "on-screen text"}, ...]"""
import json, math, os, re, sys
slug, folder, stories_path = sys.argv[1:4]; FPS = 30; D = f'out/{slug}/'
t = json.load(open(D + 'voice.timings.json')); cues = json.load(open(D + 'cues.json'))['cues']
stories = json.load(open(stories_path))[slug]
meta = {m['id']: m for m in json.load(open(D + 'scenes.json'))} if os.path.exists(D + 'scenes.json') else {}
src = open(os.path.join(folder, 'timing.ts')).read()
defs = [(a, int(b), c) for a, b, c in re.findall(r"\{ id: '(\w+)', s: (\d+), beat: '([^']+)'", src)]
total = math.ceil(t['duration'] * FPS) + 15; sf = lambda i: round(t['sentences'][i]['start'] * FPS)
frm = [0 if k == 0 else sf(d[1]) for k, d in enumerate(defs)]; end = frm[1:] + [total]
words = sum(len(s['say'].split()) for s in stories['sentences'])
sc = f"# {stories.get('title', slug)} — voiceover script\n\n**Word count:** {words} · **Voiceover length:** {t['duration']:.1f} s (engine: {t.get('engine', '?')})\n\n"
for b in ['hook', 'context', 'reveal', 'demo', 'numbers', 'why', 'catch', 'cta']:
    ls = [s.get('show', s['say']) for s in stories['sentences'] if s['beat'] == b]
    if ls: sc += f"**{b.capitalize()}**  \n" + ' '.join(ls) + "\n\n"
open(D + 'script.md', 'w').write(sc)
sb = f"# {stories.get('title', slug)} — storyboard\n\n1080×1920 · 30 fps · {total} frames ({total / FPS:.2f} s)\n\n| Scene | Frames | Voiceover line | Visual | Animation | On-screen text | Transition | SFX cues (frame: file) |\n|---|---|---|---|---|---|---|---|\n"
for k, (sid, si, beat) in enumerate(defs):
    last = defs[k + 1][1] - 1 if k + 1 < len(defs) else len(t['sentences']) - 1
    vo = ' '.join(t['sentences'][i]['say'] for i in range(si, last + 1)); m = meta.get(sid, {})
    cs = ', '.join(f"{c['frame']}:{c['file']}" for c in cues if frm[k] - 6 <= c['frame'] < end[k] - 6)
    tr = 'fade-in 8f' if k == 0 else 'fade + 3% scale exit 10f / fade-in 8f, whoosh 5f before cut'
    sb += f"| {k + 1}. {sid} ({beat}) | {frm[k]}–{end[k] - 1} ({(end[k] - frm[k]) / FPS:.1f}s) | {vo} | {m.get('visual', '—')} | {m.get('animation', '—')} | {m.get('text', '—')} | {tr} | {cs} |\n"
open(D + 'storyboard.md', 'w').write(sb); print(f'script.md + storyboard.md written ({len(defs)} scenes, {total} frames)')
