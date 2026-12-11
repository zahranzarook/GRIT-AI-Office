#!/usr/bin/env python3
"""Voiceover generator with per-sentence timings.

  python3 scripts/tts.py <stories.json> [--engine kokoro|elevenlabs|edge|espeak] [--voice V] [--speed S] [--min 45] [--max 80]

stories.json  { "<slug>": { "title": "...", "sentences": [ {"beat": "hook", "say": "spoken text", "show": "optional on-screen text"} ] } }

Engines
  kokoro      (default) offline English, near-studio quality. Model files in $KOKORO_DIR (default ~/.cache/kokoro). voice af_heart, speed 1.04
  elevenlabs  needs ELEVENLABS_API_KEY; --voice is a voice id (stability .45, similarity .8, style .3)
  edge        Microsoft neural voices via `pip install edge-tts` (needs internet). A sentence may carry its own voice/rate/pitch/gap (cartoon cast dialogue). Sinhala: --voice si-LK-ThiliniNeural (female) or si-LK-SameeraNeural (male)
  espeak      offline, robotic. --voice is the espeak language code (e.g. si for Sinhala)
  system      the computer's own voice, offline: macOS `say`, Windows speech (SAPI), Linux espeak-ng

A line the chosen engine can't voice (no internet, service down) falls back to the computer's own voice, and if
there is no voice at all, to silence of the right length, so the video is always made (the captions still show).

Writes  public/voice/<slug>.wav  and  out/<slug>/voice.timings.json  (copy that file into src/videos/<folder>/voice.timings.json).
Sentences are synthesised one by one so scene timing comes from the real audio, not from estimates.
"""
import time
import argparse, asyncio, json, os, subprocess, sys, tempfile, urllib.request
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

ap = argparse.ArgumentParser()
ap.add_argument('stories'); ap.add_argument('--engine', default='kokoro'); ap.add_argument('--voice'); ap.add_argument('--speed', type=float)
ap.add_argument('--min', type=float, default=45); ap.add_argument('--max', type=float, default=80); ap.add_argument('--only')
a = ap.parse_args()
SR = 24000
KDIR = os.environ.get('KOKORO_DIR', os.path.expanduser('~/.cache/kokoro'))
kokoro = None

EDGE = {'down': False}
FALLBACK = {'system': 0, 'silent': 0}
NET_ERRORS = ('ClientConnector', 'getaddrinfo', 'Name or service', 'nodename', 'Network is unreachable', 'timed out',
              'Cannot connect', 'Connection refused', 'Temporary failure', 'SSL', 'ProxyError')


def synth_system(text, path):
    """The computer's own voice (no internet). Returns False if there is none."""
    try:
        if sys.platform == 'darwin':
            aiff = path + '.aiff'
            subprocess.run(['say', '-r', '185', '-o', aiff, text], check=True, timeout=120)
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', aiff, '-ac', '1', '-ar', str(SR), path], check=True); os.remove(aiff)
            return True
        if os.name == 'nt':
            ps = ('Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; '
                  '$s.Rate = 1; $s.SetOutputToWaveFile($env:TTS_OUT); $s.Speak($env:TTS_TEXT); $s.Dispose()')
            subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command', ps], check=True, timeout=120,
                           env=dict(os.environ, TTS_OUT=path, TTS_TEXT=text), creationflags=0x08000000)
            return os.path.exists(path) and os.path.getsize(path) > 1000
        for exe in ('espeak-ng', 'espeak'):
            try:
                subprocess.run([exe, '-s', '165', '-w', path, text], check=True, timeout=120)
                return True
            except FileNotFoundError:
                continue
    except Exception as e:
        print(f'computer voice failed: {str(e)[:120]}', flush=True)
    return False


def synth_silence(text, path):
    """No voice at all: silence as long as the line would take to say, so the timing and captions still work."""
    words = max(1, len(text.split()))
    sf.write(path, np.zeros(int((0.5 + words / 2.6) * SR), dtype=np.float32), SR)


def synth(text, path, voice=None, speed=None, pitch=None):
    """Voice one line. Never fails: chosen engine → the computer's own voice → silence."""
    if a.engine != 'system' and not (a.engine == 'edge' and EDGE['down']):
        try:
            return synth_engine(text, path, voice, speed, pitch)
        except Exception as e:
            msg = f'{type(e).__name__}: {e}'
            if a.engine == 'edge' and any(k in msg for k in NET_ERRORS):
                EDGE['down'] = True  # offline: don't wait on the voice service for every line
            print(f'{a.engine} voice failed ({msg[:120]}); using the computer\'s own voice', flush=True)
    if synth_system(text, path):
        FALLBACK['system'] += 1
        return
    FALLBACK['silent'] += 1
    synth_silence(text, path)


def synth_engine(text, path, voice=None, speed=None, pitch=None):
    global kokoro
    if a.engine == 'kokoro':
        if kokoro is None:
            from kokoro_onnx import Kokoro
            kokoro = Kokoro(f'{KDIR}/kokoro.onnx', f'{KDIR}/voices.bin')
        audio, sr = kokoro.create(text, voice=a.voice or 'af_heart', speed=a.speed or 1.04, lang='en-us')
        sf.write(path, audio, sr)
    elif a.engine == 'espeak':
        subprocess.run(['espeak-ng', '-v', a.voice or 'si', '-s', str(int(a.speed or 170)), '-p', '45', '-g', '2', '-w', path, text], check=True)
    elif a.engine == 'edge':
        import edge_tts
        mp3 = path + '.mp3'
        rate = f"{int(round(((speed or a.speed or 0.96) - 1) * 100)):+d}%"
        want = voice or a.voice or 'si-LK-ThiliniNeural'
        # Microsoft's free voice service sometimes refuses requests for a while (NoAudioReceived): wait and try again,
        # then try the plain version of the same voice (e.g. AndrewMultilingual -> Andrew) before giving up
        tries = [(want, 0), (want, 3), (want, 8), (want, 15)]
        if 'Multilingual' in want:
            tries.append((want.replace('Multilingual', ''), 5))
        last = None
        for v, wait in tries:
            time.sleep(wait)
            try:
                asyncio.run(edge_tts.Communicate(text, v, rate=rate, pitch=pitch or '+0Hz').save(mp3))
                if os.path.exists(mp3) and os.path.getsize(mp3) > 500:
                    if v != want:
                        print(f'voice service refused {want}; used {v} for: {text[:50]}', flush=True)
                    last = None
                    break
            except Exception as e:
                last = e
                if any(k in f'{type(e).__name__}: {e}' for k in NET_ERRORS):
                    break  # no internet: retrying won't help
        if last is not None:
            raise last
        time.sleep(0.4)  # don't fire lines at the service back to back
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), path], check=True); os.remove(mp3)
    elif a.engine == 'elevenlabs':
        key = os.environ['ELEVENLABS_API_KEY']
        body = json.dumps({'text': text, 'model_id': 'eleven_multilingual_v2', 'voice_settings': {'stability': 0.45, 'similarity_boost': 0.8, 'style': 0.3}}).encode()
        req = urllib.request.Request(f'https://api.elevenlabs.io/v1/text-to-speech/{a.voice}?output_format=mp3_44100_128', body, {'xi-api-key': key, 'Content-Type': 'application/json'})
        mp3 = path + '.mp3'; open(mp3, 'wb').write(urllib.request.urlopen(req).read())
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', mp3, '-ac', '1', '-ar', str(SR), path], check=True); os.remove(mp3)
    else:
        sys.exit('unknown engine')

for slug, st in json.load(open(a.stories)).items():
    if a.only and slug != a.only: continue
    chunks = [np.zeros(int(0.25 * SR), dtype=np.float32)]; t = 0.25; timings = []
    sents = st['sentences']
    for i, s in enumerate(sents):
        with tempfile.TemporaryDirectory() as d:
            p = d + '/a.wav'; synth(s['say'], p, s.get('voice'), s.get('rate'), s.get('pitch')); x, sr = sf.read(p)
        if x.ndim > 1: x = x.mean(1)
        if sr != SR: x = resample_poly(x, SR, sr)
        x = x.astype(np.float32); x = x / max(1e-6, np.max(np.abs(x))) * 0.85 if np.max(np.abs(x)) > 1e-4 else x
        idx = np.where(np.abs(x) > 0.01)[0]
        if len(idx): x = x[max(0, idx[0] - int(0.02 * SR)): idx[-1] + int(0.05 * SR)]   # trim edge silence (a silent line stays as it is)
        dur = len(x) / SR
        timings.append({'i': i, 'beat': s['beat'], 'say': s.get('show', s['say']), 'start': round(t, 3), 'end': round(t + dur, 3),
                        **({'who': s['who']} if s.get('who') else {})})
        chunks.append(x); t += dur
        nxt = sents[i + 1]['beat'] if i + 1 < len(sents) else None
        gap = s['gap'] if 'gap' in s else 0.0 if nxt is None else (0.5 if nxt != s['beat'] else 0.3)  # breath between sentences / beats (a cast line sets its own: room for the laugh)
        chunks.append(np.zeros(int(gap * SR), dtype=np.float32)); t += gap
    audio = np.concatenate(chunks)
    os.makedirs('public/voice', exist_ok=True); os.makedirs(f'out/{slug}', exist_ok=True)
    sf.write(f'public/voice/{slug}.wav', audio, SR)
    json.dump({'duration': round(len(audio) / SR, 3), 'engine': a.engine, 'sentences': timings}, open(f'out/{slug}/voice.timings.json', 'w'), indent=1, ensure_ascii=False)
    words = sum(len(s['say'].split()) for s in sents)
    dur = len(audio) / SR
    flag = '' if a.min <= dur <= a.max else f'   <-- OUTSIDE {a.min}-{a.max}s: rewrite/trim the script or change speed'
    print(f'{slug}: {dur:.1f}s, {words} words, {len(sents)} sentences, frames={int(np.ceil(dur * 30)) + 15}{flag}')
    if FALLBACK['system']:
        print(f'FALLBACK built-in voice for {FALLBACK["system"]} line(s)', flush=True)
    if FALLBACK['silent']:
        print(f'FALLBACK silent for {FALLBACK["silent"]} line(s)', flush=True)
