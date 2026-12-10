// Fast-cut timing: like buildTiming, but a scene may start mid-sentence on a word.
// def.w = the phrase (exact text from the sentence) where the cut lands; the cut is placed 3 frames before it.
import { Timings, FPS } from './timing';
export type CutDef = { id: string; s: number; w?: string; beat: string };
export function buildCuts(t: Timings, defs: CutDef[]) {
  const total = Math.ceil(t.duration * FPS) + 15;
  // real word times win over the sentence estimate (a sentence starts on its first spoken word, ends on its last)
  const sf = (i: number) => { const w = t.sentences[i].words; return Math.round((w && w.length ? w[0][1] : t.sentences[i].start) * FPS); };
  const ef = (i: number) => { const w = t.sentences[i].words; return Math.round((w && w.length ? w[w.length - 1][2] : t.sentences[i].end) * FPS); };
  const at = (i: number, frac = 0) => Math.round(sf(i) + (ef(i) - sf(i)) * frac);
  // frame where a word/phrase is spoken (character-proportional estimate)
  const word = (i: number, phrase: string) => {
    let s = i, k = -1;  // the phrase may sit in this sentence or in the next few (a piece can hold several sentences)
    for (let j = i; j < Math.min(i + 4, t.sentences.length) && k < 0; j++) { s = j; k = t.sentences[j].say.indexOf(phrase); }
    if (k < 0) throw new Error(`"${phrase}" not in sentence ${i}: ${t.sentences[i].say}`);
    const say = t.sentences[s].say;
    const ws = t.sentences[s].words;  // real word times from the speech recogniser: land on the spoken word
    if (ws && ws.length) {
      const before = say.slice(0, k).trim();
      const idx = before ? before.split(/\s+/).length : 0;
      return Math.round(ws[Math.min(idx, ws.length - 1)][1] * FPS);
    }
    return at(s, k / say.length);
  };
  const scenes = defs.map((d, k) => ({ ...d, from: k === 0 ? 0 : d.w ? word(d.s, d.w) - 3 : sf(d.s), dur: 0 }));
  scenes.forEach((sc, k) => { sc.dur = (k < scenes.length - 1 ? scenes[k + 1].from : total) - sc.from; });
  const S = (id: string) => scenes.find((s) => s.id === id)!;
  // scene-relative frame of a word: lands the element ~4 frames before the word is heard
  const rw = (id: string, i: number, phrase: string, lead = 4) => word(i, phrase) - lead - S(id).from;
  return { total, scenes, sf, ef, at, word, rw, S };
}
