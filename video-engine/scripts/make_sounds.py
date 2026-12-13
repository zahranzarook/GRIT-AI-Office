"""Builds the video maker's sound library from scratch (no downloads, no licences to worry about):

  public/sfx/<name>.wav    short effects: transitions, pops, chimes, cash register, glitch, shutter, notifications…
  public/music/<mood>.mp3  royalty-free background beds, ~60 s, made to loop: upbeat, corporate, lofi, cinematic,
                           playful, tech, chill, news

Run once from video-engine/:  python3 scripts/make_sounds.py   (needs numpy + soundfile; ffmpeg for the mp3s)
"""
import json
import os
import subprocess

import numpy as np
import soundfile as sf

SR = 44100
rng = np.random.default_rng(7)
os.makedirs("public/sfx", exist_ok=True)
os.makedirs("public/music", exist_ok=True)


def t(sec):
    return np.arange(int(SR * sec)) / SR


def env(n, a=0.005, d=0.2, s=0.0, r=0.05, sus=None):
    """attack / decay / sustain level / release, n samples long"""
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    hold = max(0, n - a_n - d_n - r_n)
    e = np.concatenate([np.linspace(0, 1, max(1, a_n)), np.linspace(1, s, max(1, d_n)), np.full(hold, s), np.linspace(s, 0, max(1, r_n))])
    return np.pad(e, (0, max(0, n - len(e))))[:n]


def lp(x, cut):
    """one-pole low-pass (cut in Hz, can be an array)"""
    if np.ndim(cut) == 0:
        from scipy.signal import lfilter
        a = 1 - np.exp(-2 * np.pi * float(cut) / SR)
        return lfilter([a], [1, a - 1], x)
    y = np.zeros_like(x)
    c = np.broadcast_to(np.asarray(cut, dtype=float), x.shape)
    a = 1 - np.exp(-2 * np.pi * c / SR)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def hp(x, cut):
    return x - lp(x, cut)


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1
    return x / m * peak


def noise(n):
    return rng.uniform(-1, 1, n)


def save(name, x, peak=0.9):
    sf.write("public/sfx/%s.wav" % name, norm(x, peak).astype(np.float32), SR)


# ─────────────────────────────── effects ───────────────────────────────
def sweep(f0, f1, sec, shape="sine"):
    tt = t(sec)
    f = np.geomspace(f0, f1, len(tt))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) if shape == "sine" else 2 * ((ph / (2 * np.pi)) % 1) - 1


SFX = {}
n = t(0.35)
SFX["ding"] = sum(np.sin(2 * np.pi * f * n) * g for f, g in ((1568, 1), (3136, .3), (4704, .12))) * np.exp(-n * 9)
n = t(0.9)
SFX["chime"] = sum(np.sin(2 * np.pi * f * n) * np.exp(-n * k) * g for f, k, g in ((1046.5, 4, 1), (1318.5, 4.5, .8), (1568, 5, .7), (2093, 6, .4)))
n = t(0.7)
seg = lambda f, start, dur: np.where((n >= start) & (n < start + dur), np.sin(2 * np.pi * f * n) * np.exp(-(n - start) * 7), 0)
SFX["success"] = seg(880, 0, .7) + seg(1108.7, .09, .6) + seg(1318.5, .18, .52)
# cash register: a bell + a drawer rattle
n = t(0.8)
bell = sum(np.sin(2 * np.pi * f * n) * g for f, g in ((2637, 1), (3520, .6), (5274, .3))) * np.exp(-n * 6)
rattle = hp(noise(len(n)), 2500) * env(len(n), .001, .12, 0, .01) * .6
SFX["cash"] = np.concatenate([rattle[:int(.12 * SR)], np.zeros(int(.04 * SR))])[:len(n)].tolist()
SFX["cash"] = np.pad(np.array(SFX["cash"]), (0, len(n) - len(SFX["cash"]))) + np.roll(bell, int(.1 * SR)) * (n > .1)
n = t(0.28)
SFX["swipe"] = hp(noise(len(n)), lp(np.full(len(n), 1.0), 1) * 0 + 800) * np.sin(np.pi * n / n[-1]) ** 2
n = t(0.4)
g = np.sign(np.sin(2 * np.pi * 90 * n)) * .4 + hp(noise(len(n)), 3000) * .6
gate = (np.floor(n * 40) % 3 != 0).astype(float)
SFX["glitch"] = g * gate * env(len(n), .001, .35, 0, .02)
n = t(1.2)
SFX["bass"] = np.sin(2 * np.pi * np.cumsum(np.geomspace(120, 32, len(n))) / SR) * env(len(n), .002, 1.1, 0, .05)  # sub drop
n = t(0.18)
click1 = hp(noise(len(n)), 4000) * np.exp(-n * 120)
SFX["shutter"] = click1 + np.roll(click1, int(.07 * SR)) * .8
n = t(0.5)
SFX["notify"] = seg(1318.5, 0, .5)[:len(n)] if False else (np.sin(2 * np.pi * 1318.5 * n) * np.exp(-n * 10) * (n < .25)
                                                           + np.sin(2 * np.pi * 1760 * n) * np.exp(-(n - .12) * 10) * (n >= .12))
n = t(0.06)
SFX["type"] = hp(noise(len(n)), 2500) * np.exp(-n * 90) + np.sin(2 * np.pi * 180 * n) * np.exp(-n * 120) * .5
n = t(1.4)
SFX["boom"] = (np.sin(2 * np.pi * np.cumsum(np.geomspace(90, 30, len(n))) / SR) * np.exp(-n * 2.5)
               + lp(noise(len(n)), 400) * np.exp(-n * 5) * .8)
n = t(0.9)
spark = np.zeros(len(n))
for k in range(14):
    st = int(rng.uniform(0, .6) * SR)
    f = rng.uniform(3000, 7000)
    m = t(.15)
    e = np.sin(2 * np.pi * f * m) * np.exp(-m * 30) * rng.uniform(.3, 1)
    spark[st:st + len(m)] += e[:len(spark) - st]
SFX["sparkle"] = spark
n = t(0.08)
SFX["tap"] = np.sin(2 * np.pi * 900 * n) * np.exp(-n * 70) + hp(noise(len(n)), 3000) * np.exp(-n * 150) * .3
n = t(0.6)
SFX["whoosh_low"] = lp(noise(len(n)), np.geomspace(300, 1500, len(n))) * np.sin(np.pi * n / n[-1]) ** 1.5
n = t(0.9)
SFX["rise_short"] = lp(noise(len(n)), np.geomspace(400, 8000, len(n))) * np.linspace(0, 1, len(n)) ** 2 + sweep(200, 1200, .9) * .25 * np.linspace(0, 1, len(n))
n = t(0.12)
SFX["pop2"] = np.sin(2 * np.pi * np.cumsum(np.geomspace(900, 300, len(n))) / SR) * np.exp(-n * 35)
n = t(0.5)
SFX["whip"] = hp(noise(len(n)), np.geomspace(600, 6000, len(n))) * env(len(n), .02, .35, 0, .05)
n = t(0.35)
SFX["thud"] = np.sin(2 * np.pi * np.cumsum(np.geomspace(140, 50, len(n))) / SR) * np.exp(-n * 14) + lp(noise(len(n)), 300) * np.exp(-n * 30) * .5
n = t(0.25)
SFX["blip"] = np.sin(2 * np.pi * np.cumsum(np.geomspace(600, 1400, len(n))) / SR) * env(len(n), .005, .2, 0, .02)
n = t(0.5)
SFX["buzz"] = np.sign(np.sin(2 * np.pi * 110 * n)) * lp(np.ones(len(n)), 1) * env(len(n), .005, .1, .7, .05) * .5
n = t(0.9)
SFX["tick_tock"] = sum(np.roll(np.sin(2 * np.pi * (2200 if k % 2 else 1700) * t(.04)) * np.exp(-t(.04) * 120), 0).tolist() and 0 for k in [0]) if False else None
tt = np.zeros(int(1.0 * SR))
for k in range(4):
    m = t(.04)
    s0 = int(k * .25 * SR)
    tt[s0:s0 + len(m)] += np.sin(2 * np.pi * (2200 if k % 2 else 1700) * m) * np.exp(-m * 120)
SFX["tick_tock"] = tt
n = t(0.4)
SFX["camera_flash"] = sweep(3000, 9000, .4) * .2 * np.exp(-n * 6) + hp(noise(len(n)), 5000) * np.exp(-n * 25) * .5
for k, v in SFX.items():
    save(k, np.asarray(v, dtype=float))

lengths = {}
for f in sorted(os.listdir("public/sfx")):
    if f.endswith(".wav"):
        d, r = sf.read("public/sfx/" + f)
        lengths[f[:-4]] = round(len(d) / r, 3)
json.dump(lengths, open("public/sfx/lengths.json", "w"))


# ─────────────────────────────── music beds ───────────────────────────────
NOTE = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}


def hz(note, octave):
    return 440.0 * 2 ** ((NOTE[note] + 12 * (octave + 1) - 69) / 12)


def chord(root, kind="maj", octave=3):
    iv = {"maj": (0, 4, 7, 11), "min": (0, 3, 7, 10), "sus": (0, 5, 7, 10), "maj9": (0, 4, 7, 14)}[kind]
    base = NOTE[root] + 12 * (octave + 1)
    return [440.0 * 2 ** ((base + i - 69) / 12) for i in iv]


def saw(f, n, detune=0.0):
    ph = np.cumsum(np.full(n, f * (1 + detune))) / SR
    return 2 * (ph % 1) - 1


def kick(n):
    m = t(n / SR)
    return np.sin(2 * np.pi * np.cumsum(np.geomspace(150, 45, len(m))) / SR) * np.exp(-m * 9)


def snare(n):
    m = t(n / SR)
    return hp(noise(len(m)), 1500) * np.exp(-m * 18) * .7 + np.sin(2 * np.pi * 190 * m) * np.exp(-m * 25) * .5


def hat(n, open_=False):
    m = t(n / SR)
    return hp(noise(len(m)), 7000) * np.exp(-m * (12 if open_ else 60)) * .35


def clap(n):
    m = t(n / SR)
    x = hp(noise(len(m)), 1200) * np.exp(-m * 22)
    return x + np.roll(x, int(.012 * SR)) * .7 + np.roll(x, int(.024 * SR)) * .5


_PLUCK = {}


def pluck(f, n, bright=0.5):
    """Karplus-Strong plucked string (cached per pitch and length)"""
    key = (round(f, 2), n)
    if key not in _PLUCK:
        p = max(2, int(SR / f))
        out = np.zeros(n)
        out[:p] = noise(p) * .5
        for i in range(p, n):
            out[i] = (out[i - p] + out[i - p + 1]) * 0.497
        _PLUCK[key] = out
    return _PLUCK[key]


def epiano(f, n):
    m = t(n / SR)
    mod = np.sin(2 * np.pi * f * 2 * m) * 1.2 * np.exp(-m * 3)
    return np.sin(2 * np.pi * f * m + mod) * np.exp(-m * 2.2)


def pad(freqs, n, cut=1800):
    x = sum(saw(f, n, d) for f in freqs for d in (-.004, .004)) / (2 * len(freqs))
    x = lp(x, cut)
    return x * env(n, .35, .1, 1, .4)


def place(track, sig, at):
    s = int(at)
    if s >= len(track):
        return
    e = min(len(track), s + len(sig))
    track[s:e] += sig[:e - s]


def song(bpm, prog, bars=24, kick_on=(0, 2), snare_on=(1, 3), hats=8, swing=0.0, lead="pluck", padcut=1800,
         bass_oct=2, drums=1.0, lead_gain=.35, pad_gain=.5, arp=True, clap_on=()):
    beat = 60.0 / bpm * SR
    bar = beat * 4
    n = int(bar * bars)
    mix = np.zeros(n)
    for b in range(bars):
        root, kind = prog[b % len(prog)]
        cf = chord(root, kind, 3)
        place(mix, pad(cf, int(bar)) * pad_gain, b * bar) if pad_gain else None
        bf = hz(root, bass_oct)
        for q in range(4):  # bass on each beat, short
            bn = int(beat * .9)
            place(mix, lp(saw(bf, bn), 400) * env(bn, .005, .25, .4, .1) * .6, b * bar + q * beat)
        if drums:
            for q in kick_on:
                place(mix, kick(int(beat)) * .9 * drums, b * bar + q * beat)
            for q in snare_on:
                place(mix, snare(int(beat * .6)) * .55 * drums, b * bar + q * beat)
            for q in clap_on:
                place(mix, clap(int(beat * .5)) * .4 * drums, b * bar + q * beat)
            for h in range(hats):
                off = h * bar / hats + (swing * bar / hats if h % 2 else 0)
                place(mix, hat(int(beat / 2), h % 4 == 2) * drums, b * bar + off)
        if arp and lead_gain:
            notes = [f * 2 for f in cf] + [cf[0] * 4]
            for k in range(8):
                f = notes[(k * 2 + b) % len(notes)]
                sn = int(beat / 2 * 1.6)
                sig = pluck(f, sn) if lead == "pluck" else epiano(f, sn) if lead == "ep" else lp(saw(f, sn), 2500) * env(sn, .005, .15, 0, .05)
                place(mix, sig * lead_gain, b * bar + k * beat / 2 + (swing * beat / 2 if k % 2 else 0))
    # gentle sidechain pump on the beat and fades so the loop sits quietly under a voice
    pump = 1 - .25 * np.exp(-((np.arange(n) % int(beat)) / SR) * 8)
    mix = mix * pump
    fade = int(.02 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)
    mix[-fade:] *= np.linspace(1, 0, fade)
    return norm(mix, .85)


C, Am, F, G = ("C", "maj"), ("A", "min"), ("F", "maj"), ("G", "maj")
Dm, Em = ("D", "min"), ("E", "min")
SONGS = {
    "upbeat": dict(bpm=118, prog=[C, G, Am, F], kick_on=(0, 1, 2, 3), snare_on=(1, 3), lead="pluck", clap_on=(1, 3)),
    "corporate": dict(bpm=100, prog=[F, C, G, Am], kick_on=(0, 2), snare_on=(), clap_on=(1, 3), lead="pluck", drums=.7),
    "lofi": dict(bpm=78, prog=[("F", "maj9"), ("E", "min"), ("D", "min"), ("C", "maj9")], kick_on=(0, 2.5), snare_on=(1, 3),
                 swing=.18, lead="ep", padcut=900, drums=.8, lead_gain=.3),
    "cinematic": dict(bpm=70, prog=[Am, F, C, G], kick_on=(0,), snare_on=(), hats=0, lead="saw", padcut=1200, drums=.9,
                      lead_gain=.12, pad_gain=.8, arp=True),
    "playful": dict(bpm=126, prog=[C, F, G, C], kick_on=(0, 2), snare_on=(), clap_on=(1, 3), lead="pluck", hats=8, lead_gain=.45),
    "tech": dict(bpm=112, prog=[Am, Am, F, G], kick_on=(0, 1, 2, 3), snare_on=(), clap_on=(1, 3), lead="saw", hats=16, lead_gain=.22),
    "chill": dict(bpm=90, prog=[("D", "min"), ("G", "sus"), ("C", "maj9"), ("A", "min")], kick_on=(0, 2), snare_on=(3,),
                  lead="ep", drums=.5, padcut=1100, lead_gain=.28),
    "news": dict(bpm=120, prog=[Am, Em, F, G], kick_on=(0, 2), snare_on=(), hats=16, lead="saw", lead_gain=.18, drums=.75),
}
if __name__ == "__main__":
    for name, kw in SONGS.items():
        x = song(bars=24 if kw["bpm"] < 100 else 32, **kw)
        stereo = np.stack([x, np.roll(x, int(.011 * SR))], axis=1)  # a little width
        wav = "/tmp/music_%s.wav" % name
        sf.write(wav, stereo.astype(np.float32), SR)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-c:a", "libmp3lame", "-b:a", "128k",
                        "public/music/%s.mp3" % name], check=True)
        print("music", name, round(len(x) / SR, 1), "s")
    print("sfx", len(lengths))
