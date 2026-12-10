import tj from './voice.timings.json';
import { buildTiming, Cue, SceneDef } from '../../shared/timing';

const DEFS: SceneDef[] = [
  { id: 'hook', s: 0, beat: 'Hook' }, { id: 'library', s: 1, beat: 'Context' }, { id: 'prompt', s: 3, beat: 'Reveal' }, { id: 'picks', s: 4, beat: 'Demo' },
  { id: 'paste', s: 5, beat: 'Demo' }, { id: 'build', s: 6, beat: 'Demo' }, { id: 'result', s: 7, beat: 'Numbers' }, { id: 'trick', s: 8, beat: 'Why it matters' },
  { id: 'license', s: 9, beat: 'The catch' }, { id: 'paid', s: 10, beat: 'The catch' }, { id: 'cta', s: 11, beat: 'Call to action' },
];
export const TT = buildTiming(tj as any, DEFS);
export const VOICE_SECONDS = tj.duration;
export const DURATION = TT.total;
const S = (id: string) => TT.scenes.find((s) => s.id === id)!;
const { at } = TT;
const rel = (id: string, i: number, frac = 0) => at(i, frac) - S(id).from;

// ---- scene-relative frames shared by the video and the sfx cues ----
export const HK = { g: 22, h: 40, b: 62 };                                  // hook: gloss switch, hardware switch, neu button
export const PROMPT_PRESS = rel('prompt', 3, 0.18);                         // "Copy prompt" press
export const PK = { e1: 6, e2: rel('picks', 4, 0.42), e3: rel('picks', 4, 0.7) }; // picks: row enter frames (toggle = enter + 14)
export const PASTE = { start: 8, chars: 35, rate: 1.0, press: 50 };         // paste: typing + send press
export const BD = [rel('build', 6, 0.2), rel('build', 6, 0.55), rel('build', 6, 0.82)]; // build: switches
export const RS = [6, rel('result', 7, 0.3), rel('result', 7, 0.62)];        // result: counter starts
export const LIC = rel('license', 9, 0.55);                                 // license: gloss switch
export const PAID = { on: rel('paid', 10, 0.12), e2: rel('paid', 10, 0.45) };
export const CTA_PRESS = 46;

const cues: Cue[] = [];
const c = (frame: number, file: Cue['file'], volume = 0.1) => cues.push({ frame, file, volume });
const toggleGloss = (f: number) => { c(f, 'click', 0.1); c(f + 7, 'tick', 0.07); };
const toggleHw = (f: number) => { c(f, 'click', 0.1); c(f + 14, 'tick', 0.07); };
TT.scenes.forEach((sc, k) => { if (k === 0) return; c(sc.from - 5, k % 2 ? 'whoosh' : 'swoosh', 0.11); });
// hook
c(5, 'swoosh', 0.09); toggleGloss(HK.g); toggleHw(HK.h); c(HK.b, 'click', 0.1);
// library
for (let i = 0; i < 4; i++) c(S('library').from + 8 + i * 5, 'tick', 0.05);
c(S('library').from + 32, 'hit', 0.13);                                     // key number 1 of 2
c(at(1, 0.55), 'tick', 0.08); c(at(2, 0.35), 'tick', 0.08);
// prompt
c(S('prompt').from + 8, 'swoosh', 0.09); c(S('prompt').from + PROMPT_PRESS, 'click', 0.1);
c(at(3, 0.5), 'tick', 0.08); c(at(3, 0.68), 'tick', 0.08); c(at(3, 0.88), 'tick', 0.08);
// picks
c(S('picks').from + PK.e1 + 2, 'swoosh', 0.08); toggleGloss(S('picks').from + PK.e1 + 14);
c(S('picks').from + PK.e2 - 2, 'swoosh', 0.08); toggleHw(S('picks').from + PK.e2 + 14);
c(S('picks').from + PK.e3 - 2, 'swoosh', 0.08); c(S('picks').from + PK.e3 + 14, 'click', 0.1);
// paste
for (let i = 0; i < 12; i++) c(S('paste').from + PASTE.start + 2 + i * 3, 'keytap', 0.09);
c(S('paste').from + PASTE.press, 'click', 0.1); c(S('paste').from + PASTE.press + 2, 'tick', 0.07);
// build
c(S('build').from + 8, 'swoosh', 0.09); BD.forEach((b) => toggleHw(S('build').from + b));
// result
RS.forEach((r, i) => { if (i === 0) c(S('result').from + r + 14, 'hit', 0.12); else c(S('result').from + r + 14, 'tick', 0.08); toggleGloss(S('result').from + r + 24); }); // key number 2 of 2
// trick
c(at(8, 0.18), 'tick', 0.08); c(at(8, 0.5), 'tick', 0.08); c(at(8, 0.78), 'tick', 0.08);
// license
c(S('license').from + 8, 'swoosh', 0.08); toggleGloss(S('license').from + LIC); c(S('license').from + LIC + 16, 'pop', 0.09);
// paid
c(S('paid').from + 8, 'swoosh', 0.08); toggleHw(S('paid').from + PAID.on); c(S('paid').from + PAID.e2 - 2, 'swoosh', 0.08); c(at(10, 0.8), 'tick', 0.08);
// cta
c(S('cta').from + 36, 'tick', 0.08); c(S('cta').from + CTA_PRESS, 'click', 0.1); c(S('cta').from + 62, 'pop', 0.09);
export const CUES = cues.sort((a, b) => a.frame - b.frame);
