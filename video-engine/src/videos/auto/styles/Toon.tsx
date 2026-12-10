// Toon — cartoon comedy: an original cast (JAY, DEE, MO, ZOE) acting the dialogue on one of three
// sets (stand-up stage, podcast studio, home). Flat bright colours, thick outlines, hard comedy cuts between a wide shot
// and close-ups on whoever talks, mouths moving on the voice, the others laughing after each punchline.
import React from 'react';
import { BRAND, BRAND_UP, brandShort } from './brand';
import { AbsoluteFill, Audio, Sequence, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

export type ToonLine = { who: string; say: string; sf: number; ef: number; from: number; to: number; emo: string; gesture: string;
  laugh: boolean; shot: 'wide' | 'close'; cta: boolean };
export type ToonInfo = { set: 'stage' | 'podcast' | 'home'; cast: string[]; laugh?: boolean };
export type ToonWord = { w: string; f: number };

const fontHandle = typeof document !== 'undefined' ? delayRender('toon fonts') : null;
if (typeof document !== 'undefined') {
  const faces = [600, 700].map((w) => new FontFace('Fredoka', `url(${staticFile(`toon/fonts/fredoka-latin-${w}-normal.woff2`)})`, { weight: String(w) }))
    .concat([new FontFace('Luckiest Guy', `url(${staticFile('toon/fonts/luckiest-guy-latin-400-normal.woff2')})`, { weight: '400' })]);
  Promise.all(faces.map((f) => f.load().then((x) => (document as any).fonts.add(x)))).catch(() => null)
    .finally(() => fontHandle !== null && continueRender(fontHandle));
}

const C = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const INK = '#1B1820';
const LW = 7; // outline width
const ROUND = 'Fredoka, "Inter", sans-serif';
const DISPLAY = '"Luckiest Guy", Fredoka, sans-serif';

// ── the cast (original designs) ──
type Look = { skin: string; skinDark: string; shirt: string; shirtDark: string; pants: string; shoes: string; hair: string;
  w: number; h: number; kid?: boolean; tag: string };
export const CAST: Record<string, Look> = {
  JAY: { skin: '#C98B5F', skinDark: '#A86E47', shirt: '#2F4C8F', shirtDark: '#223872', pants: '#2A2A33', shoes: '#F4F1EA', hair: '#1E1612', w: 1, h: 1, tag: '#3B82F6' },
  DEE: { skin: '#8E5A3C', skinDark: '#734630', shirt: '#F2B53B', shirtDark: '#D9962A', pants: '#3D2F5B', shoes: '#C2413B', hair: '#26170F', w: 0.96, h: 0.97, tag: '#F59E0B' },
  MO: { skin: '#F1C6A0', skinDark: '#DDA87F', shirt: '#3E9A6E', shirtDark: '#2F7D57', pants: '#40506B', shoes: '#2B2B2B', hair: '#5A3A28', w: 1.32, h: 1.04, tag: '#10B981' },
  ZOE: { skin: '#DFA273', skinDark: '#C4865A', shirt: '#8B5CF6', shirtDark: '#6D45D6', pants: '#2F6FD8', shoes: '#F25C7A', hair: '#3A2418', w: 0.82, h: 0.72, kid: true, tag: '#A855F7' },
};

// arm pose: [outward angle of the upper arm, bend of the forearm] for the right arm then the left (degrees; 0 = hanging)
const POSES: Record<string, [number, number, number, number]> = {
  idle: [10, 10, 10, 10], none: [10, 10, 10, 10], palms: [42, 62, 42, 62], point: [96, 6, 12, 12], shrug: [38, 112, 38, 112],
  facepalm: [150, 101, 12, 12], wave: [160, 18, 14, 10], laugh: [26, 70, 26, 70], cross: [24, 128, 24, 128],
};

const hash = (s: string) => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 9973, 7);
const rad = (d: number) => (d * Math.PI) / 180;

type CharProps = { who: string; x: number; y: number; s: number; f: number; talking: boolean; open: number; emo: string; gesture: string;
  gestT: number; laughing: boolean; lookX: number; facing?: number; podcast?: boolean; seated?: boolean };

const Arm: React.FC<{ sx: number; sy: number; side: 1 | -1; out: number; bend: number; L: Look; up: number; fore: number }> = ({ sx, sy, side, out, bend, L, up, fore }) => {
  const ex = sx + side * Math.sin(rad(out)) * up, ey = sy + Math.cos(rad(out)) * up;
  const hx = ex + side * Math.sin(rad(out + bend)) * fore, hy = ey + Math.cos(rad(out + bend)) * fore;
  const d = `M${sx},${sy} L${ex},${ey} L${hx},${hy}`;
  return (
    <g>
      <path d={d} fill="none" stroke={INK} strokeWidth={56 * L.w ** 0.3 + LW * 2} strokeLinecap="round" strokeLinejoin="round" />
      <path d={d} fill="none" stroke={L.shirt} strokeWidth={56 * L.w ** 0.3} strokeLinecap="round" strokeLinejoin="round" />
      <circle cx={hx} cy={hy} r={27} fill={L.skin} stroke={INK} strokeWidth={LW} />
    </g>
  );
};

const Hair: React.FC<{ who: string; L: Look; back?: boolean }> = ({ who, L, back }) => {
  const st = { fill: L.hair, stroke: INK, strokeWidth: LW, strokeLinejoin: 'round' as const };
  if (who === 'DEE') return back ? <g {...st}><circle cx={0} cy={-850} r={205} /><circle cx={-150} cy={-760} r={92} /><circle cx={150} cy={-760} r={92} /></g>
    : <path d="M-128,-862 C-120,-960 120,-960 128,-862 C90,-905 -90,-905 -128,-862 Z" {...st} />;
  if (who === 'ZOE') return back ? <g {...st}><circle cx={-150} cy={-905} r={68} /><circle cx={150} cy={-905} r={68} /></g>
    : <path d="M-134,-840 C-140,-985 140,-985 134,-840 C110,-900 30,-915 -10,-880 C-50,-910 -110,-900 -134,-840 Z" {...st} />;
  if (who === 'MO') return back ? null
    : <g {...st}><path d="M-120,-735 C-130,-640 -60,-590 0,-588 C60,-590 130,-640 120,-735 C100,-690 60,-672 0,-672 C-60,-672 -100,-690 -120,-735 Z" />
      <path d="M-128,-890 C-132,-930 -112,-950 -92,-955 M128,-890 C132,-930 112,-950 92,-955" fill="none" /></g>;
  // JAY: short flat-top with a sharp side part
  return back ? null : <path d="M-132,-835 L-140,-935 C-90,-985 90,-985 140,-935 L132,-835 C120,-880 60,-905 -10,-898 L-40,-930 L-60,-896 C-100,-890 -125,-870 -132,-835 Z" {...st} />;
};

export const Character: React.FC<CharProps> = ({ who, x, y, s, f, talking, open, emo, gesture, gestT, laughing, lookX, facing = 0, podcast, seated }) => {
  const L = CAST[who] ?? CAST.JAY; const k = hash(who);
  const W = L.w;
  const breathe = Math.sin((f + k) / 17) * 4;
  const shake = laughing ? Math.abs(Math.sin(f * 0.55)) * -14 : 0;
  const tilt = laughing ? -6 + Math.sin(f * 0.55) * 3 : talking ? Math.sin((f + k) / 9) * 3 + facing * 3 : facing * 2;
  // blink every ~3 s, at a different moment for each character
  const cyc = (f + k * 13) % 95; const blink = cyc < 4 ? Math.abs(cyc - 2) / 2 : 1;
  const pose = laughing ? POSES.laugh : (POSES[gesture] ?? POSES.palms);
  const idle = POSES.idle;
  const g = Math.min(1, gestT);
  const sway = talking ? Math.sin((f + k) * 0.32) * 9 : 0;
  const ang = (i: number) => idle[i] + (pose[i] - idle[i]) * g + (i % 2 === 0 ? sway * (i === 0 ? 1 : -0.7) : 0)
    + (gesture === 'wave' && i === 1 && !laughing ? Math.sin(f * 0.5) * 26 * g : 0);
  const shoulderY = -600, shoulderX = 128 * W;
  const torso = `M${-shoulderX},${shoulderY + 10} C${-shoulderX - 18},${shoulderY - 40} ${shoulderX + 18},${shoulderY - 40} ${shoulderX},${shoulderY + 10}
    L${118 * W + 14},-330 C${60 * W},-300 ${-60 * W},-300 ${-118 * W - 14},-330 Z`;
  const em = laughing ? 'laugh' : emo;
  const browY = em === 'shocked' ? -905 : em === 'annoyed' ? -878 : -888;
  const browTilt = em === 'annoyed' ? 14 : em === 'shocked' ? -10 : em === 'smug' ? -6 : em === 'deadpan' ? 2 : 0;
  const lid = em === 'deadpan' ? 0.45 : em === 'annoyed' ? 0.62 : em === 'smug' ? 0.72 : 1;
  const eyeH = 38 * blink * (em === 'shocked' ? 1.22 : 1);
  const px = Math.max(-1, Math.min(1, lookX)) * 11;
  const mouth = () => {
    if (laughing) return <path d="M-62,-752 C-56,-690 56,-690 62,-752 Z" fill="#6E1E2A" stroke={INK} strokeWidth={LW} strokeLinejoin="round" />;
    if (talking && open > 0.08) {
      const ry = 6 + 34 * open;
      return <g><ellipse cx={0} cy={-738 + ry * 0.35} rx={34 + 8 * open} ry={ry} fill="#6E1E2A" stroke={INK} strokeWidth={LW} />
        {open > 0.45 ? <ellipse cx={0} cy={-738 + ry * 0.9} rx={18} ry={ry * 0.32} fill="#E06A7A" /> : null}</g>;
    }
    if (em === 'happy' || em === 'smug') return <path d={em === 'smug' ? 'M-40,-742 C-10,-722 30,-726 48,-756' : 'M-48,-750 C-24,-712 24,-712 48,-750'} fill="none" stroke={INK} strokeWidth={LW + 1} strokeLinecap="round" />;
    if (em === 'annoyed') return <path d="M-38,-728 C-14,-742 14,-742 38,-728" fill="none" stroke={INK} strokeWidth={LW + 1} strokeLinecap="round" />;
    if (em === 'shocked') return <ellipse cx={0} cy={-730} rx={20} ry={26} fill="#6E1E2A" stroke={INK} strokeWidth={LW} />;
    return <path d="M-36,-736 L36,-736" fill="none" stroke={INK} strokeWidth={LW + 1} strokeLinecap="round" />;
  };
  const eye = (ex: number) => laughing
    ? <path d={`M${ex - 26},-812 Q${ex},-842 ${ex + 26},-812`} fill="none" stroke={INK} strokeWidth={LW + 1} strokeLinecap="round" />
    : <g>
      <ellipse cx={ex} cy={-818} rx={29} ry={Math.max(3, eyeH)} fill="#FFFFFF" stroke={INK} strokeWidth={LW - 1} />
      {blink > 0.4 ? <circle cx={ex + px} cy={-814} r={12} fill={INK} /> : null}
      {lid < 1 && blink > 0.4 ? <path d={`M${ex - 32},-${818 + eyeH} L${ex + 32},-${818 + eyeH} L${ex + 32},${-818 - eyeH + eyeH * 2 * (1 - lid)} L${ex - 32},${-818 - eyeH + eyeH * 2 * (1 - lid)} Z`}
        fill={L.skin} stroke={INK} strokeWidth={LW - 1} /> : null}
    </g>;
  const legs = !seated;
  return (
    <g transform={`translate(${x},${y + breathe * 0.4 + shake * 0.5}) scale(${s * (L.kid ? 0.78 : 1)})`}>
      {legs ? <g>
        <rect x={-92 * W} y={-340} width={72 * W} height={330} rx={30} fill={L.pants} stroke={INK} strokeWidth={LW} />
        <rect x={20 * W} y={-340} width={72 * W} height={330} rx={30} fill={L.pants} stroke={INK} strokeWidth={LW} />
        <ellipse cx={-62 * W} cy={-8} rx={64} ry={30} fill={L.shoes} stroke={INK} strokeWidth={LW} />
        <ellipse cx={62 * W} cy={-8} rx={64} ry={30} fill={L.shoes} stroke={INK} strokeWidth={LW} />
      </g> : null}
      <g transform={`translate(0,${breathe})`}>
        <path d={torso} fill={L.shirt} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
        <path d={`M${shoulderX - 30},${shoulderY} L${118 * W},-332 C${80 * W},-312 ${40 * W},-306 ${20 * W},-304 Z`} fill={L.shirtDark} opacity={0.55} />
        {who === 'JAY' ? <path d="M-58,-640 L0,-520 L58,-640 L30,-650 L0,-600 L-30,-650 Z" fill="#F4F1EA" stroke={INK} strokeWidth={LW - 2} strokeLinejoin="round" /> : null}
        {who === 'MO' ? <path d="M-70,-470 L70,-470 L60,-400 L-60,-400 Z" fill={L.shirtDark} stroke={INK} strokeWidth={LW - 2} strokeLinejoin="round" /> : null}
        <Arm sx={-shoulderX + 16} sy={shoulderY + 8} side={-1} out={ang(2)} bend={ang(3) - 0} L={L} up={150} fore={140} />
        <Arm sx={shoulderX - 16} sy={shoulderY + 8} side={1} out={ang(0)} bend={ang(1)} L={L} up={150} fore={140} />
        <g transform={`translate(0,-640) rotate(${tilt}) translate(0,640)`}>
          <Hair who={who} L={L} back />
          <rect x={-34} y={-680} width={68} height={70} fill={L.skinDark} stroke={INK} strokeWidth={LW} />
          <circle cx={-136 * Math.max(1, W * 0.9)} cy={-800} r={32} fill={L.skin} stroke={INK} strokeWidth={LW} />
          <circle cx={136 * Math.max(1, W * 0.9)} cy={-800} r={32} fill={L.skin} stroke={INK} strokeWidth={LW} />
          {who === 'DEE' ? <><circle cx={-142} cy={-748} r={18} fill="none" stroke="#E8B53A" strokeWidth={7} /><circle cx={142} cy={-748} r={18} fill="none" stroke="#E8B53A" strokeWidth={7} /></> : null}
          <ellipse cx={0} cy={-800} rx={132 * Math.max(1, W * 0.9)} ry={150} fill={L.skin} stroke={INK} strokeWidth={LW} />
          <ellipse cx={-80} cy={-760} rx={24} ry={13} fill="#E8846F" opacity={0.35} />
          <ellipse cx={80} cy={-760} rx={24} ry={13} fill="#E8846F" opacity={0.35} />
          <Hair who={who} L={L} />
          {eye(-48)}{eye(48)}
          {!laughing ? <>
            <path d={`M-78,${browY + browTilt} L-20,${browY - browTilt}`} stroke={L.hair} strokeWidth={13} strokeLinecap="round" />
            <path d={`M20,${browY - browTilt} L78,${browY + browTilt}`} stroke={L.hair} strokeWidth={13} strokeLinecap="round" />
          </> : <>
            <path d="M-78,-878 L-22,-890" stroke={L.hair} strokeWidth={13} strokeLinecap="round" />
            <path d="M22,-890 L78,-878" stroke={L.hair} strokeWidth={13} strokeLinecap="round" />
          </>}
          <path d="M-6,-806 C-22,-780 -14,-768 8,-770" fill="none" stroke={L.skinDark} strokeWidth={LW} strokeLinecap="round" />
          {mouth()}
          {who === 'MO' ? <g fill="none" stroke={INK} strokeWidth={6}><circle cx={-48} cy={-818} r={44} /><circle cx={48} cy={-818} r={44} /><path d="M-4,-820 L4,-820" /></g> : null}
          {podcast ? <g>
            <path d={`M${-150 * Math.max(1, W * 0.9)},-800 C-150,-1010 150,-1010 ${150 * Math.max(1, W * 0.9)},-800`} fill="none" stroke={INK} strokeWidth={26} />
            <path d={`M${-150 * Math.max(1, W * 0.9)},-800 C-150,-1010 150,-1010 ${150 * Math.max(1, W * 0.9)},-800`} fill="none" stroke="#3A3A44" strokeWidth={14} />
            <rect x={-150 * Math.max(1, W * 0.9) - 30} y={-850} width={52} height={100} rx={22} fill="#3A3A44" stroke={INK} strokeWidth={LW} />
            <rect x={150 * Math.max(1, W * 0.9) - 22} y={-850} width={52} height={100} rx={22} fill="#3A3A44" stroke={INK} strokeWidth={LW} />
          </g> : null}
        </g>
      </g>
    </g>
  );
};

// ── sets ──
type Spot = { who: string; x: number; y: number; s: number };
export const spotsFor = (set: ToonInfo['set'], cast: string[]): Spot[] => {
  if (set === 'stage') return cast.slice(0, 2).map((w, i) => ({ who: w, x: cast.length > 1 ? (i ? 760 : 380) : 460, y: 1720, s: cast.length > 1 ? 1.0 : 1.18 }));
  if (set === 'podcast') {
    const two = cast.slice(0, 3);
    const xs = two.length === 1 ? [540] : two.length === 2 ? [290, 790] : [230, 540, 850];
    return two.map((w, i) => ({ who: w, x: xs[i], y: 1700, s: two.length > 2 ? 0.86 : 1.05 }));
  }
  const n = Math.min(3, cast.length);
  const xs = n === 1 ? [540] : n === 2 ? [320, 760] : [215, 540, 865];
  return cast.slice(0, 3).map((w, i) => ({ who: w, x: xs[i], y: 1700, s: n > 2 ? 0.86 : 1.05 }));
};

const Stage: React.FC<{ f: number }> = ({ f }) => (
  <g>
    <defs>
      <pattern id="brick" width="120" height="60" patternUnits="userSpaceOnUse">
        <rect width="120" height="60" fill="#8A3328" />
        <path d="M0,0 H120 M0,30 H120 M60,0 V30 M0,30 V60 M120,30 V60" stroke="#5E2019" strokeWidth="5" />
      </pattern>
      <radialGradient id="spot" cx="50%" cy="45%" r="55%"><stop offset="0%" stopColor="#FFE7B0" stopOpacity="0.55" /><stop offset="100%" stopColor="#FFE7B0" stopOpacity="0" /></radialGradient>
      <radialGradient id="vig" cx="50%" cy="45%" r="75%"><stop offset="55%" stopColor="#000" stopOpacity="0" /><stop offset="100%" stopColor="#000" stopOpacity="0.65" /></radialGradient>
    </defs>
    <rect x={-300} y={-200} width={1680} height={1800} fill="url(#brick)" />
    <ellipse cx={540} cy={900} rx={520} ry={700} fill="url(#spot)" />
    {/* sign with bulbs */}
    <g transform="translate(540,330)">
      <rect x={-330} y={-110} width={660} height={220} rx={34} fill="#1F1A2E" stroke={INK} strokeWidth={10} />
      {Array.from({ length: 16 }).map((_, i) => { const t = i / 16; const on = Math.floor(f / 6 + i) % 3 !== 0;
        const pt = t < 0.5 ? [-300 + t * 2 * 600, -88] : [300 - (t - 0.5) * 2 * 600, 88];
        return <circle key={i} cx={pt[0]} cy={pt[1]} r={11} fill={on ? '#FFD45C' : '#7A6326'} />; })}
      <text x={0} y={-6} textAnchor="middle" fontFamily={DISPLAY} fontSize={78} fill="#FFD23F" stroke={INK} strokeWidth={6} paintOrder="stroke">COMEDY</text>
      <text x={0} y={62} textAnchor="middle" fontFamily={DISPLAY} fontSize={46} fill="#FF6B5A" stroke={INK} strokeWidth={5} paintOrder="stroke">{brandShort(8) ? 'NIGHT · ' + brandShort(8) : 'COMEDY NIGHT'}</text>
    </g>
    <rect x={-300} y={1500} width={1680} height={500} fill="#6B4429" />
    {Array.from({ length: 9 }).map((_, i) => <path key={i} d={`M${-300 + i * 220},1500 L${-420 + i * 260},2000`} stroke="#563520" strokeWidth={6} />)}
    <rect x={-300} y={1496} width={1680} height={16} fill="#4A2D1A" />
    <ellipse cx={540} cy={1580} rx={420} ry={70} fill="#FFE7B0" opacity={0.22} />
    {/* stool */}
    <g transform="translate(830,1600)"><rect x={-70} y={-260} width={140} height={34} rx={14} fill="#B4442F" stroke={INK} strokeWidth={LW} />
      <path d="M-50,-226 L-70,0 M50,-226 L70,0 M-60,-110 L60,-110" stroke={INK} strokeWidth={14} /></g>
  </g>
);

const MicStand: React.FC<{ x: number; mouthY: number }> = ({ x, mouthY }) => (
  <g>
    <path d={`M${x},1560 L${x},${mouthY + 120} L${x - 50},${mouthY + 40}`} fill="none" stroke={INK} strokeWidth={20} strokeLinecap="round" />
    <path d={`M${x},1560 L${x},${mouthY + 120} L${x - 50},${mouthY + 40}`} fill="none" stroke="#6E7280" strokeWidth={10} strokeLinecap="round" />
    <ellipse cx={x} cy={1566} rx={70} ry={16} fill="#2A2A30" stroke={INK} strokeWidth={LW} />
    <g transform={`translate(${x - 62},${mouthY + 22}) rotate(-38)`}><rect x={-18} y={-50} width={36} height={86} rx={16} fill="#2E2E36" stroke={INK} strokeWidth={LW} />
      <ellipse cx={0} cy={-50} rx={24} ry={28} fill="#9CA3AF" stroke={INK} strokeWidth={LW} /></g>
  </g>
);

const Crowd: React.FC<{ f: number; laugh: number }> = ({ f, laugh }) => (
  <g>
    {Array.from({ length: 9 }).map((_, i) => {
      const x = -40 + i * 145, y = 1900 + (i % 2) * 40, b = laugh * Math.abs(Math.sin(f * 0.5 + i)) * -22;
      return <g key={i} transform={`translate(${x},${y + b})`}>
        <ellipse cx={0} cy={0} rx={120} ry={120} fill="#140C10" />
        <ellipse cx={0} cy={-150} rx={62} ry={72} fill="#140C10" />
        <path d="M-50,-190 C-30,-215 30,-215 50,-190" stroke="#3A2A2E" strokeWidth={6} fill="none" />
      </g>;
    })}
  </g>
);

const Podcast: React.FC<{ f: number }> = ({ f }) => (
  <g>
    <rect x={-300} y={-200} width={1680} height={1800} fill="#2C3150" />
    {Array.from({ length: 6 }).map((_, r) => Array.from({ length: 9 }).map((_, c) => (
      <g key={`${r}-${c}`} transform={`translate(${-120 + c * 170},${420 + r * 150})`}>
        <rect x={0} y={0} width={150} height={130} rx={10} fill="#262A45" />
        <path d="M0,0 L75,65 L150,0 M0,130 L75,65 L150,130" stroke="#22263F" strokeWidth={6} fill="none" />
      </g>)))}
    <g transform="translate(540,250)">
      <rect x={-200} y={-70} width={400} height={140} rx={30} fill={Math.floor(f / 30) % 2 ? '#E5484D' : '#D93A40'} stroke={INK} strokeWidth={10} />
      <text x={0} y={26} textAnchor="middle" fontFamily={DISPLAY} fontSize={72} fill="#FFF4E8">ON AIR</text>
    </g>
    <g transform="translate(160,330)"><path d="M-40,120 L40,120 L30,200 L-30,200 Z" fill="#C2703D" stroke={INK} strokeWidth={LW} />
      {[-40, 0, 40, -20, 20].map((a, i) => <ellipse key={i} cx={Math.sin(rad(a)) * 60} cy={110 - Math.cos(rad(a)) * 70} rx={22} ry={52} transform={`rotate(${a} ${Math.sin(rad(a)) * 60} ${110 - Math.cos(rad(a)) * 70})`} fill="#3FA06A" stroke={INK} strokeWidth={5} />)}</g>
    <g transform="translate(920,360)"><circle cx={0} cy={0} r={86} fill="#FFD23F" stroke={INK} strokeWidth={8} />
      <text x={0} y={22} textAnchor="middle" fontFamily={DISPLAY} fontSize={64} fill={INK}>{brandShort(6) || 'LIVE'}</text></g>
  </g>
);

const DESK = 1350;
const Desk: React.FC = () => (
  <g>
    <rect x={-60} y={DESK} width={1200} height={60} rx={16} fill="#A06A40" stroke={INK} strokeWidth={LW} />
    <rect x={-20} y={DESK + 56} width={1120} height={700} fill="#6E4527" stroke={INK} strokeWidth={LW} />
    <g transform="translate(540,1835)"><rect x={-260} y={-80} width={520} height={160} rx={30} fill="#FFD23F" stroke={INK} strokeWidth={8} />
      <text x={0} y={22} textAnchor="middle" fontFamily={DISPLAY} fontSize={62} fill={INK}>{brandShort(8) ? 'THE ' + brandShort(8) + ' PODCAST' : 'THE PODCAST'}</text></g>
    <g transform={`translate(540,${DESK})`}><rect x={-34} y={-78} width={68} height={78} rx={10} fill="#F4F1EA" stroke={INK} strokeWidth={LW} />
      <path d="M34,-60 C70,-60 70,-20 34,-20" fill="none" stroke={INK} strokeWidth={LW} /></g>
  </g>
);

const PodMic: React.FC<{ x: number; mouthY: number; side: 1 | -1 }> = ({ x, mouthY, side }) => {
  const mx = x + side * 185, my = mouthY + 80;
  return (
    <g>
      <path d={`M${x + side * 280},${DESK} L${x + side * 250},${my + 140} L${mx},${my}`} fill="none" stroke={INK} strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" />
      <path d={`M${x + side * 280},${DESK} L${x + side * 250},${my + 140} L${mx},${my}`} fill="none" stroke="#596070" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
      <rect x={mx - 26} y={my - 60} width={52} height={104} rx={24} fill="#2E2E36" stroke={INK} strokeWidth={LW} transform={`rotate(${side * 20} ${mx} ${my})`} />
    </g>
  );
};

const Home: React.FC = () => (
  <g>
    <rect x={-300} y={-200} width={1680} height={1300} fill="#F4DFB8" />
    {Array.from({ length: 14 }).map((_, i) => <rect key={i} x={-300 + i * 130} y={-200} width={60} height={1300} fill="#EED4A6" opacity={0.6} />)}
    <rect x={-300} y={1080} width={1680} height={30} fill="#C9A26B" stroke={INK} strokeWidth={LW} />
    <rect x={-300} y={1110} width={1680} height={900} fill="#B27645" />
    {Array.from({ length: 8 }).map((_, i) => <path key={i} d={`M-300,${1180 + i * 110} H1380`} stroke="#9C6539" strokeWidth={6} />)}
    {/* window */}
    <g transform="translate(150,520)"><rect x={-150} y={-230} width={300} height={380} rx={10} fill="#8FD3F4" stroke={INK} strokeWidth={10} />
      <circle cx={70} cy={-140} r={40} fill="#FFE27A" /><path d="M-150,-40 H150 M0,-230 V150" stroke={INK} strokeWidth={8} />
      <path d="M-175,-250 C-120,-100 -150,80 -190,170 L-210,-250 Z" fill="#E85D5D" stroke={INK} strokeWidth={LW} />
      <path d="M175,-250 C120,-100 150,80 190,170 L210,-250 Z" fill="#E85D5D" stroke={INK} strokeWidth={LW} /></g>
    {/* frames */}
    <g transform="translate(560,430)"><rect x={-110} y={-80} width={220} height={160} rx={8} fill="#FFF8EA" stroke={INK} strokeWidth={9} />
      <path d="M-80,50 L-20,-20 L20,20 L50,-10 L80,50 Z" fill="#6BBF7A" stroke={INK} strokeWidth={5} /></g>
    <g transform="translate(860,470)"><rect x={-80} y={-100} width={160} height={200} rx={8} fill="#FFF8EA" stroke={INK} strokeWidth={9} />
      <circle cx={0} cy={-10} r={40} fill="#F2B53B" stroke={INK} strokeWidth={5} /></g>
    {/* couch */}
    <g transform="translate(540,1180)">
      <rect x={-470} y={-330} width={940} height={260} rx={70} fill="#4F7CAC" stroke={INK} strokeWidth={LW} />
      <rect x={-500} y={-150} width={1000} height={170} rx={50} fill="#5B8BC0" stroke={INK} strokeWidth={LW} />
      <rect x={-540} y={-250} width={120} height={280} rx={50} fill="#4F7CAC" stroke={INK} strokeWidth={LW} />
      <rect x={420} y={-250} width={120} height={280} rx={50} fill="#4F7CAC" stroke={INK} strokeWidth={LW} />
      <rect x={-300} y={-260} width={170} height={130} rx={40} fill="#F2B53B" stroke={INK} strokeWidth={LW} transform="rotate(-10 -215 -195)" />
    </g>
    {/* lamp */}
    <g transform="translate(990,1090)"><path d="M0,0 V-420" stroke={INK} strokeWidth={14} />
      <path d="M-80,-420 L80,-420 L50,-560 L-50,-560 Z" fill="#FFE7A3" stroke={INK} strokeWidth={LW} />
      <ellipse cx={0} cy={0} rx={60} ry={16} fill="#3A3A44" stroke={INK} strokeWidth={LW} /></g>
    <ellipse cx={540} cy={1640} rx={520} ry={150} fill="#D9534F" opacity={0.85} stroke={INK} strokeWidth={LW} />
    <ellipse cx={540} cy={1640} rx={430} ry={110} fill="none" stroke="#F2B53B" strokeWidth={10} />
  </g>
);

// ── captions: 3-4 words at a time, the word being said in yellow ──
const Captions: React.FC<{ words: ToonWord[]; f: number; line?: ToonLine }> = ({ words, f, line }) => {
  if (!line || line.cta) return null;
  const ws = words.filter((w) => w.f >= line.sf - 2 && w.f <= line.ef + 2);
  if (!ws.length || f < line.sf - 2) return null;
  const groups: ToonWord[][] = [];
  ws.forEach((w, i) => { const g = groups[groups.length - 1]; if (!g || g.length >= 4 || (g.length >= 2 && /[,.!?]$/.test(g[g.length - 1].w))) groups.push([w]); else g.push(w); });
  let gi = 0; groups.forEach((g, i) => { if (g[0].f <= f) gi = i; });
  const g = groups[gi]; const L = CAST[line.who] ?? CAST.JAY;
  const pop = spring({ frame: f - g[0].f, fps: 30, config: { damping: 12, stiffness: 220, mass: 0.6 } });
  return (
    <div style={{ position: 'absolute', left: 50, right: 50, top: 1440, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ fontFamily: DISPLAY, fontSize: 40, color: '#fff', background: L.tag, border: `6px solid ${INK}`, borderRadius: 999, padding: '6px 28px 0', marginBottom: 14, letterSpacing: '0.04em' }}>{line.who}</div>
      <div style={{ transform: `scale(${0.82 + 0.18 * pop})`, textAlign: 'center', lineHeight: 1.08 }}>
        {g.map((w, i) => {
          const on = w.f <= f && (i === g.length - 1 || g[i + 1].f > f);
          return <span key={i} style={{ fontFamily: ROUND, fontWeight: 700, fontSize: 96, color: on ? '#FFD23F' : '#FFFFFF', WebkitTextStroke: `14px ${INK}`,
            paintOrder: 'stroke fill', marginRight: 22, display: 'inline-block', transform: on ? 'translateY(-4px) rotate(-2deg)' : 'none' } as React.CSSProperties}>{w.w}</span>;
        })}
      </div>
    </div>
  );
};

const Bug: React.FC = () => !BRAND ? null : (
  <div style={{ position: 'absolute', left: 54, top: 96, display: 'flex', alignItems: 'center', gap: 14 }}>
    <div style={{ width: 86, height: 86, borderRadius: 26, background: '#FFD23F', border: `6px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
      fontFamily: DISPLAY, fontSize: 40, color: INK, paddingTop: 8 }}>{brandShort(6)}</div>
    <div style={{ fontFamily: DISPLAY, fontSize: 34, color: '#fff', WebkitTextStroke: `8px ${INK}`, paintOrder: 'stroke fill', lineHeight: 1, paddingTop: 6, maxWidth: 520 } as React.CSSProperties}>{BRAND_UP}</div>
  </div>
);

const FollowCard: React.FC<{ f: number }> = ({ f }) => {
  const s = spring({ frame: f - 4, fps: 30, config: { damping: 11, stiffness: 160, mass: 0.7 } });
  const press = interpolate(f, [34, 38, 44], [1, 0.9, 1], C);
  const cx = interpolate(f, [16, 32], [640, 450], C), cy = interpolate(f, [16, 32], [560, 330], C);  // inside the card
  return (
    <div style={{ position: 'absolute', left: 140, right: 140, top: 150, padding: '50px 0 64px', borderRadius: 56, background: '#1F1A2E', border: `10px solid ${INK}`,
      boxShadow: `0 16px 0 ${INK}`, display: 'flex', flexDirection: 'column', alignItems: 'center', transform: `scale(${s})` }}>
      <div style={{ fontFamily: DISPLAY, color: '#FFD23F', WebkitTextStroke: `14px ${INK}`, paintOrder: 'stroke fill', textAlign: 'center', lineHeight: 1, padding: '0 40px', fontSize: BRAND_UP.length > 14 ? 72 : 92 } as React.CSSProperties}>{BRAND_UP || 'FOLLOW FOR MORE'}</div>
      <div style={{ marginTop: 34, padding: '18px 64px 8px', borderRadius: 999, background: '#E5484D', border: `8px solid ${INK}`, fontFamily: DISPLAY, fontSize: 70, color: '#fff',
        transform: `scale(${press})`, boxShadow: `0 10px 0 ${INK}` }}>FOLLOW</div>
      <svg width={70} height={84} viewBox="0 0 24 28" style={{ position: 'absolute', left: cx, top: cy, opacity: interpolate(f, [14, 18], [0, 1], C) }}>
        <path d="M3 2 L3 22 L8 17 L11.5 25 L15 23.5 L11.5 16 L18 16 Z" fill="#fff" stroke={INK} strokeWidth={2} strokeLinejoin="round" />
      </svg>
    </div>
  );
};

// ── the episode ──
export const ToonEpisode: React.FC<{ lines: ToonLine[]; info: ToonInfo; words: ToonWord[] }> = ({ lines, info, words }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const cast = info.cast.length ? info.cast : ['JAY'];
  const spots = spotsFor(info.set, cast);
  const idx = Math.max(0, lines.findIndex((l) => f >= l.from && f < l.to));
  const line = lines[idx];
  const spotOf = (w: string) => spots.find((s) => s.who === w) ?? spots[0];
  // who laughs now: everyone but the speaker, after a punchline, until the next line starts
  const lastLaugh = [...lines].reverse().find((l) => l.laugh && f >= l.ef && f < l.to + 4);
  const laughAmt = lastLaugh ? interpolate(f, [lastLaugh.ef, lastLaugh.ef + 5, Math.max(lastLaugh.ef + 6, lastLaugh.to - 4), Math.max(lastLaugh.ef + 7, lastLaugh.to + 4)], [0, 1, 1, 0], C) : 0;
  // camera: hard cuts per line; close-ups frame the speaker's head; a slow push inside each shot; a punch-in on punchlines
  const sp = spotOf(line?.who ?? cast[0]);
  const headY = sp.y - 800 * sp.s * ((CAST[sp.who]?.kid) ? 0.78 : 1);
  const local = f - (line?.from ?? 0);
  const push = 1 + Math.min(0.05, local * 0.0009);
  const react = !!line?.laugh && f >= line.ef + 3 && info.set !== 'stage';  // after a punchline: cut wide to see the others laugh
  const punch = line?.laugh && !react ? interpolate(f, [line.ef - 4, line.ef + 3], [0, 0.07], C) : 0;
  const close = line?.shot === 'close' && !line?.cta && !react;
  const z = (close ? 1.85 : 1) * push + punch;
  const fx = close ? sp.x : 540, fy = close ? headY + 70 : 960;
  const tx = 540 - fx * z, ty = (close ? 860 : 960) - fy * z;
  const tlk = (w: string) => !!line && line.who === w && f >= line.sf && f <= line.ef;
  const open = (w: string) => {
    if (!tlk(w)) return 0;
    const ws = words.filter((x) => x.f >= line.sf - 1 && x.f <= line.ef);
    const cur = [...ws].reverse().find((x) => x.f <= f);
    const t = cur ? f - cur.f : 0;
    const v = 0.55 + 0.45 * Math.sin(t * 1.25 + hash(cur?.w ?? '') * 0.3) * Math.cos(t * 0.55);
    return Math.max(0, Math.min(1, t < 1 ? 0.15 : v));
  };
  const gestT = line ? spring({ frame: f - line.from, fps, config: { damping: 14, stiffness: 140, mass: 0.7 } }) : 0;
  const mouthY = (s: Spot) => s.y - 738 * s.s * ((CAST[s.who]?.kid) ? 0.78 : 1);
  const chars = spots.map((s) => {
    const speaking = line?.who === s.who;
    const laughing = laughAmt > 0.3 && lastLaugh?.who !== s.who;
    const lookX = speaking ? (cast.length > 1 ? 0.2 : 0) : Math.sign(sp.x - s.x) || 0;
    const facing = speaking && cast.length > 1 ? Math.sign(540 - s.x) : 0;
    const prevLine = lines.slice(0, idx + 1).reverse().find((l) => l.who === s.who);
    return <Character key={s.who} who={s.who} x={s.x} y={s.y} s={s.s} f={f} talking={tlk(s.who)} open={open(s.who)}
      emo={line?.cta ? 'happy' : speaking && react ? 'smug' : speaking ? line.emo : (prevLine?.emo === 'annoyed' ? 'annoyed' : info.set === 'home' ? 'neutral' : 'smug')}
      gesture={line?.cta ? 'wave' : speaking ? line.gesture : 'idle'} gestT={speaking || line?.cta ? gestT : 1} laughing={laughing} lookX={lookX} facing={facing}
      podcast={info.set === 'podcast'} seated={info.set === 'podcast'} />;
  });
  const flash = close ? interpolate(local, [0, 3], [0.18, 0], C) : 0;
  return (
    <AbsoluteFill style={{ background: '#111' }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ position: 'absolute', inset: 0 }}>
        <g transform={`translate(${tx},${ty}) scale(${z})`}>
          {info.set === 'stage' ? <Stage f={f} /> : info.set === 'podcast' ? <Podcast f={f} /> : <Home />}
          {chars}
          {info.set === 'stage' && spots.length === 1 ? <MicStand x={spots[0].x + 175} mouthY={mouthY(spots[0])} /> : null}
          {info.set === 'podcast' ? <>{spots.map((s, i) => <PodMic key={s.who} x={s.x} mouthY={mouthY(s)} side={s.x < 540 ? 1 : -1} />)}<Desk /></> : null}
          {info.set === 'stage' ? <Crowd f={f} laugh={laughAmt} /> : null}
        </g>
        {info.set === 'stage' ? <rect width={1080} height={1920} fill="url(#vig)" /> : null}
      </svg>
      <AbsoluteFill style={{ background: '#fff', opacity: flash }} />
      {!line?.cta ? <Bug /> : null}
      <Captions words={words} f={f} line={line} />
      {line?.cta ? <Sequence from={line.from} layout="none"><FollowCard f={f - line.from} /></Sequence> : null}
      {/* sound: a rimshot after stand-up punchlines, a laugh track when public/toon/laugh.wav exists, a pop on the Follow card */}
      {lines.filter((l) => l.laugh).map((l, i) => (
        <React.Fragment key={i}>
          {info.set === 'stage' ? <Sequence from={l.ef + 2} durationInFrames={60} layout="none"><Audio src={staticFile('toon/rimshot.wav')} volume={0.32} /></Sequence>
            : <Sequence from={l.ef + 1} durationInFrames={20} layout="none"><Audio src={staticFile('toon/boing.wav')} volume={0.16} /></Sequence>}
          {info.laugh ? <Sequence from={l.ef} durationInFrames={Math.max(20, l.to - l.ef + 10)} layout="none"><Audio src={staticFile('toon/laugh.wav')} volume={0.45} /></Sequence> : null}
        </React.Fragment>
      ))}
      {lines.filter((l) => l.cta).map((l, i) => (
        <React.Fragment key={`c${i}`}>
          <Sequence from={l.from + 4} durationInFrames={20} layout="none"><Audio src={staticFile('sfx/pop.wav')} volume={0.12} /></Sequence>
          <Sequence from={l.from + 34} durationInFrames={20} layout="none"><Audio src={staticFile('sfx/click.wav')} volume={0.12} /></Sequence>
        </React.Fragment>
      ))}
    </AbsoluteFill>
  );
};
