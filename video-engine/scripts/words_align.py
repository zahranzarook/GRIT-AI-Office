#!/usr/bin/env python3
"""Give every spoken word its real start and end time.

  python3 scripts/words_align.py <slug> <vosk model dir>

Reads out/<slug>/voice.timings.json (sentence times, from align_voiceover.py or tts.py) and public/voice/<slug>.wav,
runs offline Vosk speech recognition with word timestamps, then lines the recognised words up with the script's words
(sequence matching). Each sentence gets "words": [[word, start_s, end_s], ...] in script order, so the captions and scene
cuts can land on the real spoken word instead of a character-position guess. Words the recogniser missed are spread
evenly between their neighbours. Prints how many words were matched."""
import difflib, json, os, re, subprocess, sys, tempfile, wave

slug, model_dir = sys.argv[1], sys.argv[2]
tj_path = os.path.join("out", slug, "voice.timings.json")
wav_path = os.path.join("public", "voice", slug + ".wav")
tj = json.load(open(tj_path))
sents = tj["sentences"]

from vosk import KaldiRecognizer, Model, SetLogLevel  # noqa: E402
SetLogLevel(-1)

with tempfile.TemporaryDirectory() as d:  # Vosk wants 16 kHz mono 16-bit PCM
    pcm = os.path.join(d, "a.wav")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav_path, "-ac", "1", "-ar", "16000", "-sample_fmt", "s16", pcm], check=True)
    with wave.open(pcm, "rb") as w:
        rate = w.getframerate()
        data = w.readframes(w.getnframes())
rec = KaldiRecognizer(Model(model_dir), rate)
rec.SetWords(True)
asr = []
step = 4000 * 2
for i in range(0, len(data), step):
    if rec.AcceptWaveform(data[i:i + step]):
        asr += json.loads(rec.Result()).get("result", [])
asr += json.loads(rec.FinalResult()).get("result", [])


def norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


flat = []  # (sentence index, text, normalised) for every script word, in order
for si, s in enumerate(sents):
    for t in (s.get("say") or "").split():
        flat.append((si, t, norm(t)))
n = len(flat)
script_norm = [x[2] for x in flat]
asr_norm = [norm(x["word"]) for x in asr]

starts, ends = [None] * n, [None] * n
matched = 0
for op, a1, a2, b1, b2 in difflib.SequenceMatcher(None, script_norm, asr_norm, autojunk=False).get_opcodes():
    if op in ("equal", "replace"):
        for k in range(min(a2 - a1, b2 - b1)):
            if script_norm[a1 + k]:
                starts[a1 + k] = asr[b1 + k]["start"]
                ends[a1 + k] = asr[b1 + k]["end"]
                matched += 1

# words the recogniser missed: spread evenly between their matched neighbours
i = 0
while i < n:
    if starts[i] is None:
        j = i
        while j < n and starts[j] is None:
            j += 1
        lo = ends[i - 1] if i > 0 else 0.0
        hi = starts[j] if j < n else lo + 0.3 * (j - i)
        weights = [max(1, len(flat[k][1])) for k in range(i, j)]
        total, acc = float(sum(weights)), 0.0
        for k, wgt in zip(range(i, j), weights):
            starts[k] = lo + (hi - lo) * acc / total
            acc += wgt
            ends[k] = lo + (hi - lo) * acc / total
        i = j
    else:
        i += 1

for si, s in enumerate(sents):
    s["words"] = [[flat[k][1], round(starts[k], 3), round(ends[k], 3)] for k in range(n) if flat[k][0] == si]
    if s["words"] and matched >= 0.6 * n:  # the sentence starts on its first spoken word and ends on its last
        s["start"], s["end"] = s["words"][0][1], s["words"][-1][2]
json.dump(tj, open(tj_path, "w"), indent=1, ensure_ascii=False)
print(f"words: {n} in script, {len(asr)} heard, {matched} matched ({round(100 * matched / max(1, n))}%)")
