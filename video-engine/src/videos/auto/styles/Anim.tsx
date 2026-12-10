// Anim — animated cartoon of whatever the script is about: people of any age and look, pets and animals, in the place
// the story happens (home, kitchen, office, park, beach, street…), acting each line: talking, walking in, jumping,
// dancing, hugging, sleeping, crying, falling in love. Flat bright colours, thick outlines, cuts between wide and close.
// Everything is drawn here (no images), so it renders offline. The app's planner (core/anim.py) writes the cast and
// one scene per spoken line.
import React from 'react';
import { AbsoluteFill, Audio, Sequence, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { BRAND_UP } from './brand';

export type Actor = { id: string; name: string; kind: string; age?: string; gender?: string; skin?: string; hair?: string;
  hairColor?: string; color?: string; glasses?: boolean; beard?: boolean };
export type AnimInfo = { cast: Actor[]; narrator?: boolean };
export type AnimLine = { say: string; sf: number; ef: number; from: number; to: number; set: string; who: string[]; talker: string;
  emo: string; action: string; prop: string; fx: string; shot: 'wide' | 'close'; cta: boolean };
type Word = { w: string; f: number };

const fontHandle = typeof document !== 'undefined' ? delayRender('anim fonts') : null;
if (typeof document !== 'undefined') {
  const faces = [600, 700].map((w) => new FontFace('Fredoka', `url(${staticFile(`toon/fonts/fredoka-latin-${w}-normal.woff2`)})`, { weight: String(w) }))
    .concat([new FontFace('Luckiest Guy', `url(${staticFile('toon/fonts/luckiest-guy-latin-400-normal.woff2')})`, { weight: '400' })]);
  Promise.all(faces.map((f) => f.load().then((x) => (document as any).fonts.add(x)))).catch(() => null)
    .finally(() => fontHandle !== null && continueRender(fontHandle));
}

const C = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const INK = '#1B1820';
const LW = 7;
const ROUND = 'Fredoka, "Inter", sans-serif';
const DISPLAY = '"Luckiest Guy", Fredoka, sans-serif';
const FLOOR = 1560;
const hash = (s: string) => [...(s || 'x')].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 9973, 7);
const rad = (d: number) => (d * Math.PI) / 180;

// ── palettes ──
const SKIN: Record<string, [string, string]> = { light: ['#F6D2B4', '#E2B592'], tan: ['#E0A877', '#C98C5C'], brown: ['#A9714B', '#8C5A38'],
  dark: ['#6E4630', '#573522'] };
const COLORS: Record<string, string> = { red: '#E5484D', orange: '#F28C38', yellow: '#F2C53B', green: '#3E9A6E', teal: '#22A39F', blue: '#2F6FD8',
  navy: '#2F4C8F', purple: '#8B5CF6', pink: '#F25C9A', brown: '#8C5A38', grey: '#8A8F98', black: '#2B2B33', white: '#F4F1EA', ginger: '#E08A3C',
  cream: '#F1E2C6', golden: '#E3B04B' };
const HAIRC: Record<string, string> = { black: '#1E1612', brown: '#5A3A28', blonde: '#E3B85A', red: '#B5482A', grey: '#B9B9BF', white: '#EDEDED' };
const col = (c?: string, d = '#2F6FD8') => (c && (COLORS[c] || (/^#/.test(c) ? c : ''))) || d;
const shade = (hex: string, k: number) => {
  const n = parseInt(hex.slice(1), 16); const f = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  return `#${[f(n >> 16), f((n >> 8) & 255), f(n & 255)].map((v) => v.toString(16).padStart(2, '0')).join('')}`;
};

// ── faces (shared by people and animals) ──
const Eyes: React.FC<{ y: number; dx: number; r: number; f: number; k: number; emo: string; lookX: number; skin: string; closed?: boolean }> = ({ y, dx, r, f, k, emo, lookX, skin, closed }) => {
  const cyc = (f + k * 13) % 95; const blink = closed ? 0 : cyc < 4 ? Math.abs(cyc - 2) / 2 : 1;
  const happy = emo === 'happy' || emo === 'love' || emo === 'laugh';
  return <g>{[-dx, dx].map((ex, i) => (closed || (happy && emo === 'laugh'))
    ? <path key={i} d={`M${ex - r * 0.8},${y} Q${ex},${y + (closed ? r * 0.5 : -r * 0.8)} ${ex + r * 0.8},${y}`} fill="none" stroke={INK} strokeWidth={LW} strokeLinecap="round" />
    : <g key={i}>
      <ellipse cx={ex} cy={y} rx={r} ry={Math.max(3, r * 1.25 * blink * (emo === 'shocked' ? 1.25 : 1))} fill="#fff" stroke={INK} strokeWidth={LW - 1} />
      {blink > 0.4 ? (emo === 'love' ? <path d={`M${ex},${y + r * 0.45} l${-r * 0.5},${-r * 0.5} a${r * 0.25},${r * 0.25} 0 0 1 ${r * 0.5},0 a${r * 0.25},${r * 0.25} 0 0 1 ${r * 0.5},0 z`} fill="#E5484D" />
        : <circle cx={ex + lookX * r * 0.35} cy={y + 3} r={r * 0.42} fill={INK} />) : null}
      {emo === 'sad' || emo === 'angry' ? <path d={`M${ex - r * 1.1},${y - r * 1.45 + (emo === 'angry' ? (i ? -1 : 1) * r * 0.35 : (i ? 1 : -1) * r * 0.35)} L${ex + r * 1.1},${y - r * 1.45 - (emo === 'angry' ? (i ? -1 : 1) * r * 0.35 : (i ? 1 : -1) * r * 0.35)}`}
        stroke={INK} strokeWidth={LW + 2} strokeLinecap="round" /> : null}
    </g>)}{skin ? null : null}</g>;
};
const Mouth: React.FC<{ y: number; w: number; talking: boolean; open: number; emo: string }> = ({ y, w, talking, open, emo }) => {
  if (talking && open > 0.08) { const ry = 5 + w * 0.5 * open;
    return <g><ellipse cx={0} cy={y + ry * 0.3} rx={w * 0.55 + 6 * open} ry={ry} fill="#6E1E2A" stroke={INK} strokeWidth={LW} />
      {open > 0.45 ? <ellipse cx={0} cy={y + ry * 0.85} rx={w * 0.28} ry={ry * 0.32} fill="#E06A7A" /> : null}</g>; }
  if (emo === 'laugh') return <path d={`M${-w},${y - 8} C${-w * 0.9},${y + w * 0.9} ${w * 0.9},${y + w * 0.9} ${w},${y - 8} Z`} fill="#6E1E2A" stroke={INK} strokeWidth={LW} strokeLinejoin="round" />;
  if (emo === 'happy' || emo === 'love') return <path d={`M${-w * 0.8},${y - 6} C${-w * 0.4},${y + w * 0.55} ${w * 0.4},${y + w * 0.55} ${w * 0.8},${y - 6}`} fill="none" stroke={INK} strokeWidth={LW + 1} strokeLinecap="round" />;
  if (emo === 'sad') return <path d={`M${-w * 0.6},${y + 14} C${-w * 0.3},${y - 10} ${w * 0.3},${y - 10} ${w * 0.6},${y + 14}`} fill="none" stroke={INK} strokeWidth={LW + 1} strokeLinecap="round" />;
  if (emo === 'shocked') return <ellipse cx={0} cy={y + 6} rx={w * 0.32} ry={w * 0.42} fill="#6E1E2A" stroke={INK} strokeWidth={LW} />;
  if (emo === 'angry') return <path d={`M${-w * 0.55},${y + 8} L${w * 0.55},${y + 8}`} stroke={INK} strokeWidth={LW + 2} strokeLinecap="round" />;
  return <path d={`M${-w * 0.5},${y} C${-w * 0.2},${y + 12} ${w * 0.2},${y + 12} ${w * 0.5},${y}`} fill="none" stroke={INK} strokeWidth={LW + 1} strokeLinecap="round" />;
};

type Pose = { f: number; talking: boolean; open: number; emo: string; action: string; lookX: number; gestT: number; k: number };

// ── people: any age, skin tone, hair style and outfit ──
const POSE: Record<string, [number, number, number, number]> = {
  idle: [10, 10, 10, 10], talk: [40, 60, 14, 14], wave: [160, 18, 14, 10], point: [96, 6, 12, 12], shrug: [38, 112, 38, 112],
  dance: [140, 40, 140, 40], cheer: [165, 10, 165, 10], hug: [80, 60, 80, 60], cry: [150, 100, 150, 100], think: [150, 120, 12, 12],
  facepalm: [150, 101, 12, 12], eat: [130, 120, 12, 12], phone: [150, 115, 12, 12], angry: [30, 140, 30, 140],
};
const Limb: React.FC<{ sx: number; sy: number; side: 1 | -1; out: number; bend: number; color: string; hand: string; up: number; fore: number; w: number }> = ({ sx, sy, side, out, bend, color, hand, up, fore, w }) => {
  const ex = sx + side * Math.sin(rad(out)) * up, ey = sy + Math.cos(rad(out)) * up;
  const hx = ex + side * Math.sin(rad(out + bend)) * fore, hy = ey + Math.cos(rad(out + bend)) * fore;
  const d = `M${sx},${sy} L${ex},${ey} L${hx},${hy}`;
  return <g><path d={d} fill="none" stroke={INK} strokeWidth={w + LW * 2} strokeLinecap="round" strokeLinejoin="round" />
    <path d={d} fill="none" stroke={color} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" />
    <circle cx={hx} cy={hy} r={w * 0.5} fill={hand} stroke={INK} strokeWidth={LW} /></g>;
};
const HairBack: React.FC<{ style: string; c: string }> = ({ style, c }) => {
  const st = { fill: c, stroke: INK, strokeWidth: LW, strokeLinejoin: 'round' as const };
  if (style === 'long') return <path d="M-150,-830 C-190,-640 -170,-560 -120,-540 L120,-540 C170,-560 190,-640 150,-830 Z" {...st} />;
  if (style === 'bun') return <circle cx={0} cy={-985} r={62} {...st} />;
  if (style === 'ponytail') return <path d="M120,-900 C230,-880 240,-720 180,-640 C200,-740 170,-820 110,-850 Z" {...st} />;
  if (style === 'curly') return <g {...st}>{[-150, -95, 0, 95, 150].map((x, i) => <circle key={i} cx={x} cy={-860 - (Math.abs(x) < 100 ? 70 : 0)} r={70} />)}</g>;
  if (style === 'hijab') return <path d="M-175,-820 C-180,-1010 180,-1010 175,-820 L190,-560 C120,-520 -120,-520 -190,-560 Z" {...st} />;
  return null;
};
const HairFront: React.FC<{ style: string; c: string }> = ({ style, c }) => {
  const st = { fill: c, stroke: INK, strokeWidth: LW, strokeLinejoin: 'round' as const };
  if (style === 'bald') return null;
  if (style === 'hijab') return <path d="M-140,-880 C-120,-960 120,-960 140,-880 C100,-920 -100,-920 -140,-880 Z" {...st} />;
  if (style === 'spiky') return <path d="M-135,-840 L-150,-930 L-95,-905 L-80,-985 L-30,-925 L0,-1000 L35,-925 L85,-985 L95,-905 L150,-930 L135,-840 C80,-890 -80,-890 -135,-840 Z" {...st} />;
  if (style === 'curly') return <g {...st}>{[-110, -50, 10, 70, 120].map((x, i) => <circle key={i} cx={x} cy={-915 + (i % 2) * 18} r={46} />)}</g>;
  if (style === 'long' || style === 'ponytail' || style === 'bun')
    return <path d="M-140,-850 C-140,-990 140,-990 140,-850 C110,-905 40,-920 0,-890 C-40,-920 -110,-905 -140,-850 Z" {...st} />;
  return <path d="M-135,-845 L-142,-930 C-90,-985 90,-985 142,-930 L135,-845 C120,-885 60,-905 -10,-898 L-40,-930 L-60,-896 C-100,-890 -125,-870 -135,-845 Z" {...st} />;
};
const Person: React.FC<{ a: Actor } & Pose> = ({ a, f, talking, open, emo, action, lookX, gestT, k }) => {
  const [skin, skinD] = SKIN[a.skin || 'tan'] || SKIN.tan;
  const shirt = col(a.color, ['#2F6FD8', '#E5484D', '#3E9A6E', '#F2C53B', '#8B5CF6'][k % 5]);
  const hairC = HAIRC[a.hairColor || ''] || (a.age === 'elder' ? HAIRC.grey : HAIRC.black);
  const style = a.hair || (a.gender === 'woman' ? 'long' : 'short');
  const W = a.age === 'kid' ? 0.9 : a.gender === 'woman' ? 0.95 : 1.05;
  const pose = POSE[action] || (talking ? POSE.talk : POSE.idle);
  const idle = POSE.idle; const g = Math.min(1, gestT);
  const sway = talking || action === 'dance' ? Math.sin((f + k) * 0.32) * 10 : 0;
  const ang = (i: number) => idle[i] + (pose[i] - idle[i]) * g + (i % 2 === 0 ? sway : 0)
    + (action === 'wave' && i === 1 ? Math.sin(f * 0.5) * 26 * g : 0) + (action === 'dance' ? Math.sin(f * 0.4 + i) * 30 : 0);
  const tilt = action === 'dance' ? Math.sin(f * 0.25) * 8 : talking ? Math.sin((f + k) / 9) * 3 : action === 'sad' || emo === 'sad' ? 6 : 0;
  const shY = -600, shX = 128 * W;
  const torso = `M${-shX},${shY + 10} C${-shX - 18},${shY - 40} ${shX + 18},${shY - 40} ${shX},${shY + 10} L${118 * W + 14},-330 C${60 * W},-300 ${-60 * W},-300 ${-118 * W - 14},-330 Z`;
  const step = action === 'walk' || action === 'run' ? Math.sin(f * (action === 'run' ? 0.7 : 0.4)) * 30 : action === 'dance' ? Math.sin(f * 0.4) * 18 : 0;
  const dress = a.gender === 'woman' && a.age !== 'kid' && (k % 2 === 0);
  return (
    <g transform={`rotate(${tilt * 0.3} 0 0)`}>
      {dress ? <path d={`M${-120 * W},-340 L${-170 * W},-110 L${170 * W},-110 L${120 * W},-340 Z`} fill={shirt} stroke={INK} strokeWidth={LW} strokeLinejoin="round" /> : null}
      {[-1, 1].map((s) => <g key={s} transform={`rotate(${s * step} ${s * 56 * W} -340)`}>
        <rect x={s * 56 * W - 36 * W} y={-340} width={72 * W} height={330} rx={30} fill={dress ? skin : '#2E3A55'} stroke={INK} strokeWidth={LW} />
        <ellipse cx={s * 62 * W} cy={-8} rx={64} ry={30} fill={dress ? '#C2413B' : '#F4F1EA'} stroke={INK} strokeWidth={LW} /></g>)}
      <path d={torso} fill={shirt} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
      <path d={`M${shX - 30},${shY} L${118 * W},-332 C${80 * W},-312 ${40 * W},-306 ${20 * W},-304 Z`} fill={shade(shirt, 0.82)} opacity={0.6} />
      <Limb sx={-shX + 16} sy={shY + 8} side={-1} out={ang(2)} bend={ang(3)} color={shirt} hand={skin} up={150} fore={140} w={56} />
      <Limb sx={shX - 16} sy={shY + 8} side={1} out={ang(0)} bend={ang(1)} color={shirt} hand={skin} up={150} fore={140} w={56} />
      <g transform={`translate(0,-640) rotate(${tilt}) translate(0,640)`}>
        <HairBack style={style} c={style === 'hijab' ? shade(shirt, 0.75) : hairC} />
        <rect x={-34} y={-680} width={68} height={70} fill={skinD} stroke={INK} strokeWidth={LW} />
        {style !== 'hijab' ? <><circle cx={-136} cy={-800} r={32} fill={skin} stroke={INK} strokeWidth={LW} /><circle cx={136} cy={-800} r={32} fill={skin} stroke={INK} strokeWidth={LW} /></> : null}
        <ellipse cx={0} cy={-800} rx={132} ry={150} fill={skin} stroke={INK} strokeWidth={LW} />
        <ellipse cx={-80} cy={-760} rx={24} ry={13} fill="#E8846F" opacity={0.35} /><ellipse cx={80} cy={-760} rx={24} ry={13} fill="#E8846F" opacity={0.35} />
        <HairFront style={style} c={style === 'hijab' ? shade(shirt, 0.75) : hairC} />
        <Eyes y={-815} dx={48} r={27} f={f} k={k} emo={emo} lookX={lookX} skin={skin} closed={action === 'sleep'} />
        <path d="M-6,-806 C-22,-780 -14,-768 8,-770" fill="none" stroke={skinD} strokeWidth={LW} strokeLinecap="round" />
        {a.beard ? <path d="M-120,-760 C-110,-640 -50,-600 0,-598 C50,-600 110,-640 120,-760 C90,-700 50,-690 0,-690 C-50,-690 -90,-700 -120,-760 Z" fill={hairC} stroke={INK} strokeWidth={LW} /> : null}
        <Mouth y={-738} w={44} talking={talking} open={open} emo={emo} />
        {a.glasses ? <g fill="none" stroke={INK} strokeWidth={6}><circle cx={-48} cy={-815} r={42} /><circle cx={48} cy={-815} r={42} /><path d="M-6,-818 L6,-818" /></g> : null}
        {a.age === 'elder' && !a.glasses ? <path d="M-80,-860 Q-48,-870 -20,-860 M20,-860 Q48,-870 80,-860" fill="none" stroke={INK} strokeWidth={4} /> : null}
      </g>
    </g>
  );
};

// ── animals: one friendly body, ears/tail/face by kind ──
const FUR: Record<string, string> = { cat: '#E08A3C', dog: '#C68A4E', rabbit: '#F1EDE6', bear: '#8C5A38', mouse: '#A9A9B3', fox: '#E8692E', pig: '#F4A9B8', panda: '#F4F1EA', lion: '#E3B04B', monkey: '#8C5A38' };
const Animal: React.FC<{ a: Actor } & Pose> = ({ a, f, talking, open, emo, action, lookX, k }) => {
  const kind = a.kind in FUR ? a.kind : 'cat';
  const fur = col(a.color, FUR[kind]); const furD = shade(fur, 0.82);
  const tail = Math.sin(f / 7 + k) * 14;
  const ear = (side: 1 | -1) => {
    const st = { fill: fur, stroke: INK, strokeWidth: LW, strokeLinejoin: 'round' as const };
    if (kind === 'dog') return <path d={`M${side * 120},-600 C${side * 210},-600 ${side * 220},-430 ${side * 165},-400 C${side * 140},-470 ${side * 120},-520 ${side * 95},-560 Z`} {...st} fill={furD} />;
    if (kind === 'rabbit') return <g transform={`rotate(${side * 10 + Math.sin(f / 11 + side) * 4} ${side * 55} -620)`}><ellipse cx={side * 55} cy={-790} rx={42} ry={150} {...st} /><ellipse cx={side * 55} cy={-780} rx={20} ry={110} fill="#F4A9B8" /></g>;
    if (kind === 'bear' || kind === 'panda' || kind === 'mouse' || kind === 'monkey') { const r = kind === 'mouse' ? 85 : 52;
      return <g><circle cx={side * (kind === 'mouse' ? 140 : 118)} cy={kind === 'mouse' ? -640 : -660} r={r} {...st} fill={kind === 'panda' ? INK : fur} />
        <circle cx={side * (kind === 'mouse' ? 140 : 118)} cy={kind === 'mouse' ? -640 : -660} r={r * 0.55} fill={kind === 'panda' ? '#555' : '#F4A9B8'} /></g>; }
    if (kind === 'pig') return <path d={`M${side * 70},-650 L${side * 140},-700 L${side * 130},-610 Z`} {...st} />;
    return <g><path d={`M${side * 50},-645 L${side * 115},-760 L${side * 135},-610 Z`} {...st} /><path d={`M${side * 72},-650 L${side * 112},-725 L${side * 120},-640 Z`} fill="#F4A9B8" /></g>;
  };
  const jump = action === 'jump' ? -Math.abs(Math.sin(f * 0.22)) * 160 : action === 'walk' || action === 'run' ? -Math.abs(Math.sin(f * 0.35)) * 26 : 0;
  return (
    <g transform={`translate(0,${jump})`}>
      {kind === 'lion' ? <circle cx={0} cy={-520} r={225} fill="#B8742A" stroke={INK} strokeWidth={LW} /> : null}
      {/* tail */}
      <path d={kind === 'rabbit' || kind === 'bear' || kind === 'panda' ? 'M150,-120 m-40,0 a40,40 0 1,0 80,0 a40,40 0 1,0 -80,0'
        : `M150,-110 C${280 + tail},-140 ${300 + tail},-280 ${240 + tail * 1.5},-360`}
        fill={kind === 'rabbit' || kind === 'bear' || kind === 'panda' ? fur : 'none'} stroke={INK} strokeWidth={kind === 'rabbit' || kind === 'bear' || kind === 'panda' ? LW : 46} strokeLinecap="round" />
      {kind !== 'rabbit' && kind !== 'bear' && kind !== 'panda' ? <path d={`M150,-110 C${280 + tail},-140 ${300 + tail},-280 ${240 + tail * 1.5},-360`} fill="none" stroke={kind === 'pig' ? '#F4A9B8' : fur} strokeWidth={32} strokeLinecap="round" /> : null}
      {kind === 'fox' ? <circle cx={240 + tail * 1.5} cy={-360} r={18} fill="#F4F1EA" stroke={INK} strokeWidth={4} /> : null}
      {/* body + legs */}
      <ellipse cx={0} cy={-190} rx={175} ry={190} fill={fur} stroke={INK} strokeWidth={LW} />
      <ellipse cx={0} cy={-170} rx={100} ry={130} fill={kind === 'panda' ? '#F4F1EA' : shade(fur, 1.12)} opacity={0.85} />
      {[-1, 1].map((s) => <ellipse key={s} cx={s * 85} cy={-14} rx={62} ry={34} fill={kind === 'panda' ? INK : furD} stroke={INK} strokeWidth={LW} />)}
      {/* head */}
      <g transform={`translate(0,-470) rotate(${talking ? Math.sin((f + k) / 9) * 4 : 0}) translate(0,470)`}>
        {ear(-1)}{ear(1)}
        <ellipse cx={0} cy={-520} rx={155} ry={140} fill={fur} stroke={INK} strokeWidth={LW} />
        {kind === 'panda' ? <><ellipse cx={-55} cy={-535} rx={42} ry={52} fill={INK} /><ellipse cx={55} cy={-535} rx={42} ry={52} fill={INK} /></> : null}
        {kind === 'fox' || kind === 'dog' || kind === 'monkey' ? <ellipse cx={0} cy={-460} rx={85} ry={62} fill="#F4F1EA" stroke={INK} strokeWidth={LW - 2} /> : null}
        <Eyes y={-540} dx={55} r={24} f={f} k={k} emo={emo} lookX={lookX} skin="" closed={action === 'sleep'} />
        {kind === 'pig' ? <g><ellipse cx={0} cy={-470} rx={46} ry={32} fill="#F08DA2" stroke={INK} strokeWidth={LW} /><circle cx={-15} cy={-470} r={7} fill={INK} /><circle cx={15} cy={-470} r={7} fill={INK} /></g>
          : <path d="M-18,-488 L18,-488 L0,-468 Z" fill={kind === 'dog' || kind === 'bear' || kind === 'panda' ? INK : '#E8697E'} stroke={INK} strokeWidth={4} strokeLinejoin="round" />}
        {kind === 'cat' || kind === 'mouse' || kind === 'rabbit' || kind === 'fox' || kind === 'lion' ? <g stroke={INK} strokeWidth={4} strokeLinecap="round">
          {[-1, 1].map((s) => <g key={s}><path d={`M${s * 40},-470 L${s * 130},-490`} /><path d={`M${s * 40},-462 L${s * 130},-455`} /></g>)}</g> : null}
        <Mouth y={-440} w={32} talking={talking} open={open} emo={emo} />
        {kind === 'dog' && (emo === 'happy' || action === 'jump') && !talking ? <path d="M-14,-418 C-16,-380 16,-380 14,-418 Z" fill="#E8697E" stroke={INK} strokeWidth={4} /> : null}
      </g>
    </g>
  );
};

// a bird flies (or perches) with flapping wings
const Bird: React.FC<{ a: Actor } & Pose> = ({ a, f, talking, open, emo, lookX, k }) => {
  const c = col(a.color, '#4CC9F0'); const flap = Math.sin(f * 0.6 + k) * 30;
  return <g>
    <path d={`M-40,-300 C-170,${-400 - flap} -230,${-330 - flap} -250,${-260 - flap * 0.5} C-170,-270 -90,-260 -40,-250 Z`} fill={shade(c, 0.85)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
    <ellipse cx={0} cy={-260} rx={150} ry={130} fill={c} stroke={INK} strokeWidth={LW} />
    <path d={`M40,-300 C170,${-400 - flap} 230,${-330 - flap} 250,${-260 - flap * 0.5} C170,-270 90,-260 40,-250 Z`} fill={shade(c, 0.85)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
    <Eyes y={-300} dx={45} r={20} f={f} k={k} emo={emo} lookX={lookX} skin="" />
    <path d={talking && open > 0.2 ? 'M-26,-250 L0,-215 L26,-250 L0,-200 Z' : 'M-26,-255 L26,-255 L0,-215 Z'} fill="#F2B53B" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
    <path d="M-30,-130 L-40,-80 M30,-130 L40,-80" stroke="#F2B53B" strokeWidth={10} strokeLinecap="round" />
  </g>;
};

// ── props: things the story mentions ──
const PROP: Record<string, (f: number) => React.ReactNode> = {
  phone: () => <g><rect x={-55} y={-100} width={110} height={200} rx={20} fill="#2B2B33" stroke={INK} strokeWidth={LW} /><rect x={-42} y={-80} width={84} height={150} rx={8} fill="#8FD3F4" /></g>,
  coffee: (f) => <g><rect x={-60} y={-70} width={120} height={130} rx={18} fill="#F4F1EA" stroke={INK} strokeWidth={LW} /><path d="M60,-40 C110,-40 110,30 60,30" fill="none" stroke={INK} strokeWidth={LW} />
    {[0, 1].map((i) => <path key={i} d={`M${-20 + i * 40},-90 C${-35 + i * 40},${-120 - (f % 20)} ${-5 + i * 40},-140 ${-20 + i * 40},-170`} fill="none" stroke="#bbb" strokeWidth={6} opacity={0.7} />)}</g>,
  laptop: () => <g><rect x={-130} y={-120} width={260} height={160} rx={12} fill="#596070" stroke={INK} strokeWidth={LW} /><rect x={-110} y={-102} width={220} height={124} fill="#8FD3F4" /><path d="M-170,40 L170,40 L150,70 L-150,70 Z" fill="#8A8F98" stroke={INK} strokeWidth={LW} /></g>,
  heart: (f) => <path transform={`scale(${1 + Math.sin(f * 0.3) * 0.08})`} d="M0,70 C-150,-20 -110,-130 -40,-120 C-15,-115 0,-95 0,-80 C0,-95 15,-115 40,-120 C110,-130 150,-20 0,70 Z" fill="#E5484D" stroke={INK} strokeWidth={LW} />,
  money: () => <g><rect x={-120} y={-60} width={240} height={120} rx={14} fill="#7FC97F" stroke={INK} strokeWidth={LW} /><circle cx={0} cy={0} r={36} fill="#5AA55A" stroke={INK} strokeWidth={5} /><text x={0} y={18} textAnchor="middle" fontFamily={DISPLAY} fontSize={56} fill="#fff">$</text></g>,
  gift: () => <g><rect x={-100} y={-80} width={200} height={160} rx={10} fill="#E5484D" stroke={INK} strokeWidth={LW} /><rect x={-20} y={-80} width={40} height={160} fill="#F2C53B" /><path d="M-60,-80 C-90,-150 -10,-140 0,-80 C10,-140 90,-150 60,-80" fill="none" stroke="#F2C53B" strokeWidth={16} /></g>,
  pizza: () => <g><path d="M-120,-80 L120,-80 L0,140 Z" fill="#F2C53B" stroke={INK} strokeWidth={LW} strokeLinejoin="round" /><path d="M-130,-95 L130,-95 L120,-70 L-120,-70 Z" fill="#C98B5F" stroke={INK} strokeWidth={LW} />{[[-40, -30], [30, -20], [0, 40]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r={20} fill="#E5484D" stroke={INK} strokeWidth={4} />)}</g>,
  cake: () => <g><rect x={-130} y={-40} width={260} height={120} rx={14} fill="#F4A9B8" stroke={INK} strokeWidth={LW} /><path d="M-130,-10 C-90,20 -50,-20 0,10 C50,-20 90,20 130,-10" fill="none" stroke="#fff" strokeWidth={14} /><rect x={-8} y={-110} width={16} height={70} fill="#8FD3F4" stroke={INK} strokeWidth={4} /><ellipse cx={0} cy={-125} rx={12} ry={20} fill="#F2C53B" /></g>,
  ball: (f) => <g transform={`rotate(${f * 6})`}><circle r={80} fill="#F4F1EA" stroke={INK} strokeWidth={LW} /><path d="M-80,0 C-30,-30 30,-30 80,0 M-80,0 C-30,30 30,30 80,0" fill="none" stroke="#E5484D" strokeWidth={8} /></g>,
  book: () => <g><path d="M-140,-80 L0,-60 L140,-80 L140,80 L0,100 L-140,80 Z" fill="#F4F1EA" stroke={INK} strokeWidth={LW} strokeLinejoin="round" /><path d="M0,-60 L0,100" stroke={INK} strokeWidth={LW} /></g>,
  ring: (f) => <g transform={`rotate(${Math.sin(f * 0.2) * 10})`}><circle r={60} fill="none" stroke="#E3B04B" strokeWidth={22} /><path d="M-30,-60 L0,-110 L30,-60 Z" fill="#8FD3F4" stroke={INK} strokeWidth={5} /></g>,
  flower: () => <g><path d="M0,0 L0,160" stroke="#3E9A6E" strokeWidth={14} />{[0, 72, 144, 216, 288].map((a) => <ellipse key={a} cx={Math.cos(rad(a)) * 50} cy={Math.sin(rad(a)) * 50} rx={40} ry={30} transform={`rotate(${a} ${Math.cos(rad(a)) * 50} ${Math.sin(rad(a)) * 50})`} fill="#F25C9A" stroke={INK} strokeWidth={5} />)}<circle r={34} fill="#F2C53B" stroke={INK} strokeWidth={5} /></g>,
  bulb: (f) => <g><circle cx={0} cy={-30} r={90} fill="#FFE27A" stroke={INK} strokeWidth={LW} opacity={0.85 + Math.sin(f * 0.3) * 0.15} /><rect x={-40} y={55} width={80} height={60} rx={10} fill="#8A8F98" stroke={INK} strokeWidth={LW} /></g>,
  clock: (f) => <g><circle r={95} fill="#F4F1EA" stroke={INK} strokeWidth={LW} /><path d={`M0,0 L0,-60 M0,0 L${Math.sin(f * 0.1) * 70},${-Math.cos(f * 0.1) * 70}`} stroke={INK} strokeWidth={10} strokeLinecap="round" /></g>,
  trophy: () => <g><path d="M-80,-110 L80,-110 C80,0 40,30 0,30 C-40,30 -80,0 -80,-110 Z" fill="#E3B04B" stroke={INK} strokeWidth={LW} /><rect x={-15} y={30} width={30} height={50} fill="#C9962E" stroke={INK} strokeWidth={5} /><rect x={-70} y={80} width={140} height={34} rx={8} fill="#8C5A38" stroke={INK} strokeWidth={LW} /></g>,
  car: (f) => <g transform={`translate(${Math.sin(f * 0.05) * 8},0)`}><path d="M-260,0 L-240,-90 C-200,-150 -120,-170 -40,-170 L80,-170 C150,-170 200,-120 230,-80 L270,-70 L270,0 Z" fill="#E5484D" stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
    <path d="M-170,-95 C-140,-140 -80,-150 -20,-150 L-20,-95 Z M10,-150 L80,-150 C120,-150 160,-120 180,-95 L10,-95 Z" fill="#8FD3F4" stroke={INK} strokeWidth={5} />{[-150, 160].map((x) => <circle key={x} cx={x} cy={10} r={56} fill="#2B2B33" stroke={INK} strokeWidth={LW} />)}</g>,
  bag: () => <g><path d="M-100,-60 L100,-60 L120,110 L-120,110 Z" fill="#F28C38" stroke={INK} strokeWidth={LW} strokeLinejoin="round" /><path d="M-50,-60 C-50,-140 50,-140 50,-60" fill="none" stroke={INK} strokeWidth={LW + 4} /></g>,
  food: () => <g><ellipse cx={0} cy={30} rx={150} ry={50} fill="#F4F1EA" stroke={INK} strokeWidth={LW} /><path d="M-90,20 C-90,-60 90,-60 90,20 Z" fill="#C98B5F" stroke={INK} strokeWidth={LW} /><circle cx={-30} cy={-15} r={14} fill="#3E9A6E" /><circle cx={30} cy={-5} r={12} fill="#E5484D" /></g>,
  tv: () => <g><rect x={-170} y={-120} width={340} height={220} rx={18} fill="#2B2B33" stroke={INK} strokeWidth={LW} /><rect x={-148} y={-100} width={296} height={180} rx={8} fill="#4CC9F0" /><path d="M-60,100 L-90,150 M60,100 L90,150" stroke={INK} strokeWidth={LW} /></g>,
  umbrella: () => <g><path d="M-170,0 C-170,-170 170,-170 170,0 C130,-30 100,-30 57,0 C30,-30 -30,-30 -57,0 C-100,-30 -130,-30 -170,0 Z" fill="#8B5CF6" stroke={INK} strokeWidth={LW} strokeLinejoin="round" /><path d="M0,-150 L0,150 C0,190 -50,190 -50,150" fill="none" stroke={INK} strokeWidth={LW + 2} /></g>,
};

// ── places ──
const Sky: React.FC<{ top: string; bottom: string }> = ({ top, bottom }) => <><defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={top} /><stop offset="1" stopColor={bottom} /></linearGradient></defs><rect x={-400} y={-400} width={1880} height={2800} fill="url(#sky)" /></>;
const Floor: React.FC<{ c: string; lines?: string }> = ({ c, lines }) => <><rect x={-400} y={FLOOR - 40} width={1880} height={900} fill={c} stroke={INK} strokeWidth={LW} />
  {lines ? Array.from({ length: 6 }).map((_, i) => <path key={i} d={`M-400,${FLOOR + 30 + i * 90} H1480`} stroke={lines} strokeWidth={6} />) : null}</>;
const Win: React.FC<{ x: number; y: number; night?: boolean }> = ({ x, y, night }) => <g transform={`translate(${x},${y})`}><rect x={-150} y={-200} width={300} height={360} rx={10} fill={night ? '#22305A' : '#8FD3F4'} stroke={INK} strokeWidth={10} />
  {night ? <circle cx={60} cy={-110} r={36} fill="#F4F1EA" /> : <circle cx={70} cy={-110} r={40} fill="#FFE27A" />}<path d="M-150,-20 H150 M0,-200 V160" stroke={INK} strokeWidth={8} /></g>;
const Tree: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => <g transform={`translate(${x},${y}) scale(${s})`}><rect x={-30} y={-260} width={60} height={260} fill="#8C5A38" stroke={INK} strokeWidth={LW} />
  {[[-90, -300], [90, -300], [0, -420]].map(([cx, cy], i) => <circle key={i} cx={cx} cy={cy} r={130} fill="#3E9A6E" stroke={INK} strokeWidth={LW} />)}</g>;
const Building: React.FC<{ x: number; w: number; h: number; c: string; night?: boolean }> = ({ x, w, h, c, night }) => <g><rect x={x} y={FLOOR - 60 - h} width={w} height={h} fill={c} stroke={INK} strokeWidth={LW} />
  {Array.from({ length: Math.floor(h / 130) }).map((_, r) => Array.from({ length: Math.max(1, Math.floor(w / 110)) }).map((__, q) =>
    <rect key={`${r}-${q}`} x={x + 30 + q * 110} y={FLOOR - 60 - h + 40 + r * 130} width={60} height={80} fill={night ? ((r + q) % 3 ? '#FFE27A' : '#33406A') : '#BFE6F7'} stroke={INK} strokeWidth={4} />))}</g>;

const SETS: Record<string, (f: number) => React.ReactNode> = {
  home: () => <g><rect x={-400} y={-400} width={1880} height={2800} fill="#F4DFB8" />{Array.from({ length: 16 }).map((_, i) => <rect key={i} x={-400 + i * 130} y={-400} width={60} height={2000} fill="#EED4A6" opacity={0.6} />)}
    <Floor c="#B27645" lines="#9C6539" /><Win x={180} y={620} /><g transform="translate(800,560)"><rect x={-110} y={-80} width={220} height={160} rx={8} fill="#FFF8EA" stroke={INK} strokeWidth={9} /><path d="M-80,50 L-20,-20 L20,20 L50,-10 L80,50 Z" fill="#6BBF7A" stroke={INK} strokeWidth={5} /></g>
    <g transform={`translate(540,${FLOOR - 40})`}><rect x={-470} y={-330} width={940} height={260} rx={70} fill="#4F7CAC" stroke={INK} strokeWidth={LW} /><rect x={-500} y={-150} width={1000} height={170} rx={50} fill="#5B8BC0" stroke={INK} strokeWidth={LW} /></g></g>,
  kitchen: () => <g><rect x={-400} y={-400} width={1880} height={2800} fill="#DFF1EA" />{Array.from({ length: 12 }).map((_, i) => <path key={i} d={`M-400,${300 + i * 80} H1480`} stroke="#C8E5DA" strokeWidth={4} />)}
    <Floor c="#E8D4B0" lines="#D6BE95" /><rect x={-400} y={FLOOR - 420} width={1880} height={40} fill="#C9A26B" stroke={INK} strokeWidth={LW} /><rect x={-400} y={FLOOR - 380} width={1880} height={340} fill="#7FB3D5" stroke={INK} strokeWidth={LW} />
    {[-200, 200, 600, 1000].map((x) => <rect key={x} x={x} y={FLOOR - 340} width={320} height={260} rx={10} fill="#8FC1E0" stroke={INK} strokeWidth={5} />)}
    <g transform="translate(260,520)"><rect x={-200} y={-140} width={400} height={240} rx={10} fill="#F4F1EA" stroke={INK} strokeWidth={LW} /><rect x={-170} y={-110} width={160} height={180} fill="#BFE6F7" stroke={INK} strokeWidth={4} /><rect x={10} y={-110} width={160} height={180} fill="#BFE6F7" stroke={INK} strokeWidth={4} /></g>
    <g transform="translate(820,560)"><circle r={70} fill="#F2C53B" stroke={INK} strokeWidth={LW} /><path d="M-15,-70 L15,-70 L5,-110 L-5,-110 Z" fill="#3E9A6E" /></g></g>,
  bedroom: (f) => <g><rect x={-400} y={-400} width={1880} height={2800} fill="#D9D1F2" /><Floor c="#A58BCF" /><Win x={820} y={600} night />
    <g transform={`translate(420,${FLOOR - 60})`}><rect x={-420} y={-300} width={80} height={320} rx={20} fill="#8C5A38" stroke={INK} strokeWidth={LW} /><rect x={-380} y={-170} width={800} height={190} rx={30} fill="#F4F1EA" stroke={INK} strokeWidth={LW} />
      <rect x={-330} y={-230} width={210} height={90} rx={40} fill="#fff" stroke={INK} strokeWidth={LW} /><rect x={-100} y={-200} width={520} height={110} rx={30} fill="#F25C9A" stroke={INK} strokeWidth={LW} /></g>
    {[0, 1, 2].map((i) => <circle key={i} cx={150 + i * 300} cy={180 + (i % 2) * 90} r={6 + Math.sin(f * 0.2 + i) * 3} fill="#fff" opacity={0.8} />)}</g>,
  office: () => <g><rect x={-400} y={-400} width={1880} height={2800} fill="#E6EBF2" /><Floor c="#9AA3B2" /><Win x={200} y={560} /><Win x={880} y={560} />
    <g transform={`translate(540,${FLOOR - 40})`}><rect x={-420} y={-260} width={840} height={40} rx={10} fill="#C9A26B" stroke={INK} strokeWidth={LW} /><rect x={-390} y={-220} width={30} height={220} fill="#8A8F98" stroke={INK} strokeWidth={5} /><rect x={360} y={-220} width={30} height={220} fill="#8A8F98" stroke={INK} strokeWidth={5} />
      <rect x={-130} y={-450} width={260} height={180} rx={12} fill="#2B2B33" stroke={INK} strokeWidth={LW} /><rect x={-112} y={-432} width={224} height={144} fill="#8FD3F4" /></g>
    <g transform="translate(980,1300)"><rect x={-40} y={-160} width={80} height={160} rx={20} fill="#C98B5F" stroke={INK} strokeWidth={LW} />{[-60, 0, 60].map((x) => <ellipse key={x} cx={x} cy={-220} rx={36} ry={80} fill="#3E9A6E" stroke={INK} strokeWidth={5} transform={`rotate(${x / 3} ${x} -220)`} />)}</g></g>,
  cafe: () => <g><rect x={-400} y={-400} width={1880} height={2800} fill="#F3E2CF" /><rect x={-400} y={-400} width={1880} height={500} fill="#3E2C23" /><Floor c="#6B4A35" lines="#5A3D2B" />
    <text x={540} y={20} textAnchor="middle" fontFamily={DISPLAY} fontSize={110} fill="#F2C53B" stroke={INK} strokeWidth={6} paintOrder="stroke">CAFÉ</text>
    {[200, 540, 880].map((x) => <g key={x} transform={`translate(${x},300)`}><path d="M0,-60 V0" stroke={INK} strokeWidth={6} /><path d="M-60,0 L60,0 L40,70 L-40,70 Z" fill="#F28C38" stroke={INK} strokeWidth={LW} /></g>)}
    <g transform={`translate(540,${FLOOR - 40})`}><ellipse cx={0} cy={-230} rx={260} ry={50} fill="#C9A26B" stroke={INK} strokeWidth={LW} /><rect x={-20} y={-230} width={40} height={230} fill="#8C5A38" stroke={INK} strokeWidth={5} /></g></g>,
  street: () => <g><Sky top="#8FD3F4" bottom="#DFF3FB" /><Building x={-300} w={420} h={900} c="#E8A87C" /><Building x={150} w={330} h={1150} c="#A2C4E0" /><Building x={510} w={380} h={820} c="#F2C53B" /><Building x={910} w={460} h={1050} c="#C3B1E1" />
    <Floor c="#8A8F98" /><path d={`M-400,${FLOOR + 160} H1480`} stroke="#F4F1EA" strokeWidth={14} strokeDasharray="80 60" /></g>,
  night: (f) => <g><Sky top="#0E1433" bottom="#2B2F6B" />{Array.from({ length: 24 }).map((_, i) => <circle key={i} cx={(i * 197) % 1080} cy={(i * 131) % 700} r={3 + (i % 3)} fill="#fff" opacity={0.5 + 0.5 * Math.sin(f * 0.1 + i)} />)}
    <circle cx={860} cy={260} r={90} fill="#F4F1EA" /><Building x={-300} w={420} h={900} c="#2E3A55" night /><Building x={150} w={330} h={1150} c="#3A2E55" night /><Building x={510} w={380} h={820} c="#2E4A55" night /><Building x={910} w={460} h={1050} c="#45325A" night /><Floor c="#3A3F4C" /></g>,
  park: (f) => <g><Sky top="#8FD3F4" bottom="#E8F7FF" /><circle cx={860} cy={260} r={100} fill="#FFE27A" />{[0, 1].map((i) => <g key={i} transform={`translate(${((f * 0.6 + i * 600) % 1600) - 300},${220 + i * 150})`}><ellipse rx={120} ry={50} fill="#fff" /><ellipse cx={70} cy={-30} rx={80} ry={50} fill="#fff" /></g>)}
    <path d={`M-400,${FLOOR - 200} C100,${FLOOR - 340} 700,${FLOOR - 120} 1480,${FLOOR - 300} L1480,2400 L-400,2400 Z`} fill="#8CCB6E" stroke={INK} strokeWidth={LW} /><Tree x={120} y={FLOOR - 120} /><Tree x={980} y={FLOOR - 160} s={0.85} /><Floor c="#6FB257" /></g>,
  beach: (f) => <g><Sky top="#5EC8F2" bottom="#C9F0FF" /><circle cx={850} cy={280} r={110} fill="#FFE27A" />
    <path d={`M-400,${FLOOR - 330 + Math.sin(f * 0.1) * 8} C0,${FLOOR - 360} 500,${FLOOR - 300} 1480,${FLOOR - 340} L1480,${FLOOR} L-400,${FLOOR} Z`} fill="#2F9FD8" stroke={INK} strokeWidth={LW} />
    <Floor c="#F3D79A" /><g transform={`translate(130,${FLOOR - 40})`}><path d="M0,0 L40,-520" stroke="#8C5A38" strokeWidth={30} />{[-60, 0, 60, 120].map((a) => <ellipse key={a} cx={40} cy={-520} rx={170} ry={40} fill="#3E9A6E" stroke={INK} strokeWidth={5} transform={`rotate(${a} 40 -520)`} />)}</g></g>,
  school: () => <g><rect x={-400} y={-400} width={1880} height={2800} fill="#FFF1D6" /><Floor c="#C9A26B" lines="#B68E58" />
    <g transform="translate(540,560)"><rect x={-420} y={-230} width={840} height={440} rx={16} fill="#2F5D4A" stroke="#8C5A38" strokeWidth={24} /><text x={-330} y={-80} fontFamily={ROUND} fontWeight={700} fontSize={70} fill="#F4F1EA">A + B = ?</text><path d="M-330,60 C-250,0 -150,100 -60,40" stroke="#F4F1EA" strokeWidth={8} fill="none" /></g></g>,
  shop: () => <g><rect x={-400} y={-400} width={1880} height={2800} fill="#FDE8EF" /><Floor c="#D7C2CF" />{[260, 620].map((y) => <g key={y}><rect x={-400} y={y} width={1880} height={30} fill="#C9A26B" stroke={INK} strokeWidth={5} />
    {Array.from({ length: 9 }).map((_, i) => <rect key={i} x={-300 + i * 170} y={y - 130} width={110} height={130} rx={12} fill={['#E5484D', '#F2C53B', '#3E9A6E', '#2F6FD8', '#8B5CF6'][i % 5]} stroke={INK} strokeWidth={5} />)}</g>)}</g>,
  space: (f) => <g><Sky top="#05051A" bottom="#1C1240" />{Array.from({ length: 40 }).map((_, i) => <circle key={i} cx={(i * 211) % 1080} cy={(i * 157) % 1900} r={2 + (i % 3)} fill="#fff" opacity={0.4 + 0.6 * Math.abs(Math.sin(f * 0.07 + i))} />)}
    <circle cx={820} cy={340} r={150} fill="#F28C38" stroke={INK} strokeWidth={LW} /><ellipse cx={820} cy={340} rx={240} ry={40} fill="none" stroke="#F2C53B" strokeWidth={14} /><ellipse cx={540} cy={FLOOR + 400} rx={1100} ry={500} fill="#8A8F98" stroke={INK} strokeWidth={LW} /></g>,
  forest: () => <g><Sky top="#BFE6C8" bottom="#EAF7EC" />{[-200, 150, 500, 850, 1200].map((x, i) => <Tree key={x} x={x} y={FLOOR - 80 - (i % 2) * 60} s={1.1 - (i % 2) * 0.25} />)}<Floor c="#5E9E4A" /></g>,
  party: (f) => <g><rect x={-400} y={-400} width={1880} height={2800} fill="#3A2E55" />{Array.from({ length: 30 }).map((_, i) => <rect key={i} x={(i * 173 + f * (i % 3 + 1)) % 1300 - 100} y={((i * 97) + f * 4 * ((i % 4) + 1)) % 1500} width={18} height={30} rx={4}
    fill={['#E5484D', '#F2C53B', '#3E9A6E', '#4CC9F0', '#F25C9A'][i % 5]} transform={`rotate(${f * 5 + i * 20} ${(i * 173) % 1080} ${(i * 97) % 1500})`} />)}<Floor c="#5A4A7A" /></g>,
  plain: () => <g><Sky top="#FFE6A7" bottom="#FFC6A8" /><Floor c="#F28C38" /></g>,
};
const setOf = (s: string) => SETS[s] ? s : 'plain';

// ── effects around the characters ──
const Fx: React.FC<{ kind: string; f: number; x: number; y: number }> = ({ kind, f, x, y }) => {
  if (kind === 'hearts' || kind === 'love') return <g>{[0, 1, 2].map((i) => { const t = ((f + i * 12) % 36) / 36;
    return <path key={i} transform={`translate(${x - 80 + i * 80},${y - t * 260}) scale(${0.5 + t * 0.3})`} opacity={1 - t} d="M0,40 C-80,-10 -60,-70 -20,-65 C-8,-62 0,-52 0,-44 C0,-52 8,-62 20,-65 C60,-70 80,-10 0,40 Z" fill="#E5484D" stroke={INK} strokeWidth={5} />; })}</g>;
  if (kind === 'tears' || kind === 'cry') return <g>{[-1, 1].map((s) => [0, 1].map((i) => { const t = ((f + i * 15 + (s + 1) * 5) % 30) / 30;
    return <ellipse key={`${s}${i}`} cx={x + s * 50} cy={y + 40 + t * 160} rx={12} ry={18} fill="#4CC9F0" opacity={1 - t} />; }))}</g>;
  if (kind === 'angry' || kind === 'steam') return <g>{[-1, 1].map((s) => <path key={s} d={`M${x + s * 90},${y - 120} q${s * 20},-40 0,-80 q${-s * 20},-40 0,-80`} fill="none" stroke="#bbb" strokeWidth={14} strokeLinecap="round" opacity={0.6 + 0.4 * Math.sin(f * 0.4)} />)}
    <text x={x + 130} y={y - 120} fontFamily={DISPLAY} fontSize={90} fill="#E5484D" stroke={INK} strokeWidth={5} paintOrder="stroke">#!</text></g>;
  if (kind === 'zzz' || kind === 'sleep') return <g>{[0, 1, 2].map((i) => { const t = ((f + i * 14) % 42) / 42;
    return <text key={i} x={x + 90 + t * 80} y={y - 140 - t * 200} fontFamily={DISPLAY} fontSize={50 + i * 14} fill="#fff" stroke={INK} strokeWidth={5} paintOrder="stroke" opacity={1 - t}>Z</text>; })}</g>;
  if (kind === 'question') return <text x={x + 120} y={y - 150 + Math.sin(f * 0.2) * 10} fontFamily={DISPLAY} fontSize={150} fill="#F2C53B" stroke={INK} strokeWidth={7} paintOrder="stroke">?</text>;
  if (kind === 'idea') return <g transform={`translate(${x},${y - 260})`}>{PROP.bulb(f)}</g>;
  if (kind === 'sparkle' || kind === 'stars') return <g>{[0, 1, 2, 3].map((i) => { const a = f * 0.05 + i * 1.57;
    return <path key={i} transform={`translate(${x + Math.cos(a) * 200},${y - 60 + Math.sin(a) * 120}) scale(${0.6 + 0.4 * Math.abs(Math.sin(f * 0.2 + i))})`} d="M0,-40 L10,-10 L40,0 L10,10 L0,40 L-10,10 L-40,0 L-10,-10 Z" fill="#F2C53B" stroke={INK} strokeWidth={4} />; })}</g>;
  if (kind === 'shock' || kind === 'surprise') return <text x={x + 120} y={y - 150} fontFamily={DISPLAY} fontSize={150} fill="#E5484D" stroke={INK} strokeWidth={7} paintOrder="stroke" transform={`rotate(${Math.sin(f) * 4} ${x + 150} ${y - 200})`}>!</text>;
  if (kind === 'music') return <g>{[0, 1].map((i) => { const t = ((f + i * 20) % 40) / 40;
    return <text key={i} x={x + 100 + i * 60} y={y - 120 - t * 200} fontSize={80} fill="#8B5CF6" stroke={INK} strokeWidth={4} paintOrder="stroke" opacity={1 - t}>♪</text>; })}</g>;
  return null;
};

// ── who stands where ──
const sizeOf = (a?: Actor) => !a ? 1 : a.kind === 'person' ? (a.age === 'kid' ? 0.78 : 1) : a.kind === 'bird' ? 0.85 : ['bear', 'lion', 'panda'].includes(a.kind) ? 0.95 : a.kind === 'mouse' ? 0.62 : 0.8;
const spots = (n: number) => n <= 1 ? [540] : n === 2 ? [310, 780] : [215, 540, 865];

const Captions: React.FC<{ words: Word[]; f: number; line?: AnimLine; name?: string; color: string }> = ({ words, f, line, name, color }) => {
  if (!line || line.cta) return null;
  const ws = words.filter((w) => w.f >= line.sf - 2 && w.f <= line.ef + 2);
  if (!ws.length || f < line.sf - 2) return null;
  const groups: Word[][] = [];
  ws.forEach((w) => { const g = groups[groups.length - 1]; if (!g || g.length >= 4 || (g.length >= 2 && /[,.!?]$/.test(g[g.length - 1].w))) groups.push([w]); else g.push(w); });
  let gi = 0; groups.forEach((g, i) => { if (g[0].f <= f) gi = i; });
  const g = groups[gi];
  const pop = spring({ frame: f - g[0].f, fps: 30, config: { damping: 12, stiffness: 220, mass: 0.6 } });
  return (
    <div style={{ position: 'absolute', left: 50, right: 50, top: 1500, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      {name ? <div style={{ fontFamily: DISPLAY, fontSize: 40, color: '#fff', background: color, border: `6px solid ${INK}`, borderRadius: 999, padding: '6px 28px 0', marginBottom: 14, letterSpacing: '0.04em' }}>{name.toUpperCase()}</div> : null}
      <div style={{ transform: `scale(${0.82 + 0.18 * pop})`, textAlign: 'center', lineHeight: 1.08 }}>
        {g.map((w, i) => { const on = w.f <= f && (i === g.length - 1 || g[i + 1].f > f);
          return <span key={i} style={{ fontFamily: ROUND, fontWeight: 700, fontSize: 92, color: on ? '#FFD23F' : '#FFFFFF', WebkitTextStroke: `14px ${INK}`, paintOrder: 'stroke fill',
            marginRight: 22, display: 'inline-block', transform: on ? 'translateY(-4px) rotate(-2deg)' : 'none' } as React.CSSProperties}>{w.w}</span>; })}
      </div>
    </div>
  );
};

const FollowCard: React.FC<{ f: number }> = ({ f }) => {
  const s = spring({ frame: f - 4, fps: 30, config: { damping: 11, stiffness: 160, mass: 0.7 } });
  const press = interpolate(f, [34, 38, 44], [1, 0.9, 1], C);
  return (
    <div style={{ position: 'absolute', left: 140, right: 140, top: 180, padding: '50px 0 64px', borderRadius: 56, background: '#1F1A2E', border: `10px solid ${INK}`,
      boxShadow: `0 16px 0 ${INK}`, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${s})` }}>
      <div style={{ fontFamily: DISPLAY, color: '#FFD23F', WebkitTextStroke: `14px ${INK}`, paintOrder: 'stroke fill', textAlign: 'center', lineHeight: 1, padding: '0 40px', fontSize: BRAND_UP.length > 14 ? 72 : 92 } as React.CSSProperties}>{BRAND_UP || 'FOLLOW FOR MORE'}</div>
      <div style={{ marginTop: 34, padding: '18px 64px 8px', borderRadius: 999, background: '#E5484D', border: `8px solid ${INK}`, fontFamily: DISPLAY, fontSize: 70, color: '#fff', transform: `scale(${press})`, boxShadow: `0 10px 0 ${INK}` }}>FOLLOW</div>
    </div>
  );
};

export const AnimEpisode: React.FC<{ lines: AnimLine[]; info: AnimInfo; words: Word[] }> = ({ lines, info, words }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const idx = Math.max(0, lines.findIndex((l) => f >= l.from && f < l.to));
  const line = lines[idx];
  const byId = Object.fromEntries(info.cast.map((a) => [a.id, a]));
  const here = (line?.who?.length ? line.who : info.cast.slice(0, 2).map((a) => a.id)).filter((id) => byId[id]).slice(0, 3);
  const xs = spots(here.length);
  const local = f - (line?.from ?? 0);
  const talkerI = here.indexOf(line?.talker ?? '');
  const close = line?.shot === 'close' && talkerI >= 0 && !line?.cta;
  const tA = talkerI >= 0 ? byId[here[talkerI]] : undefined;
  const s0 = sizeOf(tA);
  const z = (close ? 1.5 : 1) * (1 + Math.min(0.05, local * 0.0008));
  const fx = close ? xs[talkerI] : 540, fy = close ? FLOOR - 650 * s0 : 960;
  const tx = 540 - fx * z, ty = (close ? 880 : 960) - fy * z;
  const open = (id: string) => {
    if (!line || line.talker !== id || f < line.sf || f > line.ef) return 0;
    const ws = words.filter((x) => x.f >= line.sf - 1 && x.f <= line.ef);
    const cur = [...ws].reverse().find((x) => x.f <= f); const t = cur ? f - cur.f : 0;
    return Math.max(0, Math.min(1, t < 1 ? 0.15 : 0.55 + 0.45 * Math.sin(t * 1.25 + hash(cur?.w ?? '') * 0.3) * Math.cos(t * 0.55)));
  };
  const gestT = line ? spring({ frame: local, fps, config: { damping: 14, stiffness: 140, mass: 0.7 } }) : 0;
  const enter = spring({ frame: local, fps, config: { damping: 16, stiffness: 90 } });
  const prevWho = idx > 0 ? (lines[idx - 1].who || []) : [];
  const actors = here.map((id, i) => {
    const a = byId[id]; const k = hash(id) + i;
    const me = line?.talker === id;
    const act = line?.cta ? 'wave' : me || here.length === 1 ? (line?.action || 'idle') : (['hug', 'dance', 'cheer', 'jump', 'sleep'].includes(line?.action ?? '') ? line!.action : 'idle');
    const emo = line?.cta ? 'happy' : me || here.length === 1 ? (line?.emo || 'neutral') : (line?.action === 'hug' || line?.emo === 'love' ? line.emo : 'neutral');
    let x = xs[i];
    if ((act === 'walk' || act === 'run') && !prevWho.includes(id)) x = interpolate(enter, [0, 1], [x < 540 ? -300 : 1380, x]);
    if (act === 'hug' && here.length > 1) x = interpolate(gestT, [0, 1], [x, 540 + (i === 0 ? -110 : 110)]);
    const s = sizeOf(a) * (here.length > 2 ? 0.86 : 1.02);
    const lookX = me ? 0 : talkerI >= 0 ? Math.sign(xs[talkerI] - xs[i]) : 0;
    const bob = act === 'jump' && a.kind === 'person' ? -Math.abs(Math.sin(f * 0.22)) * 140 : act === 'dance' ? -Math.abs(Math.sin(f * 0.4)) * 30 : 0;
    const fly = a.kind === 'bird' ? -520 + Math.sin(f * 0.08 + k) * 40 : 0;
    const pose: Pose = { f, talking: me && f >= (line?.sf ?? 0) && f <= (line?.ef ?? 0), open: open(id), emo, action: act, lookX, gestT, k };
    const flip = a.kind !== 'person' && x > 540 ? -1 : 1;
    return <g key={id} transform={`translate(${x},${FLOOR + bob + fly}) scale(${s * flip},${s})`}>
      <ellipse cx={0} cy={0} rx={a.kind === 'person' ? 190 : 200} ry={30} fill="#000" opacity={a.kind === 'bird' ? 0 : 0.18} transform={`scale(${flip},1)`} />
      {a.kind === 'person' ? <Person a={a} {...pose} /> : a.kind === 'bird' ? <Bird a={a} {...pose} /> : <Animal a={a} {...pose} />}
    </g>;
  });
  const talker = talkerI >= 0 ? byId[here[talkerI]] : undefined;
  const fxX = talkerI >= 0 ? xs[talkerI] : 540, fxY = FLOOR - 820 * (talker ? sizeOf(talker) : 1);
  const prop = line?.prop && PROP[line.prop] ? line.prop : '';
  const propIn = spring({ frame: local - 6, fps, config: { damping: 11, stiffness: 160 } });
  const flash = close ? interpolate(local, [0, 3], [0.15, 0], C) : 0;
  const tagColor = ['#3B82F6', '#F59E0B', '#10B981', '#A855F7', '#E5484D'][Math.max(0, info.cast.findIndex((a) => a.id === line?.talker)) % 5];
  return (
    <AbsoluteFill style={{ background: '#111' }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: 'absolute', inset: 0 }}>
        <g transform={`translate(${tx},${ty}) scale(${z})`}>
          {SETS[setOf(line?.set ?? 'plain')](f)}
          {actors}
          {prop ? <g transform={`translate(${here.length === 1 ? 830 : 540},${FLOOR - 820}) scale(${propIn * 1.15})`}>{PROP[prop](f)}</g> : null}
          {line?.fx ? <Fx kind={line.fx} f={f} x={fxX} y={fxY} /> : line?.action === 'sleep' ? <Fx kind="zzz" f={f} x={fxX} y={fxY} /> : line?.action === 'cry' ? <Fx kind="tears" f={f} x={fxX} y={fxY + 100} /> : null}
        </g>
      </svg>
      <AbsoluteFill style={{ background: '#fff', opacity: flash }} />
      <Captions words={words} f={f} line={line} name={talker?.kind === 'person' || talker ? talker?.name : ''} color={tagColor} />
      {line?.cta ? <Sequence from={line.from} layout="none"><FollowCard f={f - line.from} /></Sequence> : null}
      {lines.filter((l) => l.cta).map((l, i) => (
        <React.Fragment key={`c${i}`}>
          <Sequence from={l.from + 4} durationInFrames={20} layout="none"><Audio src={staticFile('sfx/pop.wav')} volume={0.12} /></Sequence>
        </React.Fragment>
      ))}
      {lines.filter((l) => l.action === 'jump' || l.fx === 'shock').map((l, i) => (
        <Sequence key={`b${i}`} from={l.from + 2} durationInFrames={20} layout="none"><Audio src={staticFile('toon/boing.wav')} volume={0.14} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};
