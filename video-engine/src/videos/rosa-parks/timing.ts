import tj from './voice.timings.json';
import { Cue } from '../../shared/timing';
import { buildCuts, CutDef } from '../../shared/cutTiming';

// 12 fast cuts on the real voiceover (~1.8 s average).
const DEFS: CutDef[] = [
  { id: 'hookA', s: 0, beat: 'Hook' }, { id: 'hookB', s: 0, w: 'history', beat: 'Hook' },
  { id: 'date', s: 1, beat: 'Context' }, { id: 'place', s: 1, w: 'in Montgomery', beat: 'Context' },
  { id: 'bus', s: 2, beat: 'Reveal' }, { id: 'order', s: 2, w: 'to give up', beat: 'Reveal' },
  { id: 'refuse', s: 3, beat: 'Reveal' }, { id: 'arrest', s: 3, w: 'she is arrested', beat: 'Reveal' },
  { id: 'boycott', s: 4, beat: 'Numbers' }, { id: 'days', s: 4, w: 'three hundred', beat: 'Numbers' },
  { id: 'court', s: 5, beat: 'Why' }, { id: 'ruling', s: 5, w: 'bus segregation', beat: 'Why' },
  { id: 'cta', s: 6, beat: 'CTA' },
];
export const TT = buildCuts(tj as any, DEFS);
export const DURATION = TT.total;
const { S, rw } = TT;
const A = (id: string, rel: number) => S(id).from + rel;

export const K = {
  seatPress: rw('hookA', 0, 'seat'),
  give: rw('order', 2, 'her seat'), white: rw('order', 2, 'white'),
  no1: 6, no2: 12,
  lock: rw('arrest', 3, 'arrested'),
  walk: rw('boycott', 4, 'boycott'),
  count: rw('days', 4, 'three hundred', 2),
  unconst: rw('ruling', 5, 'unconstitutional'),
  ctaPress: 18,
};

const cues: Cue[] = [];
const c = (frame: number, file: Cue['file'], volume = 0.1) => cues.push({ frame, file, volume });
TT.scenes.forEach((sc, k) => { if (k) c(sc.from - 4, k % 2 ? 'whoosh' : 'swoosh', 0.1); });
c(4, 'swoosh', 0.08); c(A('hookA', K.seatPress), 'click', 0.1);
c(A('hookB', 6), 'pop', 0.08); c(A('hookB', 30), 'tick', 0.06);
for (let i = 0; i < 3; i++) c(A('date', 6 + i * 5), 'tick', 0.05); c(A('date', 24), 'pop', 0.08);
c(A('place', 6), 'click', 0.1); c(A('place', 16), 'pop', 0.08);
c(A('bus', 6), 'swoosh', 0.08); c(A('bus', 22), 'tick', 0.07);
c(A('order', 6), 'tick', 0.08); c(A('order', K.give), 'click', 0.1); c(A('order', K.white), 'pop', 0.08);
c(A('refuse', K.no1), 'click', 0.1); c(A('refuse', K.no2) + 6, 'click', 0.09);
c(A('arrest', K.lock), 'click', 0.1); c(A('arrest', K.lock + 12), 'pop', 0.08);
c(A('boycott', 6), 'swoosh', 0.08); c(A('boycott', K.walk), 'tick', 0.08);
for (let i = 0; i < 5; i++) c(A('days', K.count + i * 5), 'tick', 0.05); c(A('days', K.count + 24), 'hit', 0.12);
c(A('court', 6), 'swoosh', 0.08); c(A('court', 22), 'tick', 0.07);
c(A('ruling', K.unconst), 'click', 0.1); c(A('ruling', K.unconst + 14), 'tick', 0.07); c(A('ruling', K.unconst + 18), 'hit', 0.11);
c(A('cta', 10), 'tick', 0.07); c(A('cta', K.ctaPress), 'click', 0.1);
const RANK: Record<string, number> = { hit: 6, click: 5, pop: 4, keytap: 3, riser: 3, whoosh: 2, swoosh: 2, tick: 1 };
const same = (a: Cue, b: Cue) => (a.file === b.file && (a.file === 'tick' || a.file === 'keytap')) || (a.file === 'click' && (b.file === 'tick' || b.file === 'click'));
const kept: Cue[] = [];
for (const q of cues.sort((a, b) => a.frame - b.frame)) {
  const prev = kept[kept.length - 1];
  if (prev && q.frame - prev.frame < 6 && !same(prev, q)) { if (RANK[q.file] > RANK[prev.file]) kept[kept.length - 1] = q; continue; }
  kept.push(q);
}
export const CUES = kept;
