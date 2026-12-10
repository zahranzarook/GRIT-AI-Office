#!/usr/bin/env python3
"""Time a USER-SUPPLIED voiceover.

  python3 scripts/align_voiceover.py <audio file> <stories.json> <slug>          # script known: align sentences to the recording
  python3 scripts/align_voiceover.py <audio file> --auto <slug> [--gap 0.4]      # no script: cut the recording at pauses

Writes public/voice/<slug>.wav (24 kHz mono) and out/<slug>/voice.timings.json (same format tts.py writes), so everything
downstream (timing.ts, cues, mix, master) is identical to the generated-voice path.

How it works: speech/silence detection (20 ms RMS), then every pause >= 0.15 s is a candidate sentence boundary. With a script,
the N-1 boundaries are chosen by dynamic programming so each sentence ends near where its share of the text (by character count)
says it should, preferring longer pauses. This is accurate for normal pacing; the report prints a per-sentence confidence.
Without a script (--auto) every pause >= --gap becomes a boundary and the segments are named 'segment 1..n': Claude cannot hear,
so it must take the on-screen words from the user's topic/notes instead (say so in the final report).
Optional --asr tries faster-whisper (needs internet to download a model) to transcribe when no script exists."""
import argparse, json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument('audio'); ap.add_argument('stories', nargs='?'); ap.add_argument('slug', nargs='?')
ap.add_argument('--auto', action='store_true'); ap.add_argument('--gap', type=float, default=0.4); ap.add_argument('--asr', action='store_true')
a = ap.parse_intermixed_args()
if a.auto and a.stories and not a.slug: a.slug, a.stories = a.stories, None
SR = 24000
with tempfile.TemporaryDirectory() as d:
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', a.audio, '-ac', '1', '-ar', str(SR), d + '/a.wav'], check=True)
    x, _ = sf.read(d + '/a.wav')
x = x.astype(np.float32)
os.makedirs('public/voice', exist_ok=True); os.makedirs(f'out/{a.slug}', exist_ok=True)
sf.write(f'public/voice/{a.slug}.wav', x, SR)
dur = len(x) / SR

# --- speech / silence map ---
hop = int(0.02 * SR); n = len(x) // hop
rms = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1) + 1e-12); db = 20 * np.log10(rms)
thr = max(np.percentile(db, 95) - 32, -60)          # speech = within ~32 dB of the loud passages
speech = db > thr
# bridge tiny dips inside words (<80 ms)
i = 0
while i < n:
    if not speech[i]:
        j = i
        while j < n and not speech[j]: j += 1
        if j - i < 4 and i > 0 and j < n: speech[i:j] = True
        i = j
    else: i += 1
idx = np.where(speech)[0]
if len(idx) == 0: sys.exit('no speech detected')
s0, s1 = idx[0] * 0.02, (idx[-1] + 1) * 0.02
gaps = []; i = idx[0]
while i <= idx[-1]:
    if not speech[i]:
        j = i
        while j <= idx[-1] and not speech[j]: j += 1
        if (j - i) * 0.02 >= 0.15: gaps.append((i * 0.02, j * 0.02))
        i = j
    else: i += 1
print(f'audio {dur:.1f}s, speech {s0:.2f}-{s1:.2f}s, {len(gaps)} pauses >= 0.15 s')

if a.stories and not a.auto:
    data = json.load(open(a.stories)); st = data.get(a.slug) or next(iter(data.values())); sents = st['sentences']; N = len(sents)
    # Script punctuation events, in order: 'b' = sentence end (must line up with a pause), 'c' = comma/colon/inner full stop (may or may not pause)
    events = []; off = 0
    for s_ in sents:
        t_ = s_['say']
        for pos, ch in enumerate(t_[:-1]):
            if ch in ',;:?!.' or ch in '—–': events.append(('c', off + pos + 1))
        events.append(('b', off + len(t_))); off += len(t_) + 1
    total_chars = off; span = s1 - s0; avg = span / N
    E = len(events); G = len(gaps); mid = [(g[0] + g[1]) / 2 for g in gaps]
    T = [s0 + e[1] / total_chars * span for e in events]
    SKIP_GAP, SKIP_C, SKIP_B = 0.35, 0.55, 6.0          # cost of an unexplained pause / a comma with no pause / a sentence end with no pause
    INF = 1e9; dp = np.full((E + 1, G + 1), INF); bk = np.zeros((E + 1, G + 1), dtype=int); dp[0][0] = 0
    for j in range(1, G + 1): dp[0][j] = dp[0][j - 1] + SKIP_GAP; bk[0][j] = 2
    for i in range(1, E + 1):
        dp[i][0] = dp[i - 1][0] + (SKIP_B if events[i - 1][0] == 'b' else SKIP_C); bk[i][0] = 1
        for j in range(1, G + 1):
            m = dp[i - 1][j - 1] + abs(mid[j - 1] - T[i - 1]) / avg * 1.5 + (0 if events[i - 1][0] == 'b' else 0.15)
            sg = dp[i][j - 1] + SKIP_GAP
            se = dp[i - 1][j] + (SKIP_B if events[i - 1][0] == 'b' else SKIP_C)
            dp[i][j], bk[i][j] = min((m, 0), (se, 1), (sg, 2))
    i, j = E, G; match = {}
    while i > 0 or j > 0:
        mv = bk[i][j] if (i > 0 or j > 0) else 0
        if i == 0: mv = 2
        elif j == 0: mv = 1
        if mv == 0: match[i - 1] = j - 1; i -= 1; j -= 1
        elif mv == 1: i -= 1
        else: j -= 1
    cut_gaps = []; used = set(match.values())
    for ei, e in enumerate(events):
        if e[0] != 'b': continue
        if ei in match: cut_gaps.append((gaps[match[ei]], 'ok'))
        else:                                               # unmatched sentence end: nearest unused pause, else the expected time
            free = [q for q in range(G) if q not in used]
            if free:
                q = min(free, key=lambda q: abs(mid[q] - T[ei])); used.add(q); cut_gaps.append((gaps[q], 'CHECK'))
            else: cut_gaps.append(((T[ei], T[ei]), 'CHECK'))
    timings = []; start = s0
    for k, s_ in enumerate(sents):
        last = k == N - 1
        end = s1 if last else cut_gaps[k][0][0]; nxt = s1 if last else cut_gaps[k][0][1]
        conf = 'ok' if last else cut_gaps[k][1]
        exp_dur = span * len(s_['say']) / total_chars; ratio = (end - start) / exp_dur
        if ratio < 0.6 or ratio > 1.7: conf = 'CHECK'          # duration far from what the text predicts: a neighbouring boundary may have snapped to a comma pause
        timings.append({'i': k, 'beat': s_['beat'], 'say': s_.get('show', s_['say']), 'start': round(start, 3), 'end': round(end, 3)})
        print(f"  {k:2d} {start:6.2f}-{end:6.2f}  {conf}  {s_['say'][:48]}")
        start = nxt
else:
    segs = []; start = s0
    for g in gaps:
        if g[1] - g[0] >= a.gap: segs.append((start, g[0])); start = g[1]
    segs.append((start, s1))
    text = None
    if a.asr:
        try:
            from faster_whisper import WhisperModel
            m = WhisperModel('tiny.en'); out, _ = m.transcribe(f'public/voice/{a.slug}.wav'); text = [(s.start, s.end, s.text.strip()) for s in out]
        except Exception as e: print('ASR unavailable:', e)
    timings = []
    for k, (b, e) in enumerate(segs):
        label = f'segment {k + 1}'
        if text: label = ' '.join(t[2] for t in text if t[0] >= b - 0.3 and t[1] <= e + 0.3) or label
        timings.append({'i': k, 'beat': 'hook' if k == 0 else ('cta' if k == len(segs) - 1 else 'demo'), 'say': label, 'start': round(b, 3), 'end': round(e, 3)})
        print(f'  {k:2d} {b:6.2f}-{e:6.2f}  {label[:60]}')
json.dump({'duration': round(dur, 3), 'engine': 'user-voiceover', 'sentences': timings}, open(f'out/{a.slug}/voice.timings.json', 'w'), indent=1, ensure_ascii=False)
print(f'wrote out/{a.slug}/voice.timings.json  frames={int(np.ceil(dur * 30)) + 15}')
