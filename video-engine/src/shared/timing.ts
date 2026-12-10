// One timing table: each scene's start frame + length are derived from the real voiceover sentence timings.
export type Timings = { duration: number; sentences: { i: number; beat: string; say: string; start: number; end: number; words?: [string, number, number][] }[] };
export type SceneDef = { id: string; s: number; beat: string };
export const FPS = 30;
export function buildTiming(t: Timings, defs: SceneDef[]) {
  const total = Math.ceil(t.duration * FPS) + 15; // half-second tail
  // real word times win over the sentence estimate (a sentence starts on its first spoken word, ends on its last)
  const sf = (i: number) => { const w = t.sentences[i].words; return Math.round((w && w.length ? w[0][1] : t.sentences[i].start) * FPS); };
  const ef = (i: number) => { const w = t.sentences[i].words; return Math.round((w && w.length ? w[w.length - 1][2] : t.sentences[i].end) * FPS); };
  const at = (i: number, frac = 0) => Math.round(sf(i) + (ef(i) - sf(i)) * frac);
  const scenes = defs.map((d, k) => ({ ...d, from: k === 0 ? 0 : sf(d.s), dur: 0 }));
  scenes.forEach((sc, k) => { sc.dur = (k < scenes.length - 1 ? scenes[k + 1].from : total) - sc.from; });
  const rel = (id: string, i: number, frac = 0) => at(i, frac) - scenes.find((s) => s.id === id)!.from;
  return { total, scenes, sf, ef, at, rel };
}
export type Cue = { frame: number; file: 'click' | 'keytap' | 'tick' | 'whoosh' | 'swoosh' | 'riser' | 'hit' | 'pop'; volume: number };
export const SFX_LEN: Record<string, number> = { click: 0.09, keytap: 0.07, tick: 0.08, whoosh: 0.45, swoosh: 0.3, riser: 1.5, hit: 0.9, pop: 0.6 };
