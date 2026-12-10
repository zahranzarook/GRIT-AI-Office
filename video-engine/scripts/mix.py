#!/usr/bin/env python3
"""python3 scripts/mix.py <slug> [--music path.mp3]  — voice + sfx (+ music ducked under the voice) (from out/<slug>/cues.json) -> out/<slug>/mix_raw.wav (48 kHz stereo).
The audio Remotion renders is discarded; this mix (frame-exact, controllable levels) replaces it in master.sh.
SFX cue volumes are multiplied by TRIM so effects sit ~18-26 dB under the voice peak."""
import json, sys, numpy as np, soundfile as sf
from scipy.signal import resample_poly
import glob, os, subprocess, tempfile
slug = sys.argv[1]; TRIM = 0.8; SR = 48000; FPS = 30
music = sys.argv[sys.argv.index('--music') + 1] if '--music' in sys.argv else (sorted(glob.glob('public/music/*'))[:1] or [None])[0]
d = json.load(open(f'out/{slug}/cues.json')); total = int(np.ceil(d['duration'] / FPS * SR))
v, vsr = sf.read(f'public/voice/{slug}.wav'); v = resample_poly(v, SR, vsr).astype(np.float32)
mix = np.zeros(total + SR, dtype=np.float32); mix[:len(v)] += v[:len(mix)]
cache = {}
for c in d['cues']:
    if c['file'] not in cache:
        x, xs = sf.read(f"public/sfx/{c['file']}.wav"); cache[c['file']] = resample_poly(x, SR, xs).astype(np.float32)
    x = cache[c['file']] * c['volume'] * TRIM; i = max(0, int(round(c['frame'] / FPS * SR)))
    mix[i:i + len(x)] += x[:len(mix) - i]
mix = mix[:total]
if music:
    # music: loop to length, normalise to voice RMS, sit 20 dB under the voice while it speaks, rise to -9 dB between lines, fade in/out
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', music, '-ac', '1', '-ar', str(SR), td + '/m.wav'], check=True); m, _ = sf.read(td + '/m.wav')
    m = np.tile(m, int(np.ceil(total / len(m))))[:total].astype(np.float32)
    vr = np.sqrt(np.mean(v ** 2) + 1e-9); m *= vr / (np.sqrt(np.mean(m ** 2)) + 1e-9)
    env = np.full(total, 10 ** (-9 / 20), dtype=np.float32)
    tj = json.load(open(f'out/{slug}/voice.timings.json'))
    for s_ in tj['sentences']: env[int(max(0, s_['start'] - 0.1) * SR):int((s_['end'] + 0.1) * SR)] = 10 ** (-20 / 20)
    k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, mode='same')              # smooth attack / release
    fade = np.ones(total, dtype=np.float32); fi = int(0.6 * SR); fo = int(1.4 * SR); fade[:fi] = np.linspace(0, 1, fi); fade[-fo:] = np.linspace(1, 0, fo)
    mix = mix + m * env * fade
    print('music ducked under voice:', os.path.basename(music))
sf.write(f'out/{slug}/mix_raw.wav', np.stack([mix, mix], 1), SR)
print(f'mix_raw.wav {total / SR:.1f}s, voice peak {20 * np.log10(np.max(np.abs(v))):.1f} dBFS, {len(d["cues"])} cues')
