// Story looks — five drawn styles that need no pictures, so a video is always possible offline:
//   stick   Stick Figure Story   hand-drawn stick figure acting each line on paper, doodled icons, handwritten words
//   clay    Clay 3D              soft clay character and chunky extruded 3D icons/letters on a pastel stage
//   board   Whiteboard Explainer a marker draws each idea on a whiteboard as it's said
//   kinetic Kinetic Type         big bold words slam in on the beat over colour blocks (works with the sound off)
//   chat    Text Message Story   the script plays out as a phone text chat with typing dots
// The app's planner (core/story.py) writes one scene per spoken line: head, icon (+ svg), act, mood, num, who.
import React from 'react';
import { AbsoluteFill, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { BRAND, BRAND_UP } from './brand';

export type StoryLook = 'stick' | 'clay' | 'board' | 'kinetic' | 'chat';
export type StoryBeat = { head: string; icon: string; svg: string; act: string; mood: string; num: string; who: string; me: boolean; cta: boolean };
export type StoryLine = StoryBeat & { i: number; say: string; sf: number; ef: number; from: number; to: number };
export type StoryInfo = { look: StoryLook; title: string; people: string[]; me: string };
type Word = { w: string; f: number };

const fontHandle = typeof document !== 'undefined' ? delayRender('story fonts') : null;
if (typeof document !== 'undefined') {
  const faces = [
    new FontFace('Caveat', `url(${staticFile('story/fonts/caveat-latin-700-normal.woff2')})`, { weight: '700' }),
    new FontFace('Patrick Hand', `url(${staticFile('story/fonts/patrick-hand-latin-400-normal.woff2')})`, { weight: '400' }),
    new FontFace('Anton', `url(${staticFile('story/fonts/anton-latin-400-normal.woff2')})`, { weight: '400' }),
    ...[600, 700].map((w) => new FontFace('Fredoka', `url(${staticFile(`toon/fonts/fredoka-latin-${w}-normal.woff2`)})`, { weight: String(w) })),
  ];
  Promise.all(faces.map((f) => f.load().then((x) => (document as any).fonts.add(x)))).catch(() => null)
    .finally(() => fontHandle !== null && continueRender(fontHandle));
}

const Banded = React.createContext(false);  // true when shown in bands on a wide/square frame (the frame paints the page)
const CL = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const HAND = 'Caveat, "Patrick Hand", "Comic Sans MS", cursive';
const PEN = '"Patrick Hand", Caveat, "Comic Sans MS", cursive';
const BOLD = 'Anton, Impact, "Arial Narrow", sans-serif';
const ROUND = 'Fredoka, "Arial Rounded MT Bold", sans-serif';
const SANS = '-apple-system, "SF Pro Text", "Segoe UI", Roboto, Inter, sans-serif';
const rad = (d: number) => (d * Math.PI) / 180;
const hash = (s: string) => [...(s || 'x')].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 9973, 7);
const shade = (hex: string, k: number) => {
  const n = parseInt((hex || '#888888').slice(1), 16); const f = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  return `#${[f(n >> 16), f((n >> 8) & 255), f(n & 255)].map((v) => v.toString(16).padStart(2, '0')).join('')}`;
};

// the line on screen now, and the frame inside it
const useLine = (lines: StoryLine[]) => {
  const f = useCurrentFrame();
  let k = 0;
  for (let j = 0; j < lines.length; j++) if (f >= lines[j].from) k = j;
  return { f, k, L: lines[k], t: f - (lines[k]?.from ?? 0) };
};
// words of line k (absolute frames)
const lineWords = (words: Word[], lines: StoryLine[], k: number): Word[] => {
  const a = lines[k].sf - 3, b = k + 1 < lines.length ? lines[k + 1].sf - 3 : 1e9;
  return words.filter((w) => w.f >= a && w.f < b);
};
const speaking = (L: StoryLine, f: number) => f >= L.sf && f <= L.ef;

// ── icon: a lucide line icon; `draw` 0..1 draws its strokes on ──
const Icon: React.FC<{ svg: string; size: number; color: string; width?: number; draw?: number; style?: React.CSSProperties }> =
  ({ svg, size, color, width = 2, draw = 1, style }) => svg ? (
    <svg viewBox="0 0 24 24" width={size} height={size} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round"
      style={{ strokeDasharray: 1, strokeDashoffset: 1 - draw, overflow: 'visible', ...style }} dangerouslySetInnerHTML={{ __html: svg }} />
  ) : null;

// ── figure: one rig, three ways to draw it (stick ink, clay, whiteboard marker) ──
type Pose = { la1: number; la2: number; ra1: number; ra2: number; ll1: number; ll2: number; rl1: number; rl2: number; lean: number; bob: number; rot: number; head: number };
const pose = (act: string, t: number, talking: boolean): Pose => {
  const s = Math.sin(t * 0.32), g = Math.sin(t * 0.18);
  const P: Pose = { la1: -14, la2: -8, ra1: 14, ra2: 8, ll1: -9, ll2: -6, rl1: 9, rl2: 6, lean: 0, bob: Math.sin(t * 0.12) * 3, rot: 0, head: 0 };
  switch (act) {
    case 'walk': return { ...P, ll1: 26 * s, ll2: 26 * s - 14, rl1: -26 * s, rl2: -26 * s - 14, la1: -22 * s, la2: -22 * s + 12, ra1: 22 * s, ra2: 22 * s + 12, bob: Math.abs(s) * -8 };
    case 'run': return { ...P, ll1: 45 * s, ll2: 45 * s - 50, rl1: -45 * s, rl2: -45 * s - 50, la1: -40 * s, la2: -40 * s + 90, ra1: 40 * s, ra2: 40 * s + 90, lean: 12, bob: Math.abs(s) * -16 };
    case 'point': return { ...P, ra1: 88, ra2: 92, la1: -10 + g * 3 };
    case 'think': return { ...P, ra1: 25, ra2: 165, la1: 18, la2: -40, head: 8 };
    case 'idea': return { ...P, ra1: 160, ra2: 172, bob: -Math.abs(Math.sin(t * 0.2)) * 10 };
    case 'cheer': return { ...P, la1: -150, la2: -165 + g * 10, ra1: 150, ra2: 165 - g * 10, ll1: -16, rl1: 16, bob: -Math.abs(Math.sin(t * 0.22)) * 34 };
    case 'jump': { const j = Math.abs(Math.sin(t * 0.2)); return { ...P, la1: -120, la2: -150, ra1: 120, ra2: 150, ll1: -20 - 20 * j, ll2: 20, rl1: 20 + 20 * j, rl2: -20, bob: -j * 70 }; }
    case 'sad': return { ...P, la1: -4, la2: -2, ra1: 4, ra2: 2, lean: 9, head: 16, bob: 0 };
    case 'shrug': { const u = Math.min(1, t / 8); return { ...P, la1: -50 * u, la2: -125 * u, ra1: 50 * u, ra2: 125 * u, head: g * 6 }; }
    case 'talk': return { ...P, ra1: 40 + (talking ? s * 12 : 0), ra2: 105 + (talking ? s * 25 : 0), la1: -18 };
    case 'fall': { const u = interpolate(t, [0, 14], [0, 1], CL); return { ...P, rot: -82 * u, la1: -140, la2: -170, ra1: 140, ra2: 170, ll1: -30, rl1: 35, bob: 40 * u }; }
    case 'work': { const ty = Math.sin(t * 1.3) * 5; return { ...P, la1: 52, la2: 98 + ty, ra1: 62, ra2: 100 - ty, head: 10 }; }
    case 'wave': return { ...P, ra1: 145, ra2: 160 + Math.sin(t * 0.45) * 28 };
    default: return P;
  }
};
const seg = (x: number, y: number, a: number, l: number) => [x + l * Math.sin(rad(a)), y + l * Math.cos(rad(a))];

const Figure: React.FC<{ act: string; mood: string; t: number; talking: boolean; mode: 'stick' | 'clay' | 'board'; ink: string; body?: string;
  draw?: number; x: number; y: number; scale?: number }> = ({ act, mood, t, talking, mode, ink, body = '#FF8A5B', draw = 1, x, y, scale = 1 }) => {
  const P = pose(act, t, talking);
  const hip = [0, 0], neck = [0, -175], sh = [0, -150];
  const le = seg(sh[0], sh[1], P.la1, 72), lh = seg(le[0], le[1], P.la2, 66);
  const re = seg(sh[0], sh[1], P.ra1, 72), rh = seg(re[0], re[1], P.ra2, 66);
  const lk = seg(hip[0], hip[1], P.ll1, 88), lf = seg(lk[0], lk[1], P.ll2, 84);
  const rk = seg(hip[0], hip[1], P.rl1, 88), rf = seg(rk[0], rk[1], P.rl2, 84);
  const hx = Math.sin(rad(P.head)) * 10, hy = -222 + Math.abs(P.head) * 0.5;
  const limbs = [[sh, le, lh], [sh, re, rh], [hip, lk, lf], [hip, rk, rf]].map((p) => `M${p[0][0]} ${p[0][1]} L${p[1][0]} ${p[1][1]} L${p[2][0]} ${p[2][1]}`);
  const blink = (t + 40) % 90 < 4;
  const open = talking && Math.sin(t * 1.1) > -0.2;
  const m = mood === 'sad' || act === 'sad' ? 'sad' : mood === 'surprised' || act === 'fall' ? 'o' : mood === 'angry' ? 'flat' : 'smile';
  const face = (c: string, w: number) => <g transform={`translate(${hx} ${hy})`}>
    {blink ? <><path d="M-17 -6 h10 M7 -6 h10" stroke={c} strokeWidth={w * 0.7} strokeLinecap="round" /></> :
      <><circle cx={-12} cy={-6} r={w * 0.9} fill={c} /><circle cx={12} cy={-6} r={w * 0.9} fill={c} /></>}
    {mood === 'angry' ? <path d="M-20 -20 L-6 -14 M20 -20 L6 -14" stroke={c} strokeWidth={w * 0.7} strokeLinecap="round" /> : null}
    {open ? <ellipse cx={0} cy={14} rx={9} ry={7 + Math.sin(t * 1.1) * 3} fill={c} /> :
      m === 'sad' ? <path d="M-13 20 Q0 9 13 20" fill="none" stroke={c} strokeWidth={w * 0.75} strokeLinecap="round" /> :
      m === 'o' ? <circle cx={0} cy={15} r={7} fill="none" stroke={c} strokeWidth={w * 0.7} /> :
      m === 'flat' ? <path d="M-11 15 h22" stroke={c} strokeWidth={w * 0.75} strokeLinecap="round" /> :
      <path d="M-15 10 Q0 26 15 10" fill="none" stroke={c} strokeWidth={w * 0.75} strokeLinecap="round" />}
  </g>;
  const extras = (c: string) => <>
    {act === 'think' ? <g opacity={interpolate(t, [4, 12], [0, 1], CL)}>
      <circle cx={60} cy={-275} r={7} fill="none" stroke={c} strokeWidth={4} /><circle cx={82} cy={-305} r={11} fill="none" stroke={c} strokeWidth={4} />
      <text x={118} y={-322} fontFamily={HAND} fontSize={80} fill={c}>?</text></g> : null}
    {act === 'idea' ? <g transform={`translate(${hx} -330) scale(${spring({ frame: t - 3, fps: 30, config: { damping: 9 } })})`}>
      <circle r={30} fill="#FFD23F" stroke={c} strokeWidth={5} /><path d="M-12 30 h24 M-9 42 h18" stroke={c} strokeWidth={5} strokeLinecap="round" />
      {[0, 45, 90, 135, 180].map((a) => <path key={a} d={`M${Math.cos(rad(a + 180)) * 44} ${Math.sin(rad(a + 180)) * 44} L${Math.cos(rad(a + 180)) * 60} ${Math.sin(rad(a + 180)) * 60}`} stroke={c} strokeWidth={5} strokeLinecap="round" />)}</g> : null}
    {act === 'sad' ? <path d={`M${hx + 14} ${hy + 4 + (t % 30)} q5 10 0 14 q-5 -4 0 -14`} fill="#4FA3F7" /> : null}
    {act === 'cheer' || act === 'jump' ? [0, 1, 2].map((k) => <path key={k} d={`M${-90 + k * 90} ${-330 - (t * 2 + k * 9) % 40} l8 -14 l8 14`} stroke={c} strokeWidth={4} fill="none" opacity={0.7} />) : null}
    {act === 'work' ? <g><rect x={30} y={-95} width={130} height={10} rx={4} fill={c} /><path d="M45 -95 L60 -175 L165 -175 L150 -95 Z" fill="none" stroke={c} strokeWidth={6} strokeLinejoin="round" /><path d="M95 -95 v95" stroke={c} strokeWidth={6} /></g> : null}
  </>;
  const tr = `translate(${x} ${y + P.bob * scale}) scale(${scale}) rotate(${P.rot}) rotate(${P.lean} 0 -100)`;
  if (mode === 'clay') {
    const dk = shade(body, 0.68), lt = shade(body, 1.22);
    return <g transform={tr}>
      <defs><radialGradient id="clayHead" cx="35%" cy="30%" r="75%"><stop offset="0%" stopColor={lt} /><stop offset="70%" stopColor={body} /><stop offset="100%" stopColor={dk} /></radialGradient></defs>
      <ellipse cx={0} cy={175} rx={110} ry={20} fill="rgba(60,30,40,0.18)" transform={`translate(0 ${-P.bob})`} />
      {limbs.map((d, i) => <path key={'d' + i} d={d} transform="translate(3 6)" fill="none" stroke={dk} strokeWidth={34} strokeLinecap="round" strokeLinejoin="round" />)}
      <path d="M0 -150 L0 -10" transform="translate(4 8)" stroke={dk} strokeWidth={96} strokeLinecap="round" />
      <path d="M0 -150 L0 -10" stroke={body} strokeWidth={92} strokeLinecap="round" />
      <path d="M-18 -140 L-18 -60" stroke={lt} strokeWidth={18} strokeLinecap="round" opacity={0.55} />
      {limbs.map((d, i) => <path key={'m' + i} d={d} fill="none" stroke={body} strokeWidth={30} strokeLinecap="round" strokeLinejoin="round" />)}
      {limbs.map((d, i) => <path key={'h' + i} d={d} transform="translate(-4 -4)" fill="none" stroke={lt} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" opacity={0.5} />)}
      <circle cx={hx + 4} cy={hy + 8} r={58} fill={dk} />
      <circle cx={hx} cy={hy} r={58} fill="url(#clayHead)" />
      {face('#2A1B22', 9)}
      {extras('#3A2A30')}
    </g>;
  }
  const w = mode === 'board' ? 7 : 8;
  const ds: React.CSSProperties = { strokeDasharray: 1, strokeDashoffset: 1 - draw };
  return <g transform={tr} fill="none" stroke={ink} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round">
    <path d={`M${hip[0]} ${hip[1]} L${neck[0]} ${neck[1]}`} pathLength={1} style={ds} />
    {limbs.map((d, i) => <path key={i} d={d} pathLength={1} style={ds} />)}
    <circle cx={hx} cy={hy} r={44} pathLength={1} style={ds} fill={mode === 'stick' ? '#FFFDF7' : '#FFFFFF'} />
    <g opacity={interpolate(draw, [0.7, 1], [0, 1], CL)} stroke="none">{face(ink, 8)}{extras(ink)}</g>
  </g>;
};

// karaoke captions under the scene: the line's words light up as they're heard
const Karaoke: React.FC<{ words: Word[]; f: number; font: string; size: number; on: string; off: string; hi?: string; y: number; heads?: string }> =
  ({ words, f, font, size, on, off, hi, y, heads = '' }) => {
    const hs = new Set(heads.toLowerCase().split(/\W+/).filter((x) => x.length > 2));
    return <div style={{ position: 'absolute', left: 90, right: 90, top: y, textAlign: 'center', fontFamily: font, fontSize: size, lineHeight: 1.18 }}>
      {words.map((w, i) => {
        const heard = f >= w.f; const key = hi && hs.has(w.w.toLowerCase().replace(/\W/g, ''));
        return <span key={i} style={{ color: heard ? (key ? hi : on) : off, transition: 'none' }}>{w.w} </span>;
      })}
    </div>;
  };

const enter = (t: number, d = 12) => spring({ frame: t, fps: 30, config: { damping: d, stiffness: 140 } });

// ═════════ Stick Figure Story ═════════
const StickLook: React.FC<P> = ({ lines, words, accent }) => {
  const { f, k, L, t } = useLine(lines);
  const side = L.i % 2 === 0 ? 1 : -1;  // figure and icon swap sides each line, like flipping a page
  const pin = enter(t);
  const draw = interpolate(t, [2, 22], [0, 1], CL);
  const banded = React.useContext(Banded);
  return <AbsoluteFill style={{ background: banded ? 'transparent' : '#FBF7EE' }}>
    <svg width={1080} height={1920} style={{ position: 'absolute' }}>
      {banded ? null : Array.from({ length: 34 }).map((_, i) => <path key={i} d={`M0 ${150 + i * 54} H1080`} stroke="#DCE6F2" strokeWidth={2} />)}
      {banded ? null : <path d="M120 0 V1920" stroke="#F2B8B0" strokeWidth={3} />}
      <path d={`M140 1330 Q540 ${1318 + Math.sin(hash(L.head)) * 10} 960 1332`} stroke="#2B2B2B" strokeWidth={6} fill="none" strokeLinecap="round" />
      <Figure act={L.act} mood={L.mood} t={t} talking={speaking(L, f)} mode="stick" ink="#232323" x={540 - side * 210} y={1150} scale={1.25} />
    </svg>
    <div style={{ position: 'absolute', top: 250, left: 150, right: 110, textAlign: 'center', fontFamily: HAND, fontWeight: 700, fontSize: L.head.length > 22 ? 104 : 128,
      color: '#202020', lineHeight: 1.0, transform: `rotate(${(hash(L.head) % 5) - 2}deg) scale(${0.85 + 0.15 * pin})`, opacity: pin }}>
      {L.head}
      <svg width="100%" height={30} viewBox="0 0 600 30" preserveAspectRatio="none" style={{ display: 'block' }}>
        <path d="M30 18 Q300 4 570 16" stroke={accent} strokeWidth={9} fill="none" strokeLinecap="round" pathLength={1} style={{ strokeDasharray: 1, strokeDashoffset: 1 - interpolate(t, [8, 20], [0, 1], CL) }} />
      </svg>
    </div>
    <div style={{ position: 'absolute', left: side > 0 ? 610 : 130, top: 760, width: 340, height: 340, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <svg width={340} height={340} style={{ position: 'absolute' }}><path d="M170 18 C300 14 330 120 322 180 C312 290 200 330 150 322 C40 310 14 210 22 150 C32 60 110 22 175 26"
        fill="none" stroke={accent} strokeWidth={7} strokeLinecap="round" pathLength={1} style={{ strokeDasharray: 1, strokeDashoffset: 1 - draw }} /></svg>
      {L.num ? <div style={{ fontFamily: HAND, fontWeight: 700, fontSize: L.num.length > 5 ? 96 : 130, color: accent, opacity: draw, transform: `scale(${pin})` }}>{L.num}</div>
        : <Icon svg={L.svg} size={210} color="#232323" width={1.6} draw={draw} />}
    </div>
    <Karaoke words={lineWords(words, lines, k)} f={f} font={PEN} size={58} on="#202020" off="rgba(32,32,32,0.28)" hi={accent} heads={L.head} y={1420} />
    {L.cta ? <CtaTag font={HAND} color="#FBF7EE" bg="#232323" t={t} /> : null}
  </AbsoluteFill>;
};

// ═════════ Clay 3D ═════════
const PASTEL: Record<string, [string, string]> = { happy: ['#FFE1C6', '#FFC2D1'], excited: ['#FFD6A5', '#FDFFB6'], calm: ['#CDEAE5', '#D7E3FC'],
  serious: ['#D9D4F5', '#C9D6EA'], sad: ['#CFDCEC', '#E2E2F0'], surprised: ['#FFF1B8', '#FFD1DC'], angry: ['#FFC9B9', '#FFE0D1'], funny: ['#E4F9C9', '#FFE3F1'] };
const CLAYC = ['#FF8A5B', '#6BCB77', '#4D96FF', '#FFD93D', '#C77DFF', '#FF6B9A'];
const Clay3DText: React.FC<{ text: string; size: number; color: string }> = ({ text, size, color }) => {
  const dk = shade(color, 0.62);
  const sh = Array.from({ length: 10 }).map((_, i) => `0 ${i + 1}px 0 ${shade(dk, 1 - i * 0.02)}`).join(', ') + ', 0 18px 26px rgba(70,40,60,0.28)';
  return <span style={{ fontFamily: ROUND, fontWeight: 700, fontSize: size, color, textShadow: sh, letterSpacing: '0.01em', WebkitTextStroke: `2px ${shade(color, 0.85)}` }}>{text}</span>;
};
const Clay3DIcon: React.FC<{ svg: string; size: number; color: string; t: number }> = ({ svg, size, color, t }) => (
  <div style={{ perspective: 900, width: size, height: size }}>
    <div style={{ position: 'relative', width: size, height: size, transformStyle: 'preserve-3d', transform: `rotateY(${Math.sin(t * 0.05) * 22}deg) rotateX(${8 + Math.sin(t * 0.04) * 6}deg)` }}>
      {Array.from({ length: 12 }).map((_, i) => <Icon key={i} svg={svg} size={size} color={shade(color, 0.55 + i * 0.012)} width={3.4}
        style={{ position: 'absolute', left: 0, top: 0, transform: `translateZ(${-i * 2.2}px) translate(${i * 0.5}px, ${i * 0.9}px)` }} />)}
      <Icon svg={svg} size={size} color={color} width={3.2} style={{ position: 'absolute', left: 0, top: 0, transform: 'translateZ(1px)' }} />
      <Icon svg={svg} size={size} color={shade(color, 1.35)} width={0.9} style={{ position: 'absolute', left: -size * 0.012, top: -size * 0.016, transform: 'translateZ(2px)', opacity: 0.8 }} />
    </div>
  </div>
);
const ClayLook: React.FC<P> = ({ lines, words }) => {
  const { f, k, L, t } = useLine(lines);
  const [a, b] = PASTEL[L.mood] || PASTEL.happy;
  const col = CLAYC[L.i % CLAYC.length];
  const pin = enter(t, 10);
  const banded = React.useContext(Banded);
  return <AbsoluteFill style={{ background: banded ? 'transparent' : `linear-gradient(170deg, ${a}, ${b})` }}>
    {[0, 1, 2, 3, 4].map((j) => { const r = 40 + (j * 37) % 70, x = (j * 251 + 90) % 980, y = 300 + (j * 389) % 1100, c = CLAYC[(j + L.i) % CLAYC.length];
      return <div key={j} style={{ position: 'absolute', left: x, top: y + Math.sin((f + j * 40) * 0.04) * 22, width: r, height: r, borderRadius: '50%',
        background: `radial-gradient(circle at 32% 28%, ${shade(c, 1.3)}, ${c} 60%, ${shade(c, 0.7)})`, boxShadow: '0 14px 22px rgba(70,40,60,0.18)', opacity: 0.85 }} />; })}
    <div style={{ position: 'absolute', top: 250, left: 70, right: 70, textAlign: 'center', lineHeight: 1.05, transform: `scale(${0.6 + 0.4 * pin}) translateY(${(1 - pin) * 40}px)` }}>
      <Clay3DText text={L.head} size={L.head.length > 20 ? 104 : 128} color={col} />
    </div>
    {/* stage: a clay pedestal seen in perspective */}
    <div style={{ position: 'absolute', left: 140, top: 1250, width: 800, height: 210, borderRadius: '50%', background: `radial-gradient(ellipse at 40% 30%, #FFFFFF, ${shade(b, 0.93)} 60%, ${shade(b, 0.8)})`,
      boxShadow: `0 26px 0 ${shade(b, 0.72)}, 0 50px 60px rgba(70,40,60,0.25)` }} />
    <div style={{ position: 'absolute', left: L.i % 2 ? 130 : 590, top: 640 - Math.sin(t * 0.09) * 14, transform: `scale(${pin})` }}>
      {L.num ? <div style={{ width: 360, height: 360, display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Clay3DText text={L.num} size={L.num.length > 5 ? 120 : 170} color={shade(col, 0.95)} /></div>
        : <Clay3DIcon svg={L.svg} size={360} color={col} t={t} />}
    </div>
    <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
      <Figure act={L.act} mood={L.mood} t={t} talking={speaking(L, f)} mode="clay" ink="#2A1B22" body={L.i % 2 ? '#FF9F6E' : '#7FB7FF'} x={L.i % 2 ? 760 : 320} y={1180} scale={1.12} />
    </svg>
    <div style={{ position: 'absolute', left: 70, right: 70, top: 1520, padding: '26px 36px', borderRadius: 48, background: 'rgba(255,255,255,0.72)',
      boxShadow: '0 10px 0 rgba(120,90,110,0.18), 0 22px 30px rgba(70,40,60,0.15)' }}>
      <Karaoke words={lineWords(words, lines, k)} f={f} font={ROUND} size={50} on="#3A2A30" off="rgba(58,42,48,0.3)" hi={shade(col, 0.85)} heads={L.head} y={0} />
      <div style={{ visibility: 'hidden', fontFamily: ROUND, fontSize: 50, lineHeight: 1.18, padding: '0 20px' }}>{lineWords(words, lines, k).map((w) => w.w).join(' ')}</div>
    </div>
    {L.cta ? <CtaTag font={ROUND} color="#FFFFFF" bg={col} t={t} /> : null}
  </AbsoluteFill>;
};

// ═════════ Whiteboard Explainer ═════════
const BoardLook: React.FC<P> = ({ lines, words, accent }) => {
  const { f, k, L, t } = useLine(lines);
  const top = k % 2 === 0;                     // two ideas per board, then the eraser wipes it
  const prev = !top ? lines[k - 1] : null;
  const wipe = top && k > 0 ? interpolate(t, [0, 9], [1, 0], CL) : 0;
  const Panel: React.FC<{ Ln: StoryLine; y: number; tt: number; live: boolean }> = ({ Ln, y, tt, live }) => {
    const d = interpolate(tt, [2, 24], [0, 1], CL), w = interpolate(tt, [6, 30], [0, 1], CL);
    const hand = live && w < 1 ? { x: 470 + 520 * w, y: y + 120 } : live && d < 1 ? { x: 120 + 300 * d, y: y + 260 } : null;
    return <>
      <div style={{ position: 'absolute', left: 90, top: y, width: 330, height: 330, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        {Ln.num ? <div style={{ fontFamily: PEN, fontSize: Ln.num.length > 5 ? 110 : 150, color: accent, clipPath: `inset(0 ${100 - d * 100}% 0 0)` }}>{Ln.num}</div>
          : <Icon svg={Ln.svg} size={280} color="#1F2A44" width={1.5} draw={d} />}
      </div>
      <div style={{ position: 'absolute', left: 450, right: 70, top: y + 40, fontFamily: PEN, fontSize: Ln.head.length > 18 ? 84 : 100, lineHeight: 1.02, color: '#1F2A44',
        clipPath: `inset(0 ${100 - w * 100}% 0 0)` }}>{Ln.head}
        <div style={{ height: 8, marginTop: 10, width: `${w * 80}%`, background: accent, borderRadius: 6, opacity: 0.9 }} /></div>
      {['think', 'idea', 'cheer', 'sad', 'point', 'shrug', 'wave', 'jump'].includes(Ln.act) ? <svg width={1080} height={1920} style={{ position: 'absolute', left: 0, top: 0 }}>
        <Figure act={Ln.act} mood={Ln.mood} t={tt} talking={live && speaking(Ln, f)} mode="board" ink="#1F2A44" draw={interpolate(tt, [10, 30], [0, 1], CL)} x={760} y={y + 470} scale={0.62} />
      </svg> : null}
      {hand ? <Marker x={hand.x} y={hand.y} t={tt} /> : null}
    </>;
  };
  const banded = React.useContext(Banded);
  return <AbsoluteFill style={{ background: banded ? 'transparent' : 'linear-gradient(180deg, #F7F8FA, #ECEFF3)' }}>
    {banded ? null : <div style={{ position: 'absolute', inset: 34, borderRadius: 18, border: '14px solid #C7CCD4', boxShadow: 'inset 0 0 60px rgba(0,0,0,0.05)' }} />}
    {prev ? <Panel Ln={prev} y={300} tt={999} live={false} /> : null}
    <Panel Ln={L} y={top ? 300 : 900} tt={t} live />
    {wipe > 0 && lines[k - 1] ? <div style={{ position: 'absolute', left: 0, top: 0, right: 0, bottom: 0, clipPath: `inset(0 0 0 ${(1 - wipe) * 100}%)` }}>
      <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, #F7F8FA, #ECEFF3)' }} />
      {lines[k - 2] ? <Panel Ln={lines[k - 2]} y={300} tt={999} live={false} /> : null}<Panel Ln={lines[k - 1]} y={900} tt={999} live={false} />
    </div> : null}
    <Karaoke words={lineWords(words, lines, k)} f={f} font={SANS} size={50} on="#1F2A44" off="rgba(31,42,68,0.3)" hi={accent} heads={L.head} y={1500} />
    {L.cta ? <CtaTag font={PEN} color="#FFFFFF" bg={accent} t={t} /> : null}
  </AbsoluteFill>;
};
const Marker: React.FC<{ x: number; y: number; t: number }> = ({ x, y, t }) => (
  <svg width={260} height={260} style={{ position: 'absolute', left: x - 18, top: y - 230 + Math.sin(t * 0.9) * 6 }}>
    <g transform="rotate(32 30 230)"><rect x={14} y={60} width={34} height={150} rx={8} fill="#2563EB" /><rect x={14} y={60} width={34} height={44} rx={8} fill="#1E3A8A" />
      <path d="M18 210 L44 210 L36 238 L26 238 Z" fill="#E5E7EB" /><path d="M27 238 L35 238 L31 250 Z" fill="#1F2A44" /></g>
  </svg>
);

// ═════════ Kinetic Type ═════════
const KBG = [['#0B0B0C', '#FFFFFF'], ['ACC', '#0B0B0C'], ['#FFFFFF', '#0B0B0C'], ['#E8452C', '#FFFFFF'], ['#0B0B0C', 'ACC'], ['#2B59FF', '#FFFFFF']];
const KineticLook: React.FC<P> = ({ lines, words, accent }) => {
  const { f, k, L, t } = useLine(lines);
  const [bg0, fg0] = KBG[L.i % KBG.length]; const bg = bg0 === 'ACC' ? accent : bg0, fg = fg0 === 'ACC' ? accent : fg0;
  const hl = bg === accent ? '#0B0B0C' : bg === '#FFFFFF' ? '#E8452C' : accent;
  const ws = lineWords(words, lines, k);
  const heads = new Set(L.head.toLowerCase().split(/\W+/).filter((x) => x.length > 2));
  // rows of ~12 characters; the size fits the widest row
  const { width: VW, height: VH } = useVideoConfig();
  const wide = VW / VH > 1.2, per = VW / VH > 1.2 ? 20 : VW / VH > 0.9 ? 14 : 12;
  const rows: Word[][] = []; let cur: Word[] = [], n = 0;
  ws.forEach((w) => { if (cur.length && n + w.w.length > per) { rows.push(cur); cur = []; n = 0; } cur.push(w); n += w.w.length + 1; });
  if (cur.length) rows.push(cur);
  const shown = rows.slice(Math.max(0, rows.findIndex((r) => r[r.length - 1].f >= f - 0) - 3 < 0 ? 0 : rows.findIndex((r) => r[r.length - 1].f >= f) - 3));
  const maxLen = Math.max(4, ...shown.map((r) => r.map((w) => w.w).join(' ').length));
  const size = Math.min(wide ? 190 : 230, (VW - 140) / (maxLen * 0.5), (VH * 0.62) / (Math.min(4, shown.length) * 1.0));
  const slam = spring({ frame: t, fps: 30, config: { damping: 14, stiffness: 220 } });
  const NUMS = Math.min(wide ? 240 : 300, (VW - 180) / (Math.max(2, L.num.length) * 0.5), VH * 0.25);
  return <AbsoluteFill style={{ background: bg, overflow: 'hidden' }}>
    <div style={{ position: 'absolute', left: -200, top: VH * 0.78 + (1 - slam) * 300, width: VW + 400, height: VH * 0.083, background: hl, opacity: 0.16, transform: 'rotate(-8deg)' }} />
    {L.svg && !L.num ? <div style={{ position: 'absolute', right: 80, top: VH * 0.12, opacity: 0.9 * slam, transform: `rotate(${(1 - slam) * -30}deg)` }}><Icon svg={L.svg} size={150} color={hl} width={2.4} /></div> : null}
    {L.num ? <div style={{ position: 'absolute', left: 60, top: VH * 0.135, fontFamily: BOLD, fontSize: NUMS, whiteSpace: 'nowrap', textTransform: 'uppercase', color: hl, lineHeight: 1, transform: `scale(${0.5 + 0.5 * slam})`, transformOrigin: 'left top' }}>{L.num}</div> : null}
    <div style={{ position: 'absolute', left: 70, right: 70, top: L.num ? VH * 0.16 + NUMS : VH * 0.16, bottom: VH * 0.22, display: 'flex', flexDirection: 'column', justifyContent: 'center',
      fontFamily: BOLD, textTransform: 'uppercase', lineHeight: 0.98 }}>
      {shown.map((r, ri) => <div key={ri} style={{ whiteSpace: 'nowrap' }}>{r.map((w, wi) => {
        const p = spring({ frame: f - w.f + 2, fps: 30, config: { damping: 13, stiffness: 260 } });
        const key = heads.has(w.w.toLowerCase().replace(/\W/g, ''));
        return <span key={wi} style={{ display: 'inline-block', fontSize: size, marginRight: size * 0.22, opacity: f >= w.f - 2 ? 1 : 0.0,
          color: key ? (bg === hl ? fg : bg) : fg, background: key ? hl : 'transparent', padding: key ? '0 0.08em' : 0,
          transform: `translateY(${(1 - p) * 60}px) scale(${0.7 + 0.3 * p})` }}>{w.w}</span>;
      })}</div>)}
    </div>
    {L.cta ? <CtaTag font={BOLD} color={bg} bg={fg} t={t} /> : null}
  </AbsoluteFill>;
};

// ═════════ Text Message Story ═════════
const ChatLook: React.FC<P & { info: StoryInfo }> = ({ lines, accent, info }) => {
  const f = useCurrentFrame();
  const people = info.people || [];
  const other = people.find((p) => p !== info.me) || BRAND || info.title || 'Unknown';
  const solo = people.length < 2;
  const name = (s: string) => s === s.toUpperCase() ? s.charAt(0) + s.slice(1).toLowerCase() : s;  // SARA → Sara; brand names keep their own case
  const CPR = 27, LH = 56, PAD = 44, GAP = 18, AREA_TOP = 330, AREA_BOT = 1640;
  const hOf = (s: string) => Math.max(1, Math.ceil(s.length / CPR)) * LH + PAD;
  type Item = { kind: 'msg' | 'typing'; L: StoryLine; at: number; h: number };
  const items: Item[] = [];
  lines.forEach((L, j) => {
    const prevAt = j ? lines[j - 1].sf : -99;
    if (!L.me && L.sf - 16 > prevAt + 4) items.push({ kind: 'typing', L, at: L.sf - 16, h: 96 });
    items.push({ kind: 'msg', L, at: L.sf - 2, h: hOf(L.say) });
  });
  const live = items.filter((it) => f >= it.at && !(it.kind === 'typing' && f >= it.L.sf - 2));
  let y = 0; const placed = live.map((it) => { const p = spring({ frame: f - it.at, fps: 30, config: { damping: 16, stiffness: 180 } }); const top = y; y += (it.h + GAP) * p; return { it, top, p }; });
  const scroll = Math.max(0, y - (AREA_BOT - AREA_TOP));
  const lastMe = [...live].reverse().find((it) => it.kind === 'msg' && it.L.me);
  return <AbsoluteFill style={{ background: '#000', fontFamily: SANS }}>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 310, background: '#1C1C1E', borderBottom: '1px solid #2C2C2E' }}>
      <div style={{ position: 'absolute', left: 50, top: 150, color: accent, fontSize: 44 }}>‹</div>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 110, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <div style={{ width: 110, height: 110, borderRadius: '50%', background: 'linear-gradient(180deg,#A1A1AA,#71717A)', color: '#fff', fontSize: 50, fontWeight: 600,
          display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{(other[0] || '?').toUpperCase()}</div>
        <div style={{ color: '#fff', fontSize: 30, marginTop: 10 }}>{name(other)} ›</div>
      </div>
    </div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: AREA_TOP, height: AREA_BOT - AREA_TOP, overflow: 'hidden' }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: -scroll }}>
        {placed.map(({ it, top, p }, i) => {
          const me = it.L.me; const al = me ? { right: 44 } : { left: 44 };
          if (it.kind === 'typing') return <div key={'t' + i} style={{ position: 'absolute', top, ...al, width: 150, height: it.h * p, borderRadius: 40, background: '#26252A',
            display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 12, opacity: p }}>
            {[0, 1, 2].map((d) => <div key={d} style={{ width: 18, height: 18, borderRadius: 9, background: '#8E8E93', opacity: 0.4 + 0.6 * Math.max(0, Math.sin((f - d * 5) * 0.35)) }} />)}</div>;
          return <div key={'m' + i} style={{ position: 'absolute', top, ...al, maxWidth: 760, transformOrigin: me ? 'right bottom' : 'left bottom', transform: `scale(${0.6 + 0.4 * p})`, opacity: p }}>
            {!me && !solo && people.length > 2 ? <div style={{ color: '#8E8E93', fontSize: 26, margin: '0 0 4px 24px' }}>{name(it.L.who)}</div> : null}
            <div style={{ padding: '20px 32px', borderRadius: 42, fontSize: 44, lineHeight: `${LH}px`, color: '#fff', background: me ? accent : '#26252A' }}>{it.L.say}</div>
            {lastMe === it ? <div style={{ textAlign: 'right', color: '#8E8E93', fontSize: 24, marginTop: 6 }}>{f > it.at + 30 ? 'Read' : 'Delivered'}</div> : null}
          </div>;
        })}
      </div>
    </div>
    <div style={{ position: 'absolute', left: 30, right: 30, top: 1680, height: 96, borderRadius: 48, border: '2px solid #3A3A3C', color: '#636366', fontSize: 36,
      display: 'flex', alignItems: 'center', paddingLeft: 40 }}>iMessage</div>
  </AbsoluteFill>;
};

const CtaTag: React.FC<{ font: string; color: string; bg: string; t: number }> = ({ font, color, bg, t }) => {
  if (!BRAND_UP) return null;
  const p = enter(t - 6, 11);
  return <div style={{ position: 'absolute', left: 0, right: 0, bottom: 120, display: 'flex', justifyContent: 'center', transform: `translateY(${(1 - p) * 120}px)`, opacity: p }}>
    <div style={{ background: bg, color, fontFamily: font, fontSize: 54, padding: '18px 50px', borderRadius: 60 }}>Follow {BRAND}</div>
  </div>;
};

type P = { lines: StoryLine[]; words: Word[]; accent: string };
const one = (look: StoryLook, p: P & { info: StoryInfo }) => look === 'stick' ? <StickLook {...p} /> : look === 'clay' ? <ClayLook {...p} />
  : look === 'board' ? <BoardLook {...p} /> : look === 'chat' ? <ChatLook {...p} /> : <KineticLook {...p} />;

// Each look is drawn on a 1080×1920 page. Other sizes show parts ("bands") of that page, laid out for the frame:
// wide frames put the picture left and the words right; square-ish frames stack the bands and centre them.
type Band = [number, number];  // the page's y from–to
const BANDS: Record<string, { pic: Band[]; words: Band[] }> = {
  stick: { pic: [[700, 1370]], words: [[220, 720], [1400, 1900]] },
  clay: { pic: [[600, 1490]], words: [[230, 600], [1500, 1900]] },
  board: { pic: [[270, 870], [870, 1470]], words: [[1470, 1900]] },
};
const pageBg = (look: StoryLook, p: P) => {
  if (look === 'stick') return 'repeating-linear-gradient(180deg, #FBF7EE 0 52px, #DCE6F2 52px 54px)';
  if (look === 'board') return 'radial-gradient(ellipse at 50% 40%, #FBFCFD, #E6E9EE)';
  if (look === 'clay') { const f = useCurrentFrame(); let k = 0; p.lines.forEach((l, j) => { if (f >= l.from) k = j; });
    const [a, b] = PASTEL[p.lines[k].mood] || PASTEL.happy; return `linear-gradient(170deg, ${a}, ${b})`; }
  return '#000';
};
const Window: React.FC<{ band: Band; x: number; y: number; w: number; children: React.ReactNode }> = ({ band, x, y, w, children }) => {
  const k = w / 1080;
  return <div style={{ position: 'absolute', left: x, top: y, width: w, height: (band[1] - band[0]) * k, overflow: 'hidden' }}>
    <div style={{ position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, transform: `scale(${k}) translateY(${-band[0]}px)`, transformOrigin: '0 0' }}><Banded.Provider value={true}>{children}</Banded.Provider></div>
  </div>;
};

export const StoryEpisode: React.FC<P & { look: StoryLook; info: StoryInfo }> = ({ look, ...p }) => {
  const { width: W, height: H } = useVideoConfig();
  if (!p.lines.length) return <AbsoluteFill style={{ background: '#000' }} />;
  const scene = one(look, p);
  if (Math.abs(W / H - 1080 / 1920) < 0.02) return <AbsoluteFill><div style={{ position: 'absolute', width: 1080, height: 1920,
    transform: `scale(${W / 1080})`, transformOrigin: '0 0' }}>{scene}</div></AbsoluteFill>;
  if (look === 'kinetic') return <AbsoluteFill>{scene}</AbsoluteFill>;  // lays itself out for the frame
  const B = BANDS[look];
  if (!B) {  // chat: the whole page, fitted to the height, on its own colour (the chat sits as a phone)
    const k = Math.min(H / 1920, W / 1080);
    return <AbsoluteFill style={{ background: look === 'chat' ? 'radial-gradient(circle at 50% 40%, #2A2A2E, #0B0B0C 70%)' : '#0B0B0C' }}>
      <div style={{ position: 'absolute', left: (W - 1080 * k) / 2, top: (H - 1920 * k) / 2, width: 1080, height: 1920, transform: `scale(${k})`, transformOrigin: '0 0',
        borderRadius: look === 'chat' ? 90 : 0, overflow: 'hidden', boxShadow: look === 'chat' ? '0 0 0 18px #1C1C1E, 0 40px 120px rgba(0,0,0,0.6)' : 'none' }}>{scene}</div>
    </AbsoluteFill>;
  }
  const tall = (bs: Band[]) => bs.reduce((a, b) => a + b[1] - b[0], 0);
  const bg = <AbsoluteFill style={{ background: pageBg(look, p) }} />;
  if (W / H >= 1.2) {  // wide: picture left, words right
    const col = W * 0.5 - 40;
    const kp = Math.min(col / 1080, (H - 80) / tall(B.pic)), kw = Math.min(col / 1080, (H - 80) / tall(B.words));
    const place = (bs: Band[], k: number, x0: number) => { let y = (H - tall(bs) * k) / 2;
      return bs.map((b, i) => { const w = 1080 * k, el = <Window key={i} band={b} x={x0 + (col - w) / 2} y={y} w={w}>{scene}</Window>; y += (b[1] - b[0]) * k; return el; }); };
    return <AbsoluteFill>{bg}{place(B.pic, kp, 40)}{place(B.words, kw, W * 0.5)}</AbsoluteFill>;
  }
  // square-ish: the words' first band, the picture, then the rest of the words, stacked and centred
  const order = look === 'board' ? [...B.pic, ...B.words] : [B.words[0], ...B.pic, ...B.words.slice(1)];
  const k = Math.min(W / 1080, (H - 40) / tall(order));
  let y = (H - tall(order) * k) / 2;
  return <AbsoluteFill>{bg}{order.map((b, i) => { const el = <Window key={i} band={b} x={(W - 1080 * k) / 2} y={y} w={1080 * k}>{scene}</Window>; y += (b[1] - b[0]) * k; return el; })}</AbsoluteFill>;
};
