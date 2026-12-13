// AutoEpisode — videos built from a scene plan (episode.json) instead of hand-written scenes.
// Same house style as src/videos/rosa-parks: Matte Tactile, fast cuts on the voice, one accent, a sound on every motion.
// The app's video editor writes episode.json + voice.timings.json into this folder, then renders the `AutoEpisode` composition.
import React from 'react';
import { AbsoluteFill, Easing, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { AccentContext } from '../../shared/Accent';
import { KineticText } from '../../shared/KineticText';
import { Counter } from '../../shared/Counter';
import { Cursor } from '../../shared/Cursor';
import { FastScene, InFx, OutFx } from '../../shared/FastScene';
import { SfxTrack, Voice } from '../../shared/Audio';
import { Cue } from '../../shared/timing';
import { buildCuts, CutDef } from '../../shared/cutTiming';
import {
  M, MatteBackground, MatteGrain, Plate, Pill, IconTile, MediaFrame, MatteRippleRings, MatteStateSwitch, SwitchIcons, SwitchLabel,
  UvNeuButton, MatteDotRing, Callout, PlateWipe,
} from '../../shared/matte';
import { FONT, SPRING_GLASS } from '../../shared/theme';
import { CaptionScene, Word } from './styles/Captions';
import { ShapeScene, Char } from './styles/Shapes';
import { DrawBody, DrawScene, DRAW_KINDS, DRAW_H } from './styles/Draw';
import { GritBackground, GritBody, GritCaptions, GritScene } from './styles/Grit';
import { LegendBackground, LegendBody, LegendCaptions, LegendScene } from './styles/Legend';
import { BuildBackground, BuildBody, BuildCaptions, BuildScene, BuildTracker } from './styles/Build';
import { ToonEpisode, ToonInfo, ToonLine } from './styles/Toon';
import { SagaEpisode, SagaG, SagaScene } from './styles/Saga';
import { AnimEpisode, AnimInfo, AnimLine } from './styles/Anim';
import { StoryBeat, StoryEpisode, StoryInfo, StoryLine, StoryLook } from './styles/Story';
import { LogoOutro, OUTRO_FRAMES } from './styles/Outro';
import { FormatEpisode, FmtBeat, FmtInfo, FmtLine, FORMAT_LOOKS } from './styles/Formats';
import { Sequence } from 'remotion';
import { GEN, GEN_SLUG } from './gen';
import { GenBoundary, GenProps, imageLookup } from './genkit';
import ep from './episode.json';
import tj from './voice.timings.json';

export type Kind = 'image' | 'big' | 'date' | 'icon' | 'count' | 'keys' | 'switch' | 'quote' | 'dots' | 'person' | 'cta'
  | 'say' | 'punch' | 'duo' | 'solo' | 'together' | 'versus' | 'object' | 'text'
  | 'prop' | 'crowd' | 'timeline' | 'headline' | 'erase' | 'spark' | 'journey' | 'rise' | 'grit' | 'legend' | 'build' | 'toon' | 'saga' | 'anim' | 'story';
export type Style = 'matte' | 'captions' | 'shapes' | 'grit' | 'legend' | 'build' | 'toon' | 'saga' | 'anim' | StoryLook;
export type AutoScene = CutDef & {
  kind: Kind; title?: string[]; accent?: string[]; key?: string;           // key = phrase in the sentence where the main motion lands
  image?: string; grade?: 'matte' | 'mono'; focus?: string; illustration?: boolean; orientation?: 'portrait' | 'landscape' | 'square';
  pill?: string; icon?: string; value?: number; from?: number; unit?: string; prefix?: string; suffix?: string; label?: string;
  word?: string; fromIcon?: string; toIcon?: string; fromLabel?: string; toLabel?: string; lines?: string[]; by?: string; name?: string; role?: string;
  wipe?: boolean; style?: Style; left?: Char; right?: Char; prop?: string; bg?: number;
  mark?: string; count?: number; highlight?: number; win?: 'left' | 'right'; points?: { label: string; sub?: string }[];
  headline?: string; masthead?: string; stamp?: string; text?: string; fromPlace?: string; toPlace?: string; grit?: GritScene; legend?: LegendScene; build?: BuildScene;
  saga?: SagaG; story?: StoryBeat;
  toon?: { who: string; emo: string; gesture: string; laugh: boolean; shot: 'wide' | 'close'; cta: boolean };
  anim?: { set: string; who: string[]; talker: string; emo: string; action: string; prop: string; fx: string; shot: 'wide' | 'close'; cta: boolean };
};
type Episode = { slug: string; title: string; voice: string; accent: string; style?: Style; scenes: AutoScene[];
  look?: { bg: string; ink: string; sub: string; accent: string; font: string }; images?: { name: string; src: string }[]; brand?: string;
  imageFor?: Record<string, string>; noImage?: string[]; track?: string[]; toon?: ToonInfo | null; anim?: AnimInfo | null; story?: StoryInfo | null; fmt?: FmtInfo | null };
const E = ep as unknown as Episode;
const ACCENT = E.accent || '#B5471F';

// ── timing: one cut table on the real voice-over ──
export const TT = buildCuts(tj as any, E.scenes.map(({ id, s, w, beat }) => ({ id, s, w, beat })));
// every video ends on the brand's logo card (the gold looks close on their own gold emblem)
const HAS_OUTRO = !!String((E as any).logo || '').trim() && E.style !== 'legend' && E.style !== 'saga';
export const DURATION = TT.total + (HAS_OUTRO ? OUTRO_FRAMES : 0);
const scene = (id: string) => TT.S(id);
const styleOf = (sc: AutoScene): Style => sc.style ?? E.style ?? 'matte';
// every spoken word with the frame it's heard (character-proportional inside its sentence) — drives the captions style
const WORDS: Word[] = (tj as any).sentences.flatMap((st: any, i: number) => {
  if (st.words?.length) return st.words.map((x: any) => ({ w: x[0], f: Math.round(x[1] * 30) }));  // real spoken times
  const say: string = st.say; const sf = TT.sf(i), ef = TT.ef(i); let pos = 0;
  return say.split(/\s+/).filter(Boolean).map((w: string) => { const k = say.indexOf(w, pos); pos = k + w.length; return { w, f: Math.round(sf + (ef - sf) * k / Math.max(1, say.length)) }; });
});
const wordsIn = (from: number, dur: number): Word[] => WORDS.filter((x) => x.f >= from - 2 && x.f < from + dur).map((x) => ({ w: x.w, f: x.f - from }));
// frame (relative to the scene) where the scene's key phrase is heard; falls back to `fallback`
const keyAt = (sc: AutoScene, fallback: number) => {
  const st = scene(sc.id);
  let rel = fallback;
  if (sc.key) { try { rel = TT.rw(sc.id, sc.s, sc.key); } catch { rel = fallback; } }
  return Math.max(4, Math.min(rel, st.dur - 10));
};

// frame (inside the scene) where each item's word is heard — items pop in on their words
const beatsFor = (sc: AutoScene): (number | undefined)[] => {
  const g: any = sc.kind === 'grit' ? sc.grit : sc.kind === 'build' ? sc.build : sc.legend;
  if (!g) return [];
  const list: any[] = [...(g.items ?? []), ...(g.points ?? []), ...(g.items?.length || g.points?.length ? [] : [g.left, g.right])];
  const dur = scene(sc.id).dur;
  const n = Math.max(1, list.length);
  return list.map((x, i) => {
    // every element must be on screen well before the scene ends: at the latest, the items are spread over the first 60%
    const latest = Math.round(6 + (dur * 0.6 - 6) * (i / n));
    if (sc.kind === 'build' && (!x || !x.word)) return Math.max(4, latest);
    if (!x || !x.word) return undefined;
    try {
      const w = TT.rw(sc.id, sc.s, x.word);
      return sc.kind === 'build' ? Math.max(2, Math.min(w, latest)) : Math.max(2, Math.min(w, dur - 8));
    } catch { return sc.kind === 'build' ? Math.max(4, latest) : undefined; }
  });
};
const CTA_FROM = (() => { const c = E.scenes.find((x) => (x.grit?.layout ?? x.legend?.layout ?? x.build?.layout) === 'cta'); return c ? scene(c.id).from : 1e9; })();

// ── layout helpers (safe zone is 856 × 1320; content column 800 wide) ──
const col: React.CSSProperties = { position: 'absolute', left: 28, width: 800 };
const longest = (lines: string[]) => Math.max(...lines.map((l) => l.length), 1);
const sizeFor = (lines: string[], max = 120) => {
  const n = longest(lines);
  const s = n <= 7 ? 120 : n <= 10 ? 112 : n <= 13 ? 96 : n <= 16 ? 84 : n <= 19 ? 72 : n <= 23 ? 62 : 54;
  return Math.min(max, lines.length >= 3 ? s - 10 : s);
};
const Head: React.FC<{ lines?: string[]; accent?: string[]; top?: number; max?: number; at?: number }> = ({ lines, accent = [], top = 20, max = 120, at = 1 }) =>
  lines && lines.length ? <div style={{ ...col, top }}><KineticText lines={lines} size={sizeFor(lines, max)} at={at} accentWords={accent} /></div> : null;
const headH = (lines?: string[], max = 120) => (lines && lines.length ? lines.length * sizeFor(lines, max) * 1.12 + 60 : 0);
const center = (top: number, el: React.ReactNode, gap = 28) => <div style={{ ...col, top, display: 'flex', justifyContent: 'center', gap }}>{el}</div>;

// letter keycap (raised, presses in) — from the reference video
const Key: React.FC<{ ch: string; size?: number; enterAt?: number; pressAt?: number }> = ({ ch, size = 280, enterAt = 0, pressAt = 9999 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const e = Easing.bezier(0.42, 0, 0.58, 1);
  const p = interpolate(f, [pressAt, pressAt + 6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e });
  const off = size * 0.07 * (1 - p), blur = size * 0.2;
  return (
    <div style={{ width: size, height: size, borderRadius: size * 0.24, background: M.bg, border: `2px solid ${M.rim}`,
      boxShadow: `${off}px ${off}px ${blur}px rgba(176,176,182,${1 - p}), -${off}px -${off}px ${blur}px rgba(255,255,255,${1 - p}), inset ${6 * p}px ${6 * p}px ${blur * 0.5}px rgba(188,188,188,${p}), inset -${6 * p}px -${6 * p}px ${blur * 0.5}px rgba(255,255,255,${p})`,
      opacity: interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }), transform: `translateY(${(1 - s) * 40}px) scale(${(0.94 + 0.06 * s) * (1 - 0.03 * p)})`,
      display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontSize: size * 0.56, fontWeight: 800, color: p > 0.5 ? ACCENT : M.ink, textShadow: '0 2px 0 rgba(255,255,255,0.9)' }}>{ch}</div>
  );
};

// ── one renderer per scene kind ──
const render = (sc: AutoScene): React.ReactNode => {
  const k = keyAt(sc, 12);
  const title = sc.title, acc = sc.accent ?? [];
  if (sc.kind === 'grit' && sc.grit) return <GritBody sc={sc.grit} dur={scene(sc.id).dur} k={k} beats={beatsFor(sc)} />;
  if (sc.kind === 'legend' && sc.legend) return <LegendBody sc={sc.legend} dur={scene(sc.id).dur} k={k} beats={beatsFor(sc)} />;
  if (sc.kind === 'build' && sc.build) return <BuildBody sc={sc.build} dur={scene(sc.id).dur} k={k} beats={beatsFor(sc)} />;
  if (DRAW_KINDS.includes(sc.kind) && (sc.kind !== 'versus' || styleOf(sc) === 'matte')) {
    const top = Math.max(headH(title, 92) + 50, Math.round((1320 - (DRAW_H[sc.kind] ?? 600)) / 2) + 40);
    return <>
      <Head lines={title} accent={acc} max={92} />
      <DrawBody sc={sc as unknown as DrawScene} top={top} k={k} dur={scene(sc.id).dur} A={ACCENT} />
    </>;
  }
  switch (sc.kind) {
    case 'image': {
      const portrait = sc.orientation === 'portrait';
      const top = Math.max(200, headH(title, 104));
      const w = portrait ? 620 : 780, h = portrait ? Math.min(830, 1240 - top - 110) : 585, x = portrait ? 118 : 38;
      return <>
        <Head lines={title} accent={acc} max={104} />
        <MediaFrame src={sc.image!} x={x} y={top} w={w} h={h} enterAt={2} bezel="plate" grade={sc.grade ?? 'matte'} focus={sc.focus ?? (portrait ? '50% 25%' : undefined)} />
        {(sc.illustration || sc.pill) && center(top + h + 34, <Pill enterAt={Math.min(k, 22)} accent={!sc.illustration}>{sc.illustration ? 'Illustration' : sc.pill}</Pill>)}
      </>;
    }
    case 'big':
      return <>
        <Head lines={title} accent={acc} />
        {center(Math.max(360, headH(title) + 90), <MatteRippleRings size={540} text={sc.label} icon={sc.icon ?? 'sparkles'} startAt={Math.min(k, 10)} cycle={40} amount={0.22} />)}
      </>;
    case 'date':
      return <>
        <Head lines={title} accent={acc} max={88} />
        <Plate enterAt={0} style={{ left: 148, top: title?.length ? 300 : 160, width: 560, height: 560 }}>
          <div style={{ position: 'absolute', top: 50, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 52, fontWeight: 700, letterSpacing: '0.12em', color: M.sub }}>{(sc.label ?? '').toUpperCase()}</div>
          <div style={{ position: 'absolute', top: 140, width: '100%' }}>
            <Counter from={sc.from ?? Math.max(0, (sc.value ?? 0) - 20)} to={sc.value ?? 0} start={Math.min(k, 8)} dur={16} size={(sc.value ?? 0) >= 1000 ? 200 : 260} color={ACCENT} format={(v) => String(Math.round(v))} />
          </div>
          {sc.pill && <div style={{ position: 'absolute', top: 430, width: '100%', display: 'flex', justifyContent: 'center' }}><Pill enterAt={Math.min(k + 16, 40)} accent>{sc.pill}</Pill></div>}
        </Plate>
      </>;
    case 'icon':
      return <>
        <Head lines={title} accent={acc} top={60} />
        {center(Math.max(470, headH(title) + 100), <IconTile name={sc.icon ?? 'star'} size={260} enterAt={2} pressAt={k} accent hold={30} />)}
        {sc.pill && center(820, <Pill enterAt={k + 10} accent>{sc.pill}</Pill>)}
      </>;
    case 'count': {
      const big = Math.abs(sc.value ?? 0) >= 10000;
      return <>
        <Head lines={title} accent={acc} max={80} />
        <Plate enterAt={0} style={{ left: 38, top: Math.max(220, headH(title, 80) + 20), width: 780, height: 520 }}>
          <div style={{ position: 'absolute', top: 80, width: '100%' }}>
            <Counter from={sc.from ?? 0} to={sc.value ?? 0} start={k} dur={24} size={big ? 170 : 240} color={ACCENT} prefix={sc.prefix ?? ''} suffix={sc.suffix ?? ''}
              format={(v) => Math.round(v).toLocaleString('en-US')} />
          </div>
          {sc.unit && <div style={{ position: 'absolute', top: 360, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 60, fontWeight: 700, color: M.ink }}>{sc.unit}</div>}
        </Plate>
        {sc.pill && center(860, <Pill enterAt={k + 26} accent>{sc.pill}</Pill>)}
      </>;
    }
    case 'keys': {
      const chars = (sc.word ?? 'YES').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 4).split('');
      const size = chars.length <= 2 ? 280 : chars.length === 3 ? 230 : 180;
      return <>
        <Head lines={title} accent={acc} top={40} />
        {center(Math.max(380, headH(title) + 80), <>{chars.map((ch, i) => <Key key={i} ch={ch} size={size} enterAt={2 + i * 4} pressAt={k + i * 6} />)}</>, chars.length > 2 ? 22 : 48)}
      </>;
    }
    case 'switch':
      return <>
        <Head lines={title} accent={acc} top={30} max={96} />
        {center(Math.max(450, headH(title, 96) + 120), <MatteStateSwitch scale={3.3} toggleAt={k}
          a={{ face: { icon: sc.fromIcon ?? 'lock', color: '#8b8f97' }, track: '#d3d5d9', layer: sc.fromLabel ? <SwitchLabel text={sc.fromLabel.toUpperCase().slice(0, 7)} side="right" color="#6b717b" /> : <SwitchIcons icons={['minus']} side="right" color="#6b717b" /> }}
          b={{ face: { icon: sc.toIcon ?? 'check', color: ACCENT }, track: '#2b2f36', layer: sc.toLabel ? <SwitchLabel text={sc.toLabel.toUpperCase().slice(0, 7)} side="left" color="#F5F7FA" /> : <SwitchIcons icons={['star']} side="left" color="#F5F7FA" tone="dark" /> }} />)}
        {sc.pill && center(780, <Pill enterAt={k + 12} accent>{sc.pill}</Pill>)}
      </>;
    case 'quote':
      return <Callout x={28} y={180} w={800} h={640} lines={(sc.lines ?? title ?? []).slice(0, 5)} by={sc.by} size={54} accentWords={acc} enterAt={2} />;
    case 'dots':
      return <>
        <Head lines={title} accent={acc} />
        {center(Math.max(380, headH(title) + 60), <MatteDotRing size={500} label={sc.label} startAt={6} cycle={48} />)}
      </>;
    case 'person':
      return <>
        <Head lines={title} accent={acc} max={88} />
        <Plate enterAt={2} style={{ left: 38, top: Math.max(300, headH(title, 88) + 30), width: 780, height: 450 }}>
          <div style={{ position: 'absolute', left: 0, right: 0, top: 50, display: 'flex', justifyContent: 'center' }}><IconTile name={sc.icon ?? 'user'} size={170} enterAt={6} pressAt={k} accent /></div>
          <div style={{ position: 'absolute', top: 250, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: (sc.name ?? '').length > 16 ? 52 : 64, fontWeight: 700, color: M.ink, textShadow: '0 1px 0 rgba(255,255,255,0.9)' }}>{sc.name}</div>
          {sc.role && <div style={{ position: 'absolute', top: 340, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 40, fontWeight: 600, color: M.sub }}>{sc.role}</div>}
        </Plate>
        {sc.pill && center(860, <Pill enterAt={k + 10}>{sc.pill}</Pill>)}
      </>;
    case 'cta':
    default: {
      const press = Math.min(18, scene(sc.id).dur - 12);
      return <>
        <Head lines={title ?? ['Follow for', 'more']} accent={acc.length ? acc : ['more']} top={60} max={96} />
        <Plate enterAt={2} style={{ left: 108, top: 420, width: 640, height: 330 }}><div style={{ position: 'absolute', left: 35, top: 78 }}><UvNeuButton label="Follow" scale={3} pressAt={press} /></div></Plate>
        {E.brand ? center(800, <Pill enterAt={10}>{E.brand}</Pill>) : null}
        <Cursor path={[{ x: 720, y: 950, f: 0 }, { x: 440, y: 600, f: press - 2 }]} clicks={[press]} />
      </>;
    }
  }
};

// ── transitions: chosen per kind, slides paired with the next scene, never the same pair 3× in a row ──
const IN_BY_KIND: Record<Kind, InFx[]> = {
  say: ['zoomIn', 'rise', 'slideUp'], punch: ['zoomIn'], duo: ['slideLeft', 'rise'], solo: ['rise', 'zoomIn'], together: ['zoomIn', 'rise'],
  versus: ['slideLeft', 'zoomIn'], object: ['zoomIn', 'rise'], text: ['rise', 'slideUp'],
  image: ['iris', 'slideUp', 'rise'], big: ['zoomIn', 'rise'], date: ['slideLeft', 'rise'], icon: ['slideUp', 'rise', 'zoomIn'],
  count: ['slideLeft', 'zoomIn'], keys: ['zoomIn', 'rise'], switch: ['slideUp', 'rise'], quote: ['rise', 'slideLeft'],
  dots: ['rise', 'zoomIn'], person: ['slideLeft', 'rise'], cta: ['iris'],
  prop: ['zoomIn', 'rise'], crowd: ['rise', 'slideUp'], timeline: ['slideLeft', 'rise'], headline: ['slideUp', 'zoomIn'],
  erase: ['rise', 'zoomIn'], spark: ['zoomIn', 'iris'], journey: ['slideLeft', 'rise'], rise: ['slideUp', 'rise'],
  grit: ['zoomIn', 'slideUp', 'slideLeft', 'zoomIn', 'rise'],
  legend: ['zoomIn', 'iris', 'slideUp', 'zoomIn', 'slideLeft'],
  build: ['zoomIn', 'slideUp', 'zoomIn', 'slideLeft', 'rise'],
  toon: ['rise'],
  anim: ['rise'],
  saga: ['rise'], story: ['rise'],
};
const FX: { inFx: InFx; outFx: OutFx }[] = (() => {
  const ins: InFx[] = [];
  E.scenes.forEach((sc, i) => {
    const opts = IN_BY_KIND[sc.kind] ?? ['rise'];
    let pick = opts[i % opts.length];
    if (i >= 2 && ins[i - 1] === pick && ins[i - 2] === pick) pick = opts[(i + 1) % opts.length] === pick ? 'rise' : opts[(i + 1) % opts.length];
    ins.push(i === 0 ? 'none' : pick);
  });
  return E.scenes.map((sc, i) => {
    const next = ins[i + 1];
    const outFx: OutFx = i === E.scenes.length - 1 ? 'none' : next === 'slideLeft' ? 'slideLeft' : next === 'slideUp' ? 'slideUp' : next === 'zoomIn' ? 'zoomOut' : 'fade';
    return { inFx: ins[i], outFx };
  });
})();

// ── sound: a whoosh into every cut + one sound per motion, de-duplicated like the reference ──
const cues: Cue[] = [];
const c = (frame: number, file: Cue['file'], volume = 0.1) => { if (frame >= 0 && frame < DURATION) cues.push({ frame, file, volume }); };
TT.scenes.forEach((s, i) => { if (i) c(s.from - 4, i % 2 ? 'whoosh' : 'swoosh', 0.1); });
c(4, 'swoosh', 0.08);
E.scenes.forEach((sc) => {
  const A = scene(sc.id).from, k = keyAt(sc, 12);
  switch (sc.kind) {
    case 'image': c(A + 6, 'swoosh', 0.08); c(A + 22, 'tick', 0.07); break;
    case 'big': c(A + 6, 'pop', 0.08); c(A + Math.min(k, 10), 'tick', 0.06); break;
    case 'date': for (let i = 0; i < 3; i++) c(A + Math.min(k, 8) + i * 5, 'tick', 0.05); c(A + Math.min(k, 8) + 18, 'pop', 0.08); break;
    case 'icon': c(A + 6, 'tick', 0.07); c(A + k, 'click', 0.1); if (sc.pill) c(A + k + 10, 'pop', 0.08); break;
    case 'count': for (let i = 0; i < 5; i++) c(A + k + i * 5, 'tick', 0.05); c(A + k + 24, 'hit', 0.12); break;
    case 'keys': { const n = Math.min(4, (sc.word ?? 'YES').length); for (let i = 0; i < n; i++) c(A + k + i * 6, 'click', 0.1); break; }
    case 'switch': c(A + k, 'click', 0.1); c(A + k + 14, 'tick', 0.07); c(A + k + 18, 'hit', 0.11); break;
    case 'quote': c(A + 6, 'pop', 0.08); break;
    case 'dots': c(A + 6, 'keytap', 0.08); break;
    case 'person': c(A + 6, 'tick', 0.07); c(A + k, 'click', 0.1); break;
    case 'cta': c(A + 10, 'tick', 0.07); c(A + Math.min(18, scene(sc.id).dur - 12), 'click', 0.1); break;
    case 'legend': {
      const L = sc.legend?.layout; const n = Math.min(4, (sc.legend?.items ?? sc.legend?.points ?? []).length);
      if (L === 'title' || L === 'year' || L === 'stat') { c(A + 4, 'hit', 0.12); c(A + Math.max(6, k), 'riser', 0.05); }
      else if (L === 'portrait' || L === 'photo' || L === 'place') { c(A + 2, 'swoosh', 0.09); c(A + 4, 'hit', 0.08); }
      else if (L === 'cta') { c(A + 2, 'riser', 0.07); c(A + 10, 'hit', 0.12); }
      else c(A + 3, 'pop', 0.07);
      for (let i = 0; i < n; i++) c(A + 7 + i * 4, 'tick', 0.05);
      if (L === 'versus') c(A + k, 'hit', 0.1);
      break;
    }
    case 'grit': {
      const L = sc.grit?.layout; const n = Math.min(4, (sc.grit?.items ?? []).length);
      c(A + 3, 'pop', 0.07);
      for (let i = 0; i < n; i++) c(A + 8 + i * 5, 'tick', 0.05);
      if (L === 'stat') { for (let i = 0; i < 5; i++) c(A + Math.max(4, k - 6) + i * 4, 'tick', 0.05); c(A + Math.max(4, k - 6) + 22, 'hit', 0.1); }
      else if (L === 'cta') c(A + Math.min(20, scene(sc.id).dur - 14), 'click', 0.11);
      else if (L !== 'hook' && L !== 'image') c(A + k, 'click', 0.08);
      break;
    }
    case 'build': {
      const L = sc.build?.layout; const its = sc.build?.items ?? []; const bt = beatsFor(sc);
      c(A + 3, 'pop', 0.06);
      if (L === 'terminal' || L === 'code' || L === 'chat') its.forEach((x, i) => { const at = A + (bt[i] ?? 6 + i * 12); for (let j = 0; j < 4; j++) c(at + j * 3, 'keytap', 0.045); });
      else if (L === 'window') its.forEach((x, i) => { const at = A + (bt[i] ?? 10 + i * 10); if (x.value === '@button') c(at, 'click', 0.12); else for (let j = 0; j < 3; j++) c(at + j * 3, 'keytap', 0.045); });
      else if (L === 'stat') { for (let i = 0; i < 6; i++) c(A + 4 + i * 4, 'tick', 0.05); c(A + Math.max(26, k), 'hit', 0.1); }
      else if (L === 'cta') { c(A + 22, 'keytap', 0.05); c(A + Math.min(42, scene(sc.id).dur - 10), 'click', 0.11); }
      else if (L === 'hook') c(A + 4, 'hit', 0.08);
      else its.slice(0, 5).forEach((x, i) => c(A + (bt[i] ?? 8 + i * 10), 'tick', 0.06));
      if (L === 'versus') c(A + (bt[1] ?? 22), 'pop', 0.08);
      break;
    }
    case 'say': c(A + 4, 'tick', 0.05); break;
    case 'punch': c(A + Math.min(k, 6), 'hit', 0.12); break;
    case 'prop': c(A + 4, 'pop', 0.08); if (sc.mark) c(A + k, 'hit', 0.11); else c(A + k, 'tick', 0.07); break;
    case 'crowd': for (let i = 0; i < 4; i++) c(A + 3 + i * 4, 'tick', 0.04); c(A + k, 'pop', 0.1); break;
    case 'timeline': c(A + 4, 'tick', 0.06); c(A + Math.min(k, 10), 'riser', 0.06); c(A + Math.min(k, 10) + 24, 'pop', 0.09); break;
    case 'headline': for (let i = 0; i < 6; i++) c(A + 6 + i * 4, 'keytap', 0.05); if (sc.stamp) c(A + k, 'hit', 0.13); break;
    case 'erase': c(A + 4, 'keytap', 0.06); c(A + k, 'swoosh', 0.09); break;
    case 'spark': c(A + Math.min(k, 12), 'hit', 0.11); c(A + Math.min(k, 12) + 10, 'riser', 0.06); break;
    case 'journey': c(A + Math.min(k, 8), 'swoosh', 0.08); c(A + Math.min(k, 8) + 38, 'pop', 0.09); break;
    case 'rise': c(A + Math.min(k, 8), 'riser', 0.07); c(A + Math.min(k, 8) + 26, 'pop', 0.09); break;
    case 'duo': case 'versus': case 'solo': case 'together': case 'object': case 'text': {
      const d = scene(sc.id).dur, b1 = Math.min(Math.max(8, k), d - 30), b2 = Math.min(b1 + 22, d - 12);
      c(A + 4, 'pop', 0.07); c(A + b1, 'pop', 0.09); if (sc.kind === 'duo' || sc.kind === 'versus') c(A + b2, 'pop', 0.08); break;
    }
  }
  if (sc.wipe) c(A - 2, 'riser', 0.06);
});
const RANK: Record<string, number> = { hit: 6, click: 5, pop: 4, keytap: 3, riser: 3, whoosh: 2, swoosh: 2, tick: 1 };
const same = (a: Cue, b: Cue) => (a.file === b.file && (a.file === 'tick' || a.file === 'keytap')) || (a.file === 'click' && (b.file === 'tick' || b.file === 'click'));
const kept: Cue[] = [];
for (const q of cues.sort((a, b) => a.frame - b.frame)) {
  const prev = kept[kept.length - 1];
  if (prev && q.frame - prev.frame < 6 && !same(prev, q)) { if (RANK[q.file] > RANK[prev.file]) kept[kept.length - 1] = q; continue; }
  kept.push(q);
}
export const CUES = kept;

const LOOK = E.look ?? { bg: '#E4E5E8', ink: '#1C1D21', sub: '#6B717B', accent: ACCENT, font: FONT };
const IMG = imageLookup(E.images ?? []);

const Backdrop: React.FC = () => <>{E.style === 'build' ? <BuildBack /> : E.style === 'legend' ? <LegendBackground /> : E.style === 'grit' ? <GritBackground />
        : GEN_SLUG === E.slug && Object.keys(GEN).length > 0 ? <AbsoluteFill style={{ background: LOOK.bg }} />
        : (E.style ?? 'matte') === 'captions' ? <AbsoluteFill style={{ background: '#0E0F13' }} />
        : E.style === 'shapes' ? <AbsoluteFill style={{ background: '#FFF3E4' }} /> : <MatteBackground />}</>;
// builder community: light/dark sections cross-fade, the tracker follows the explanation, framed key words in the captions
const lightAt = (f: number) => {
  let v = 0;
  for (const sc of E.scenes) {
    const st = scene(sc.id);
    if (f >= st.from - 6) v = interpolate(f, [st.from - 6, st.from + 2], [v, sc.build?.tone === 'light' ? 1 : 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  }
  return v;
};
const stepAt = (f: number) => { let t = 0; for (const sc of E.scenes) if (f >= scene(sc.id).from && typeof sc.build?.t === 'number') t = sc.build.t; return t; };
const BUILD_KEYS = new Set(E.scenes.flatMap((sc) => sc.build?.accent ?? []).flatMap((a) => a.toLowerCase().split(/\s+/)).map((w) => w.replace(/[^a-z0-9.+#-]/g, '')).filter((w) => w.length > 1));
const BuildBack: React.FC = () => { const f = useCurrentFrame(); return <BuildBackground light={lightAt(f)} />; };
const BuildChrome: React.FC = () => {
  const f = useCurrentFrame();
  const light = lightAt(f);
  return <>
    {f < CTA_FROM ? <BuildTracker track={E.track ?? []} step={stepAt(f)} light={light} /> : null}
    <BuildCaptions words={WORDS} hideFrom={CTA_FROM} keys={BUILD_KEYS} light={light} />
  </>;
};
const SceneLayer: React.FC = () => <>
{TT.scenes.map((s, i) => {
        const sc = E.scenes[i];
        const st = styleOf(sc), k = keyAt(sc, 12);
        const el = st === 'captions' ? <CaptionScene sc={sc} words={wordsIn(s.from, s.dur)} dur={s.dur} accent={ACCENT} k={k} />
          : st === 'shapes' ? <ShapeScene sc={sc} dur={s.dur} accent={ACCENT} k={k} index={i} /> : render(sc);
        const Gen = GEN_SLUG === E.slug ? GEN[sc.id] : undefined;
        if (Gen) {  // a scene Greenday designed for this line; the drawn scene is the safety net
          const st2 = scene(sc.id);
          const props: GenProps = { dur: s.dur, k, say: (tj as any).sentences[sc.s]?.say ?? '', words: wordsIn(s.from, s.dur),
            ...LOOK, img: E.noImage?.includes(sc.id) ? () => undefined
              : E.imageFor?.[sc.id] ? () => staticFile(E.imageFor![sc.id]) : IMG };
          return <FastScene key={s.id} from={s.from} dur={st2.dur} inFx={FX[i].inFx} outFx={FX[i].outFx} enter={i > 0} full p1={1.02}>
            <GenBoundary fallback={<div style={{ position: 'absolute', left: 64, top: 220, width: 856, height: 1320 }}>{el}</div>}><Gen {...props} /></GenBoundary>
          </FastScene>;
        }
        return <FastScene key={s.id} from={s.from} dur={s.dur} inFx={FX[i].inFx} outFx={FX[i].outFx} enter={i > 0}
          p1={E.style === 'build' ? 1.06 : E.style === 'grit' || E.style === 'legend' ? 1.09 : 1.05}>{el}</FastScene>;
      })}
      {E.scenes.map((sc) => sc.wipe ? <PlateWipe key={'w' + sc.id} at={Math.max(0, scene(sc.id).from - 9)} /> : null)}
</>;

// ── horizontal 16:9 (long-form YouTube): the brand background fills the frame, the scene visuals sit on the right as a
// 9:16 stage, the narration runs on the left with the spoken word lit, photo scenes get their photo as a dim backdrop ──
const EW = (E as any).width ?? 1080, EH = (E as any).height ?? 1920;
const LAND = EW > EH;
// the scenes' safe zone (856 × 1320 at 64, 220 in the 9:16 frame) is scaled up to fill the right-hand side
const STAGE_S = (EH * 0.84) / 1320, ZONE_X = EW - 856 * STAGE_S - 110, STAGE_X = ZONE_X;
const STAGE_LEFT = ZONE_X - 64 * STAGE_S, STAGE_TOP = (EH - 1320 * STAGE_S) / 2 - 220 * STAGE_S + 24;
const LEGEND = E.style === 'legend';
const SERIF_L = '"Bodoni Moda", "Didot", "Times New Roman", serif';
const MONO_G = '"JetBrains Mono", "SF Mono", Menlo, monospace';
const PHRASES: Word[][] = (() => {  // narration in readable phrases: a new phrase at a sentence end or every ~11 words
  const out: Word[][] = []; let cur: Word[] = [];
  WORDS.forEach((w) => { cur.push(w); if (cur.length >= 11 || /[.!?]$/.test(w.w)) { out.push(cur); cur = []; } });
  if (cur.length) out.push(cur);
  return out;
})();
const LandText: React.FC = () => {
  const f = useCurrentFrame();
  const gi = PHRASES.findIndex((g, i) => f >= g[0].f - 4 && (i === PHRASES.length - 1 || f < PHRASES[i + 1][0].f - 4));
  if (gi < 0 || f >= CTA_FROM) return null;
  const g = PHRASES[gi];
  const t = interpolate(f, [g[0].f - 4, g[0].f + 4], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const chap = [...E.scenes].reverse().find((x) => (x as any).chapter && scene(x.id).from <= f);
  const accent = LEGEND ? '#C2A469' : E.style === 'build' ? '#78977F' : '#A6FF4D';
  return (
    <div style={{ position: 'absolute', left: 120, top: 0, width: STAGE_X - 200, height: EH, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
      {chap ? <div style={{ fontFamily: LEGEND ? SERIF_L : E.style === 'build' ? '"Inter", sans-serif' : MONO_G, fontWeight: 700, fontSize: 26, letterSpacing: LEGEND ? '0.32em' : '0.12em',
        color: accent, opacity: 0.85, marginBottom: 34, textTransform: 'uppercase' }}>
        {'Chapter ' + (chap as any).chapter}<span style={{ display: 'inline-block', width: 70, height: 2, background: accent, opacity: 0.6, margin: '0 0 7px 22px' }} />
      </div> : null}
      <div style={{ opacity: t, transform: `translateY(${(1 - t) * 18}px)`, fontFamily: LEGEND ? SERIF_L : E.style === 'build' ? '"Inter", sans-serif' : MONO_G, fontWeight: LEGEND ? 700 : 700,
        fontSize: LEGEND ? 64 : 54, lineHeight: 1.22, letterSpacing: LEGEND ? '0' : '-0.02em' }}>
        {g.map((w, i) => {
          const said = f >= w.f - 2;
          const on = said && (i === g.length - 1 || f < g[i + 1].f - 2);
          return <span key={i} style={{ color: on ? (LEGEND ? '#E6D3A3' : E.style === 'build' ? '#9CC4A5' : '#A6FF4D') : said ? (LEGEND ? '#EAE0CB' : '#E9ECE7') : 'rgba(234,224,203,0.32)',
            textShadow: on ? (LEGEND ? '0 0 22px rgba(194,164,105,0.45)' : '0 0 20px rgba(166,255,77,0.4)') : '0 4px 18px rgba(0,0,0,0.9)' }}>{w.w} </span>;
        })}
      </div>
    </div>
  );
};
const PhotoBackdrop: React.FC = () => {
  const f = useCurrentFrame();
  return <>{E.scenes.map((sc) => {
    const src = (sc.legend as any)?.image || (sc.grit as any)?.image;
    if (!src) return null;
    const st = scene(sc.id);
    if (f < st.from - 8 || f > st.from + st.dur + 8) return null;
    const o = interpolate(f, [st.from - 8, st.from + 6, st.from + st.dur - 4, st.from + st.dur + 8], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
    return <AbsoluteFill key={'bd' + sc.id} style={{ opacity: o * 0.55 }}>
      <img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'blur(14px) brightness(0.45) saturate(0.8)',
        transform: `scale(${1.08 + 0.04 * (f - st.from) / Math.max(1, st.dur)})` }} />
      <AbsoluteFill style={{ background: 'linear-gradient(90deg, rgba(0,0,0,0.82) 0%, rgba(0,0,0,0.45) 55%, rgba(0,0,0,0.25) 100%)' }} />
    </AbsoluteFill>;
  })}</>;
};

// ── horizontal 16:9 for the builder community: spoken phrase + progress steps on the left, the full scene on the right ──
const BL_S = 0.8;  // the vertical scene area (y 600-1860 of the 9:16 design) scaled into the right-hand side
const BuildLandLeft: React.FC = () => {
  const f = useCurrentFrame();
  const gi = PHRASES.findIndex((g, i) => f >= g[0].f - 4 && (i === PHRASES.length - 1 || f < PHRASES[i + 1][0].f - 4));
  const g = gi >= 0 ? PHRASES[gi] : [];
  const t = g.length ? interpolate(f, [g[0].f - 4, g[0].f + 4], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : 0;
  const track = E.track ?? []; const at = stepAt(f);
  if (f >= CTA_FROM) return null;
  return (
    <div style={{ position: 'absolute', left: 110, top: 0, width: 760, height: EH, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 14, marginBottom: 60 }}>
        {track.map((x, i) => <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 16, fontFamily: '"JetBrains Mono", monospace', fontSize: 20, fontWeight: 700,
          letterSpacing: '0.1em', color: i === at ? '#E5E8E5' : i < at ? '#9CC4A5' : '#56615A' }}>
          <i style={{ width: i === at ? 18 : 12, height: i === at ? 18 : 12, borderRadius: '50%', display: 'block', background: i <= at ? '#78977F' : '#2A302C',
            boxShadow: i === at ? '0 0 0 6px rgba(120,151,127,0.2)' : 'none' }} />{x}</div>)}
      </div>
      <div style={{ opacity: t, transform: `translateY(${(1 - t) * 18}px)`, fontFamily: '"Inter", sans-serif', fontWeight: 700, fontSize: 60, lineHeight: 1.18, letterSpacing: '-0.025em',
        textRendering: 'geometricPrecision' }}>
        {g.map((w, i) => {
          const said = f >= w.f - 2; const on = said && (i === g.length - 1 || f < g[i + 1].f - 2);
          return <span key={i} style={{ color: on ? '#9CC4A5' : said ? '#E9ECE7' : 'rgba(229,232,229,0.28)' }}>{w.w} </span>;
        })}
      </div>
    </div>
  );
};
const BuildLand: React.FC = () => (
  <AccentContext.Provider value={{ accent: ACCENT, neighbor: M.purple }}>
    <AbsoluteFill style={{ overflow: 'hidden' }}>
      <BuildBack />
      <div style={{ position: 'absolute', left: EW - 1080 * BL_S - 40, top: (EH - 1260 * BL_S) / 2 - 600 * BL_S, width: 1080, height: 1920,
        transform: `scale(${BL_S})`, transformOrigin: '0 0' }}>
        <SceneLayer />
      </div>
      <BuildLandLeft />
      <Voice file={E.voice} />
      <SfxTrack cues={CUES} />
    </AbsoluteFill>
  </AccentContext.Provider>
);

const LandEpisode: React.FC = () => (
  <AccentContext.Provider value={{ accent: ACCENT, neighbor: M.purple }}>
    <AbsoluteFill style={{ background: LEGEND ? '#070605' : '#0F1110', overflow: 'hidden' }}>
      <div style={{ position: 'absolute', left: (EW - 1080) / 2, top: (EH - 1920) / 2, width: 1080, height: 1920,
        transform: `scale(${Math.max(EW / 1080, EH / 1920)})` }}><Backdrop /></div>
      <PhotoBackdrop />
      <div style={{ position: 'absolute', left: STAGE_LEFT, top: STAGE_TOP, width: 1080, height: 1920, transform: `scale(${STAGE_S})`, transformOrigin: '0 0' }}>
        <SceneLayer />
      </div>
      <LandText />
      <Voice file={E.voice} />
      <SfxTrack cues={CUES} />
    </AbsoluteFill>
  </AccentContext.Provider>
);

// Cartoon: the cast acts every line (its own sets, camera and sounds)
const TOON_LINES: ToonLine[] = E.scenes.filter((sc) => sc.kind === 'toon' && sc.toon).map((sc) => {
  const S = scene(sc.id); const t = sc.toon!;
  return { who: t.who, say: (tj as any).sentences[sc.s]?.say ?? '', sf: TT.sf(sc.s), ef: TT.ef(sc.s), from: S.from, to: S.from + S.dur,
    emo: t.emo, gesture: t.gesture, laugh: t.laugh, shot: t.shot, cta: t.cta };
});
const ToonRoot: React.FC = () => (
  <AbsoluteFill>
    <ToonEpisode lines={TOON_LINES} info={E.toon ?? { set: 'stage', cast: ['JAY'] }} words={WORDS} />
    <Voice file={E.voice} />
  </AbsoluteFill>
);

// Animated cartoon: whatever the script is about, acted line by line (core/anim.py plans it)
const ANIM_LINES: AnimLine[] = E.scenes.filter((sc) => sc.kind === 'anim' && sc.anim).map((sc) => {
  const S = scene(sc.id); const t = sc.anim!;
  return { say: (tj as any).sentences[sc.s]?.say ?? '', sf: TT.sf(sc.s), ef: TT.ef(sc.s), from: S.from, to: S.from + S.dur, ...t };
});
const AnimRoot: React.FC = () => (
  <AbsoluteFill>
    <AnimEpisode lines={ANIM_LINES} info={E.anim ?? { cast: [] }} words={WORDS} />
    <Voice file={E.voice} />
  </AbsoluteFill>
);

// Story looks (stick figures, clay 3D, whiteboard, kinetic type, text messages): drawn, one scene per line (core/story.py)
const STORY_LOOKS = ['stick', 'clay', 'board', 'kinetic', 'chat'];
const STORY_LINES: StoryLine[] = E.scenes.filter((sc) => sc.kind === 'story' && sc.story).map((sc) => {
  const S = scene(sc.id);
  return { i: sc.s, say: (tj as any).sentences[sc.s]?.say ?? '', sf: TT.sf(sc.s), ef: TT.ef(sc.s), from: S.from, to: S.from + S.dur, ...sc.story! };
});
const StoryRoot: React.FC = () => (
  <AbsoluteFill>
    <StoryEpisode look={E.style as StoryLook} lines={STORY_LINES} words={WORDS} accent={ACCENT}
      info={E.story ?? { look: E.style as StoryLook, title: E.title, people: [], me: '' }} />
    <Voice file={E.voice} />
  </AbsoluteFill>
);

// Formats (product promo, sale, top 5, podcast clip, news flash…): ready-made designs, one scene per line (core/formats.py)
const FMT_LINES: FmtLine[] = E.scenes.filter((sc) => (sc.kind as string) === 'fmt' && (sc as any).fmt).map((sc) => {
  const S = scene(sc.id);
  return { i: sc.s, say: (tj as any).sentences[sc.s]?.say ?? '', sf: TT.sf(sc.s), ef: TT.ef(sc.s), from: S.from, to: S.from + S.dur, ...((sc as any).fmt as FmtBeat) };
});
const FormatRoot: React.FC = () => (
  <AbsoluteFill>
    <FormatEpisode look={E.style as string} lines={FMT_LINES} words={WORDS} accent={E.accent}
      info={E.fmt ?? { look: E.style as string, title: E.title, g: {}, set: {} }} />
    <Voice file={E.voice} />
  </AbsoluteFill>
);

// Cinematic stories: scenes with their own camera, captions, music and sounds
const SAGA_SCENES: SagaScene[] = E.scenes.filter((sc) => sc.kind === 'saga' && sc.saga).map((sc) => {
  const S = scene(sc.id);
  return { id: sc.id, s: sc.s, from: S.from, dur: S.dur, sf: TT.sf(sc.s), ef: TT.ef(sc.s), g: sc.saga! };
});
const SagaRoot: React.FC = () => (
  <AbsoluteFill>
    <SagaEpisode scenes={SAGA_SCENES} words={WORDS} total={DURATION} />
    <Voice file={E.voice} />
  </AbsoluteFill>
);

// any size: the 9:16 design is scaled to fit the requested frame (horizontal 16:9 keeps its own wide layout)
const FIT_S = Math.min(EW / 1080, EH / 1920);
const FitFrame: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: '#0B0D0C', overflow: 'hidden' }}>
    <div style={{ position: 'absolute', left: (EW - 1080 * FIT_S) / 2, top: (EH - 1920 * FIT_S) / 2, width: 1080, height: 1920, transform: `scale(${FIT_S})`, transformOrigin: '0 0' }}>{children}</div>
  </AbsoluteFill>
);
const MainEpisode: React.FC = () => {
  if (E.style === 'toon') return <FitFrame><ToonRoot /></FitFrame>;
  if (E.style === 'anim') return <FitFrame><AnimRoot /></FitFrame>;
  if (E.style === 'saga') return <FitFrame><SagaRoot /></FitFrame>;
  if (STORY_LOOKS.includes(E.style as string)) return <StoryRoot />;  // lays itself out for any size
  if (FORMAT_LOOKS.includes(E.style as string)) return <FormatRoot />;  // lays itself out for any size
  if (LAND) return E.style === 'build' ? <BuildLand /> : <LandEpisode />;
  return <FitFrame><VerticalEpisode /></FitFrame>;
};
export const AutoEpisode: React.FC = () => !HAS_OUTRO ? <MainEpisode /> : (
  <AbsoluteFill>
    <Sequence from={0} durationInFrames={TT.total}><MainEpisode /></Sequence>
    <Sequence from={TT.total} durationInFrames={OUTRO_FRAMES}>
      <LogoOutro bg={E.look?.bg} ink={E.look?.ink} accent={E.look?.accent || ACCENT} font={E.look?.font} />
    </Sequence>
  </AbsoluteFill>
);

const VerticalEpisode: React.FC = () => (
  <AccentContext.Provider value={{ accent: ACCENT, neighbor: M.purple }}>
    <AbsoluteFill>
      <Backdrop />

      <SceneLayer />
      {E.style !== 'grit' && E.style !== 'legend' && E.style !== 'build' ? <MatteGrain /> : null}
      {E.style === 'build' ? <BuildChrome /> : E.style === 'grit' ? <GritCaptions words={WORDS} hideFrom={CTA_FROM} /> : E.style === 'legend' ? <LegendCaptions words={WORDS} hideFrom={CTA_FROM} /> : null}
      <Voice file={E.voice} />
      <SfxTrack cues={CUES} />
    </AbsoluteFill>
  </AccentContext.Provider>
);
