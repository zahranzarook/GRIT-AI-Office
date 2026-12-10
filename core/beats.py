"""Beats: the voice-over cut into 2-3 second pieces, so the picture changes every few words.

Each sentence longer than ~3 s is split at word boundaries into pieces of about 2.4 s. A piece after the first starts on
an exact phrase from the sentence (the cut lands 3 frames before it is heard)."""
import re

TARGET = 4.2  # seconds per piece: calm enough for every animation and line of text to finish (was 2.4)


def _start_phrase(say, char_pos):
    """The shortest run of words starting at char_pos whose FIRST occurrence in the sentence is at char_pos."""
    rest = say[char_pos:].split(" ")
    for n in range(1, min(6, len(rest)) + 1):
        ph = " ".join(rest[:n])
        if ph and say.find(ph) == char_pos:
            return ph
    return None


def chunks(sents, target=TARGET, merge=False):
    """[{c, s, at, text, seconds}] — at is '' for the first piece of a sentence."""
    out = []
    for si, st in enumerate(sents):
        say = st.get("say", "")
        dur = max(0.1, float(st.get("end", 0)) - float(st.get("start", 0)))
        words = say.split(" ")
        n = max(1, min(len(words) // 2, int(round(dur / target)))) if dur > target * 1.3 else 1
        if n == 1:
            out.append({"s": si, "at": "", "text": say, "seconds": round(dur, 1), "ss": si, "se": si})
            continue
        # word start positions (characters), then split by time ≈ characters
        pos, p = [], 0
        for w in words:
            pos.append(p)
            p += len(w) + 1
        cuts, last_i = [0], 0
        for k in range(1, n):
            want = len(say) * k / n
            i = min(range(last_i + 2, len(words) - 1), key=lambda j: abs(pos[j] - want), default=None) if last_i + 2 < len(words) - 1 else None
            if i is None:
                break
            if _start_phrase(say, pos[i]):
                cuts.append(i)
                last_i = i
        cuts.append(len(words))
        for a, b in zip(cuts, cuts[1:]):
            text = " ".join(words[a:b])
            out.append({"s": si, "at": "" if a == 0 else _start_phrase(say, pos[a]), "text": text,
                        "seconds": round(dur * len(text) / max(1, len(say)), 1), "ss": si, "se": si})
    if merge:  # short sentences share one piece of about `target` seconds, so each picture is held long enough to watch
        joined = []
        for c in out:
            p = joined[-1] if joined else None
            if p and not c["at"] and p["seconds"] + c["seconds"] <= target:
                p["text"] += " " + c["text"]; p["seconds"] = round(p["seconds"] + c["seconds"], 1); p["se"] = c["se"]
            else:
                joined.append(c)
        out = joined
    for i, c in enumerate(out):
        c["c"] = i
    return out


def exact(say, word):
    """The exact-case occurrence of word (or phrase) in the sentence, or ''."""
    w = str(word or "").strip().strip(".,!?\"'“”")
    if not w:
        return ""
    k = say.lower().find(w.lower())
    return say[k:k + len(w)] if k >= 0 else ""


def ask_all(ask, ch, pics, size=40, not_cta="title"):
    """Run the scene planner over the pieces in batches (a long video has hundreds), one plan back. Only the video's very
    last piece may be the call to action (a batch's last piece isn't the end)."""
    if len(ch) <= size + 10:
        return ask(ch, pics)
    scenes, last = [], ch[-1]["c"]
    for i in range(0, len(ch), size):
        try:
            raw = ask(ch[i:i + size], pics)
            scenes += (raw.get("scenes") if isinstance(raw, dict) else None) or []
        except Exception:
            pass  # the house layouts fill this batch
    for sc in scenes:
        if isinstance(sc, dict) and sc.get("layout") == "cta" and str(sc.get("c", "")).lstrip("c") != str(last):
            sc["layout"] = not_cta
    return {"scenes": scenes}


def chunk_lines(ch):
    return "\n".join("c%d (%.1fs): %s" % (c["c"], c["seconds"], c["text"]) for c in ch)


def _find(c, sents, w):
    """The exact spelling of w as spoken in this piece (a piece can run on into the next sentence)."""
    for si in range(c.get("ss", c["s"]), c.get("se", c["s"]) + 1):
        e = exact(sents[si]["say"], w)
        if e:
            return e
    return ""


def apply(items, ch, sents):
    """Planner scenes keyed by piece ("c") → keyed by sentence ("s") + cut phrase ("at"); item words made exact.
    Every piece without a scene gets None so the caller can fill it."""
    by_c = {c["c"]: c for c in ch}
    out, seen = [], set()
    for it in items:
        if not isinstance(it, dict):
            continue
        try:
            c = by_c[int(str(it.get("c", "")).lstrip("c"))]
        except (KeyError, ValueError):
            continue
        if c["c"] in seen:
            continue
        seen.add(c["c"])
        it = dict(it, s=c["s"], at=c["at"], _text=c["text"])
        say = sents[c["s"]]["say"]
        for key in ("items", "points"):
            for x in it.get(key) or []:
                if isinstance(x, dict) and x.get("word"):
                    x["word"] = _find(c, sents, x["word"])
        for side in ("left", "right", "center"):
            if isinstance(it.get(side), dict) and it[side].get("word"):
                it[side]["word"] = _find(c, sents, it[side]["word"])
        if it.get("accent"):
            it["key"] = _find(c, sents, (it["accent"] or [""])[0]) if isinstance(it["accent"], list) else ""
        out.append(it)
    missing = [c for c in ch if c["c"] not in seen]
    return out, missing
