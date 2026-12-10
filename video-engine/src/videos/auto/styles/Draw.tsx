// Drawn scenes for the Matte style: instead of a generic icon, each sentence gets a small animated drawing of what it
// MEANS — a bus driving a route, one figure standing up from a crowd, a newspaper headline being stamped, a name
// being erased, a spark lighting up a movement, two people side by side, a timeline, a rising line.
import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { M, Plate, Pill } from '../../../shared/matte';
import { FONT, SPRING_GLASS } from '../../../shared/theme';

const INK = M.ink, SOFT = '#9aa0a8', FILL = '#eceef0', FILL2 = '#d3d4d8';
const ease = Easing.bezier(0.42, 0, 0.58, 1);
const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' } as const;
const lerp = (f: number, a: number, b: number, from = 0, to = 1, e = ease) => interpolate(f, [a, b], [from, to], { ...clamp, easing: e });
const useSpring = (at: number) => { const f = useCurrentFrame(); const { fps } = useVideoConfig(); return spring({ frame: f - at, fps, config: SPRING_GLASS }); };

// ───────────── the prop library (200×200 drawings, ink outline + matte fills + one accent) ─────────────
type PropFn = (t: number, k: number, A: string) => React.ReactNode;
const sw = { stroke: INK, strokeWidth: 6, strokeLinejoin: 'round' as const, strokeLinecap: 'round' as const };
const wheel = (cx: number, cy: number, t: number) => (
  <g transform={`rotate(${t * 14} ${cx} ${cy})`}><circle cx={cx} cy={cy} r={15} fill={INK} /><circle cx={cx} cy={cy} r={6} fill={FILL} />
    <line x1={cx - 13} y1={cy} x2={cx + 13} y2={cy} stroke={FILL} strokeWidth={3} /></g>
);
const smoke = (x: number, y: number, t: number) => [0, 1, 2].map((i) => {
  const p = ((t + i * 12) % 36) / 36;
  return <circle key={i} cx={x + p * 10} cy={y - p * 40} r={6 + p * 10} fill={SOFT} opacity={(1 - p) * 0.6} />;
});

export const PROPS: Record<string, PropFn> = {
  bus: (t, _k, A) => <g transform={`translate(0 ${Math.sin(t / 3) * 1.5})`}>
    <rect x={18} y={58} width={164} height={88} rx={16} fill={FILL} {...sw} />
    <rect x={18} y={118} width={164} height={10} fill={A} />
    {[0, 1, 2, 3].map((i) => <rect key={i} x={30 + i * 36} y={70} width={28} height={30} rx={5} fill={FILL2} {...sw} strokeWidth={4} />)}
    <rect x={160} y={98} width={12} height={20} rx={3} fill={INK} />{wheel(55, 148, t)}{wheel(148, 148, t)}</g>,
  car: (t, _k, A) => <g transform={`translate(0 ${Math.sin(t / 3) * 1.2})`}>
    <path d="M30 128 L40 98 Q48 82 66 82 L130 82 Q146 82 156 98 L172 128 Z" fill={A} {...sw} />
    <rect x={20} y={118} width={160} height={26} rx={10} fill={FILL} {...sw} />
    <path d="M58 100 L68 90 L96 90 L96 108 L54 108 Z M104 90 L128 90 L144 108 L104 108 Z" fill={FILL2} stroke={INK} strokeWidth={4} />
    {wheel(58, 148, t)}{wheel(142, 148, t)}</g>,
  train: (t, _k, A) => <g>
    <rect x={30} y={50} width={140} height={96} rx={14} fill={FILL} {...sw} /><rect x={30} y={112} width={140} height={10} fill={A} />
    <rect x={44} y={64} width={44} height={34} rx={6} fill={FILL2} stroke={INK} strokeWidth={4} /><rect x={112} y={64} width={44} height={34} rx={6} fill={FILL2} stroke={INK} strokeWidth={4} />
    {smoke(70, 46, t)}{wheel(66, 150, t)}{wheel(134, 150, t)}<line x1={10} y1={170} x2={190} y2={170} {...sw} /></g>,
  ship: (t, _k, A) => <g transform={`rotate(${Math.sin(t / 8) * 4} 100 130) translate(0 ${Math.sin(t / 6) * 3})`}>
    <path d="M30 120 L170 120 L150 156 L50 156 Z" fill={FILL} {...sw} /><rect x={70} y={86} width={60} height={34} rx={4} fill={FILL2} {...sw} />
    <rect x={88} y={56} width={14} height={30} fill={A} {...sw} strokeWidth={4} />{smoke(95, 50, t)}
    <path d={`M10 ${168 + Math.sin(t / 5) * 3} q 22 -10 45 0 t 45 0 t 45 0 t 45 0`} fill="none" stroke={A} strokeWidth={5} /></g>,
  plane: (t, _k, A) => <g transform={`translate(${Math.sin(t / 10) * 4} ${Math.cos(t / 9) * 4}) rotate(-12 100 100)`}>
    <path d="M20 104 L150 92 Q182 92 182 100 Q182 108 150 108 L20 104 Z" fill={FILL} {...sw} />
    <path d="M90 98 L60 50 L80 50 L120 96 Z M90 106 L60 154 L80 154 L120 106 Z" fill={A} {...sw} strokeWidth={5} />
    <path d="M28 102 L18 76 L32 76 L46 100 Z" fill={FILL2} {...sw} strokeWidth={5} /></g>,
  newspaper: (t, _k, A) => { const o = lerp(t, 2, 14); return <g transform={`translate(100 100) scale(${0.4 + 0.6 * o} 1) translate(-100 -100)`}>
    <rect x={28} y={30} width={144} height={144} rx={8} fill={FILL} {...sw} /><rect x={42} y={44} width={116} height={20} fill={INK} />
    <rect x={42} y={74} width={54} height={44} fill={A} opacity={0.85} />
    {[0, 1, 2, 3].map((i) => <rect key={i} x={104} y={76 + i * 12} width={54} height={6} rx={3} fill={SOFT} />)}
    {[0, 1, 2].map((i) => <rect key={'b' + i} x={42} y={130 + i * 12} width={116} height={6} rx={3} fill={SOFT} />)}</g>; },
  mic: (t, k, A) => <g>
    {[0, 1, 2].map((i) => { const p = ((t + i * 10) % 30) / 30; return <circle key={i} cx={100} cy={80} r={44 + p * 46} fill="none" stroke={A} strokeWidth={4} opacity={(1 - p) * 0.6} />; })}
    <rect x={76} y={34} width={48} height={84} rx={24} fill={FILL} {...sw} />{[0, 1, 2].map((i) => <line key={i} x1={84} y1={56 + i * 14} x2={116} y2={56 + i * 14} stroke={SOFT} strokeWidth={4} />)}
    <path d="M62 96 Q62 140 100 140 Q138 140 138 96" fill="none" {...sw} /><line x1={100} y1={140} x2={100} y2={168} {...sw} /><line x1={74} y1={170} x2={126} y2={170} {...sw} /></g>,
  megaphone: (t, _k, A) => <g transform={`rotate(${Math.sin(t / 2) * 2} 100 100)`}>
    <path d="M40 84 L120 50 L120 150 L40 116 Z" fill={FILL} {...sw} /><rect x={22} y={82} width={22} height={36} rx={4} fill={A} {...sw} />
    <path d="M70 120 L78 156 L96 156 L90 128" fill={FILL2} {...sw} />
    {[0, 1, 2].map((i) => <path key={i} d={`M${138 + i * 14} ${80 - i * 8} Q${150 + i * 16} 100 ${138 + i * 14} ${120 + i * 8}`} fill="none" stroke={A} strokeWidth={5} opacity={0.4 + 0.6 * ((Math.floor(t / 5) + i) % 3 === 0 ? 1 : 0.3)} />)}</g>,
  book: (t, _k, A) => { const o = lerp(t, 2, 16); return <g>
    <path d={`M100 60 L${100 - 70 * o} ${58 - 6 * o} L${100 - 70 * o} ${150 - 6 * o} L100 152 Z`} fill={FILL} {...sw} />
    <path d={`M100 60 L${100 + 70 * o} ${58 - 6 * o} L${100 + 70 * o} ${150 - 6 * o} L100 152 Z`} fill={FILL} {...sw} />
    {o > 0.6 && [0, 1, 2, 3].map((i) => <line key={i} x1={44} y1={76 + i * 16} x2={88} y2={78 + i * 16} stroke={SOFT} strokeWidth={4} />)}
    {o > 0.6 && [0, 1, 2, 3].map((i) => <line key={'r' + i} x1={112} y1={78 + i * 16} x2={156} y2={76 + i * 16} stroke={i === 1 ? A : SOFT} strokeWidth={4} />)}</g>; },
  document: (t, _k, A) => <g>
    <path d="M50 26 L130 26 L156 52 L156 174 L50 174 Z" fill={FILL} {...sw} /><path d="M130 26 L130 52 L156 52" fill="none" {...sw} />
    {[0, 1, 2, 3, 4].map((i) => <line key={i} x1={66} y1={70 + i * 18} x2={66 + 72 * lerp(t, 4 + i * 4, 10 + i * 4)} y2={70 + i * 18} stroke={i === 4 ? A : SOFT} strokeWidth={6} />)}
    <circle cx={128} cy={154} r={10} fill={A} opacity={lerp(t, 26, 30)} /></g>,
  bulb: (t, k, A) => { const on = lerp(t, k, k + 6); return <g>
    <circle cx={100} cy={84} r={70} fill={A} opacity={on * (0.12 + 0.04 * Math.sin(t / 3))} />
    <path d="M100 30 Q144 30 144 76 Q144 100 124 118 L124 134 L76 134 L76 118 Q56 100 56 76 Q56 30 100 30 Z" fill={on > 0.5 ? A : FILL} {...sw} />
    <rect x={78} y={140} width={44} height={10} rx={4} fill={FILL2} {...sw} strokeWidth={4} /><rect x={84} y={154} width={32} height={10} rx={4} fill={FILL2} {...sw} strokeWidth={4} />
    {on > 0.5 && [0, 1, 2, 3, 4].map((i) => { const a = (-150 + i * 30) * Math.PI / 180; return <line key={i} x1={100 + Math.cos(a) * 84} y1={78 + Math.sin(a) * 84} x2={100 + Math.cos(a) * 98} y2={78 + Math.sin(a) * 98} stroke={A} strokeWidth={6} strokeLinecap="round" />; })}</g>; },
  trophy: (t, _k, A) => <g>
    <path d="M62 36 L138 36 L134 92 Q128 120 100 122 Q72 120 66 92 Z" fill={A} {...sw} />
    <path d="M64 50 Q34 50 40 76 Q46 96 70 98 M136 50 Q166 50 160 76 Q154 96 130 98" fill="none" {...sw} />
    <rect x={92} y={122} width={16} height={22} fill={FILL2} {...sw} strokeWidth={4} /><rect x={66} y={144} width={68} height={22} rx={5} fill={FILL} {...sw} />
    <rect x={70 + ((t * 4) % 80)} y={40} width={10} height={70} fill="#fff" opacity={0.45} transform="skewX(-15)" /></g>,
  medal: (t, _k, A) => <g transform={`rotate(${Math.sin(t / 7) * 8} 100 20)`}>
    <path d="M70 20 L90 90 L110 90 L130 20" fill="none" stroke={A} strokeWidth={14} /><circle cx={100} cy={124} r={42} fill={FILL} {...sw} />
    <circle cx={100} cy={124} r={26} fill={A} /><path d="M100 108 L105 119 L117 120 L108 128 L111 140 L100 134 L89 140 L92 128 L83 120 L95 119 Z" fill={FILL} /></g>,
  crown: (t, _k, A) => <g>
    <path d="M36 140 L28 66 L68 100 L100 50 L132 100 L172 66 L164 140 Z" fill={A} {...sw} /><rect x={36} y={140} width={128} height={20} rx={5} fill={FILL} {...sw} />
    {[28, 100, 172].map((x, i) => <circle key={i} cx={x} cy={i === 1 ? 46 : 62} r={9} fill={FILL} {...sw} strokeWidth={4} />)}
    <circle cx={100} cy={118} r={7 + Math.sin(t / 4) * 1.5} fill="#fff" opacity={0.7} /></g>,
  coins: (t, _k, A) => <g>{[0, 1, 2, 3, 4].map((i) => { const d = lerp(t, i * 4, i * 4 + 8, -60, 0, Easing.bezier(0.3, 1.3, 0.6, 1)); return <g key={i} transform={`translate(0 ${d})`} opacity={lerp(t, i * 4, i * 4 + 3)}>
    <ellipse cx={100} cy={160 - i * 20} rx={54} ry={14} fill={i === 4 ? A : FILL} {...sw} strokeWidth={5} /></g>; })}
    <text x={100} y={60} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={44} fill={A} opacity={lerp(t, 22, 28)}>$</text></g>,
  house: (_t, _k, A) => <g><path d="M30 96 L100 36 L170 96" fill="none" {...sw} /><rect x={46} y={92} width={108} height={76} fill={FILL} {...sw} />
    <rect x={88} y={120} width={26} height={48} fill={A} {...sw} strokeWidth={4} /><rect x={58} y={106} width={22} height={20} fill={FILL2} {...sw} strokeWidth={4} /><rect x={122} y={106} width={22} height={20} fill={FILL2} {...sw} strokeWidth={4} /></g>,
  factory: (t, _k, A) => <g><path d="M24 170 L24 96 L64 116 L64 96 L104 116 L104 96 L144 116 L144 60 L172 60 L172 170 Z" fill={FILL} {...sw} />
    {smoke(158, 52, t)}{[0, 1, 2].map((i) => <rect key={i} x={38 + i * 40} y={134} width={22} height={18} fill={i === 1 ? A : FILL2} {...sw} strokeWidth={4} />)}</g>,
  court: (_t, _k, A) => <g><path d="M20 70 L100 30 L180 70 Z" fill={A} {...sw} /><rect x={26} y={70} width={148} height={14} fill={FILL} {...sw} />
    {[0, 1, 2, 3].map((i) => <rect key={i} x={40 + i * 34} y={88} width={18} height={62} fill={FILL} {...sw} strokeWidth={5} />)}<rect x={20} y={152} width={160} height={18} fill={FILL2} {...sw} /></g>,
  gavel: (t, k, A) => { const hit = lerp(t, k - 8, k, -40, 0, Easing.in(Easing.quad)) + lerp(t, k, k + 8, 0, -10); return <g>
    <rect x={40} y={150} width={120} height={18} rx={6} fill={FILL2} {...sw} />
    {t > k && t < k + 12 && <circle cx={100} cy={150} r={20 + (t - k) * 5} fill="none" stroke={A} strokeWidth={5} opacity={1 - (t - k) / 12} />}
    <g transform={`rotate(${hit} 150 130)`}><rect x={70} y={70} width={70} height={36} rx={8} fill={A} {...sw} /><line x1={104} y1={106} x2={150} y2={132} {...sw} strokeWidth={12} /></g></g>; },
  chain: (t, k, A) => { const br = lerp(t, k, k + 8); return <g>
    <g transform={`translate(${-br * 18} ${br * 8}) rotate(${-br * 10} 60 100)`}><rect x={20} y={84} width={56} height={32} rx={16} fill="none" {...sw} strokeWidth={9} /><rect x={58} y={84} width={44} height={32} rx={16} fill="none" stroke={A} strokeWidth={9} /></g>
    <g transform={`translate(${br * 18} ${br * 8}) rotate(${br * 10} 140 100)`}><rect x={104} y={84} width={44} height={32} rx={16} fill="none" stroke={A} strokeWidth={9} /><rect x={130} y={84} width={56} height={32} rx={16} fill="none" {...sw} strokeWidth={9} /></g>
    {br > 0 && br < 1 && [0, 1, 2, 3].map((i) => <line key={i} x1={103} y1={100} x2={103 + Math.cos(i * 1.6) * 30 * br} y2={100 + Math.sin(i * 1.6) * 30 * br} stroke={A} strokeWidth={4} />)}</g>; },
  flag: (t, _k, A) => <g><line x1={50} y1={24} x2={50} y2={178} {...sw} strokeWidth={8} />
    <path d={`M54 34 Q${90} ${24 + Math.sin(t / 4) * 10} 126 34 T 172 ${34 + Math.sin(t / 4 + 1) * 6} L172 ${104 + Math.sin(t / 4 + 1) * 6} Q136 ${94 + Math.sin(t / 4) * 10} 100 104 T 54 104 Z`} fill={A} {...sw} /></g>,
  globe: (t, _k, A) => <g><circle cx={100} cy={100} r={70} fill={FILL} {...sw} />
    {[0, 1, 2].map((i) => { const ph = ((t * 2 + i * 60) % 180) / 180; return <ellipse key={i} cx={100} cy={100} rx={Math.abs(Math.cos(ph * Math.PI)) * 70} ry={70} fill="none" stroke={i === 0 ? A : SOFT} strokeWidth={4} />; })}
    <line x1={30} y1={100} x2={170} y2={100} stroke={SOFT} strokeWidth={4} /><path d="M40 70 Q100 82 160 70 M40 130 Q100 118 160 130" fill="none" stroke={SOFT} strokeWidth={4} /></g>,
  pin: (t, _k, A) => { const d = lerp(t, 0, 12, -50, 0, Easing.bezier(0.3, 1.4, 0.6, 1)); return <g>
    <ellipse cx={100} cy={172} rx={30 * lerp(t, 6, 12)} ry={8} fill={SOFT} opacity={0.5} />
    <g transform={`translate(0 ${d})`}><path d="M100 168 Q56 110 56 82 Q56 38 100 38 Q144 38 144 82 Q144 110 100 168 Z" fill={A} {...sw} /><circle cx={100} cy={82} r={18} fill={FILL} {...sw} strokeWidth={5} /></g></g>; },
  phone: (t, _k, A) => <g transform={`rotate(${t % 20 < 8 ? Math.sin(t * 2) * 8 : 0} 100 100)`}><rect x={62} y={28} width={76} height={144} rx={16} fill={FILL} {...sw} />
    <rect x={72} y={46} width={56} height={98} rx={6} fill={A} opacity={0.85} /><circle cx={100} cy={158} r={6} fill={INK} /></g>,
  camera: (t, k, A) => { const fl = t > k && t < k + 6 ? 1 - (t - k) / 6 : 0; return <g>
    <circle cx={100} cy={100} r={90} fill="#fff" opacity={fl * 0.8} /><rect x={30} y={62} width={140} height={100} rx={16} fill={FILL} {...sw} />
    <path d="M70 62 L80 44 L120 44 L130 62" fill={FILL2} {...sw} /><circle cx={100} cy={112} r={32} fill={INK} /><circle cx={100} cy={112} r={20} fill={A} /><circle cx={150} cy={80} r={6} fill={A} /></g>; },
  film: (t, _k, A) => <g transform={`rotate(${t * 4} 100 100)`}><circle cx={100} cy={100} r={74} fill={FILL} {...sw} /><circle cx={100} cy={100} r={14} fill={A} {...sw} strokeWidth={4} />
    {[0, 1, 2, 3, 4].map((i) => { const a = i * 72 * Math.PI / 180; return <circle key={i} cx={100 + Math.cos(a) * 44} cy={100 + Math.sin(a) * 44} r={16} fill={FILL2} {...sw} strokeWidth={4} />; })}</g>,
  music: (t, _k, A) => <g transform={`translate(0 ${Math.sin(t / 4) * 6})`}><path d="M80 140 L80 50 L150 36 L150 124" fill="none" {...sw} strokeWidth={8} />
    <ellipse cx={66} cy={142} rx={20} ry={15} fill={A} {...sw} /><ellipse cx={136} cy={126} rx={20} ry={15} fill={A} {...sw} /><path d="M80 66 L150 52" {...sw} strokeWidth={8} /></g>,
  ball: (t, _k, A) => { const y = Math.abs(Math.sin(t / 6)) * -60; return <g><ellipse cx={100} cy={176} rx={40 - Math.abs(y) / 3} ry={7} fill={SOFT} opacity={0.5} />
    <g transform={`translate(0 ${y}) rotate(${t * 6} 100 130)`}><circle cx={100} cy={130} r={42} fill={FILL} {...sw} /><path d="M100 108 L118 120 L112 142 L88 142 L82 120 Z" fill={A} /></g></g>; },
  heart: (t, _k, A) => { const b = 1 + 0.08 * Math.max(0, Math.sin(t / 3.5)); return <g transform={`translate(100 104) scale(${b}) translate(-100 -104)`}>
    <path d="M100 170 Q30 120 30 76 Q30 40 64 40 Q88 40 100 62 Q112 40 136 40 Q170 40 170 76 Q170 120 100 170 Z" fill={A} {...sw} /></g>; },
  clock: (t, _k, A) => <g><circle cx={100} cy={100} r={72} fill={FILL} {...sw} />{[0, 1, 2, 3].map((i) => <line key={i} x1={100} y1={36} x2={100} y2={48} {...sw} strokeWidth={5} transform={`rotate(${i * 90} 100 100)`} />)}
    <line x1={100} y1={100} x2={100} y2={60} {...sw} transform={`rotate(${t * 12} 100 100)`} /><line x1={100} y1={100} x2={130} y2={100} stroke={A} strokeWidth={6} strokeLinecap="round" transform={`rotate(${t} 100 100)`} /><circle cx={100} cy={100} r={6} fill={INK} /></g>,
  calendar: (t, _k, A) => { const flip = Math.floor(t / 7) % 3; return <g><rect x={36} y={42} width={128} height={124} rx={14} fill={FILL} {...sw} /><rect x={36} y={42} width={128} height={30} rx={8} fill={A} />
    <line x1={70} y1={30} x2={70} y2={54} {...sw} /><line x1={130} y1={30} x2={130} y2={54} {...sw} />
    {[0, 1, 2].map((r) => [0, 1, 2, 3].map((c) => <rect key={r + '-' + c} x={50 + c * 26} y={84 + r * 24} width={18} height={16} rx={3} fill={r * 4 + c === flip + 5 ? A : FILL2} />))}</g>; },
  rocket: (t, _k, A) => { const y = -lerp(t, 6, 40, 0, 30, Easing.in(Easing.quad)); return <g transform={`translate(0 ${y})`}>
    <path d="M100 24 Q140 60 136 130 L64 130 Q60 60 100 24 Z" fill={FILL} {...sw} /><circle cx={100} cy={80} r={16} fill={A} {...sw} strokeWidth={5} />
    <path d="M64 108 L40 146 L66 136 Z M136 108 L160 146 L134 136 Z" fill={A} {...sw} strokeWidth={5} />
    <path d={`M80 132 Q100 ${168 + Math.sin(t) * 8} 120 132`} fill="#f0a040" stroke={INK} strokeWidth={4} /></g>; },
  flask: (t, _k, A) => <g><path d="M80 30 L120 30 M86 30 L86 82 L44 160 Q40 172 54 172 L146 172 Q160 172 156 160 L114 82 L114 30" fill={FILL} {...sw} />
    <path d="M62 128 L138 128 L152 160 Q154 168 146 168 L54 168 Q46 168 48 160 Z" fill={A} opacity={0.85} />
    {[0, 1, 2].map((i) => { const p = ((t + i * 9) % 27) / 27; return <circle key={i} cx={86 + i * 14} cy={150 - p * 100} r={5 + i} fill="none" stroke={A} strokeWidth={4} opacity={1 - p} />; })}</g>,
  pen: (t, _k, A) => { const x = lerp(t, 2, 30, 30, 150); return <g>
    <path d={`M30 150 Q${(30 + x) / 2} ${130 + Math.sin(t / 2) * 6} ${x} 150`} fill="none" stroke={A} strokeWidth={6} strokeLinecap="round" />
    <g transform={`translate(${x - 30} 0) rotate(35 30 150)`}><rect x={22} y={40} width={18} height={100} rx={5} fill={FILL} {...sw} /><path d="M22 140 L31 162 L40 140 Z" fill={INK} /></g></g>; },
  letter: (t, _k, A) => <g transform={`translate(0 ${Math.sin(t / 5) * 4})`}><rect x={30} y={56} width={140} height={96} rx={10} fill={FILL} {...sw} />
    <path d="M30 60 L100 112 L170 60" fill="none" {...sw} /><circle cx={150} cy={66} r={14} fill={A} {...sw} strokeWidth={4} /></g>,
  key: (t, k, A) => <g transform={`rotate(${lerp(t, k, k + 8, 0, 90)} 70 100)`}><circle cx={70} cy={100} r={30} fill={A} {...sw} /><circle cx={70} cy={100} r={10} fill={FILL} />
    <path d="M100 100 L170 100 L170 120 M150 100 L150 116" fill="none" {...sw} strokeWidth={10} /></g>,
  lock: (t, k, A) => { const o = lerp(t, k, k + 8, 0, 26); return <g><path d={`M66 ${92 - o} L66 64 Q66 30 100 30 Q134 30 134 64 L134 ${92 - o}`} fill="none" {...sw} strokeWidth={12} />
    <rect x={46} y={88} width={108} height={84} rx={14} fill={o > 13 ? A : FILL} {...sw} /><circle cx={100} cy={124} r={10} fill={INK} /><rect x={96} y={126} width={8} height={22} fill={INK} /></g>; },
  seat: (_t, _k, A) => <g><rect x={56} y={36} width={88} height={86} rx={16} fill={A} {...sw} /><rect x={46} y={118} width={108} height={28} rx={10} fill={FILL} {...sw} />
    <line x1={64} y1={146} x2={64} y2={176} {...sw} /><line x1={136} y1={146} x2={136} y2={176} {...sw} /></g>,
  fire: (t, _k, A) => { const w = Math.sin(t / 2) * 6; return <g><path d={`M100 176 Q48 170 52 122 Q56 88 84 64 Q86 92 100 96 Q96 56 ${118 + w} 26 Q150 74 150 118 Q152 170 100 176 Z`} fill={A} {...sw} />
    <path d={`M100 170 Q76 164 80 136 Q84 118 96 108 Q100 128 110 128 Q${116 + w / 2} 120 118 106 Q130 126 128 144 Q126 168 100 170 Z`} fill="#f0c040" /></g>; },
  star: (t, _k, A) => <g transform={`rotate(${Math.sin(t / 10) * 10} 100 100)`}><path d="M100 26 L120 76 L174 78 L132 112 L146 166 L100 136 L54 166 L68 112 L26 78 L80 76 Z" fill={A} {...sw} /></g>,
  person: (_t, _k, A) => <g><circle cx={100} cy={60} r={30} fill={FILL} {...sw} /><path d="M46 176 Q46 104 100 104 Q154 104 154 176 Z" fill={A} {...sw} /></g>,
  ballot: (t, _k, A) => { const d = lerp(t, 4, 16, -60, 0); return <g><g transform={`translate(0 ${d})`}><rect x={78} y={30} width={44} height={56} rx={4} fill={FILL} {...sw} strokeWidth={4} /><path d="M88 58 L96 66 L112 46" fill="none" stroke={A} strokeWidth={6} /></g>
    <rect x={36} y={84} width={128} height={86} rx={10} fill={FILL} {...sw} /><rect x={70} y={84} width={60} height={10} fill={INK} /></g>; },
  brain: (t, _k, A) => <g><path d="M100 40 Q60 30 50 66 Q28 76 40 104 Q30 136 64 146 Q76 170 100 160 Q124 170 136 146 Q170 136 160 104 Q172 76 150 66 Q140 30 100 40 Z" fill={FILL} {...sw} />
    <path d="M100 42 L100 158 M70 70 Q86 80 76 96 M130 70 Q114 80 124 96 M64 120 Q80 112 90 126 M136 120 Q120 112 110 126" fill="none" stroke={A} strokeWidth={5} />
    <circle cx={100} cy={100} r={80} fill="none" stroke={A} strokeWidth={3} opacity={0.3 + 0.3 * Math.sin(t / 4)} /></g>,
  road: (t, _k, A) => <g><path d="M70 180 L92 20 L108 20 L130 180 Z" fill={FILL2} {...sw} />
    {[0, 1, 2, 3].map((i) => { const y = 30 + ((t * 3 + i * 40) % 160); return <rect key={i} x={98} y={y} width={4} height={18 * (y / 120)} fill={A} />; })}</g>,
};
export const PROP_NAMES = Object.keys(PROPS);

// a drawn prop at any size; unknown names fall back to a star
export const Prop: React.FC<{ name?: string; size: number; t: number; k: number; A: string; mark?: 'cross' | 'check' | string; markAt?: number }> = ({ name, size, t, k, A, mark, markAt = 9999 }) => {
  const fn = PROPS[name ?? ''] ?? PROPS.star;
  const m = lerp(t, markAt, markAt + 8);
  return <svg width={size} height={size} viewBox="0 0 200 200" style={{ overflow: 'visible' }}>{fn(t, k, A)}
    {mark === 'cross' && m > 0 && <g stroke="#C0392B" strokeWidth={16} strokeLinecap="round" opacity={0.92}>
      <line x1={30} y1={30} x2={30 + 140 * Math.min(1, m * 2)} y2={30 + 140 * Math.min(1, m * 2)} />{m > 0.5 && <line x1={170} y1={30} x2={170 - 140 * (m - 0.5) * 2} y2={30 + 140 * (m - 0.5) * 2} />}</g>}
    {mark === 'check' && m > 0 && <path d="M40 104 L84 146 L166 52" fill="none" stroke={A} strokeWidth={18} strokeLinecap="round" strokeDasharray={220} strokeDashoffset={220 * (1 - m)} />}
  </svg>;
};

// ───────────── scene layouts ─────────────
export type DrawScene = {
  kind: string; title?: string[]; label?: string; prop?: string; mark?: string; count?: number; highlight?: number;
  left?: { label?: string; prop?: string }; right?: { label?: string; prop?: string }; win?: 'left' | 'right';
  points?: { label: string; sub?: string }[]; headline?: string; masthead?: string; stamp?: string; text?: string;
  fromPlace?: string; toPlace?: string; value?: number;
};
const Lbl: React.FC<{ children: React.ReactNode; size?: number; color?: string; o?: number; weight?: number }> = ({ children, size = 46, color = INK, o = 1, weight = 700 }) =>
  <div style={{ fontFamily: FONT, fontSize: size, fontWeight: weight, color, opacity: o, textAlign: 'center', lineHeight: 1.1, textShadow: '0 1px 0 rgba(255,255,255,0.9)' }}>{children}</div>;

const Figure: React.FC<{ x: number; y: number; s: number; c: string; up?: number }> = ({ x, y, s, c, up = 0 }) => (
  <g transform={`translate(${x} ${y - up}) scale(${s})`}>
    <circle cx={0} cy={-58} r={15} fill={c === INK ? FILL : c} stroke={INK} strokeWidth={4} />
    <path d="M-24 0 Q-24 -38 0 -38 Q24 -38 24 0 Z" fill={c === INK ? FILL2 : c} stroke={INK} strokeWidth={4} />
  </g>
);

export const DrawBody: React.FC<{ sc: DrawScene; top: number; k: number; dur: number; A: string }> = ({ sc, top, k, dur, A }) => {
  const f = useCurrentFrame(); const t = f;
  const s = useSpring(2);
  const box = (h: number, kids: React.ReactNode) => <Plate enterAt={1} style={{ left: 28, top, width: 800, height: h }}>{kids}</Plate>;
  switch (sc.kind) {
    case 'prop': {
      const size = 520;
      return <>
        <div style={{ position: 'absolute', left: 28 + (800 - size) / 2, top: top + 10, width: size, height: size, transform: `scale(${0.85 + 0.15 * s})`, opacity: lerp(t, 0, 6) }}>
          <Prop name={sc.prop} size={size} t={t} k={k} A={A} mark={sc.mark} markAt={k} />
        </div>
        {sc.label && <div style={{ position: 'absolute', left: 28, width: 800, top: top + size + 40, display: 'flex', justifyContent: 'center' }}><Pill enterAt={Math.min(k + 4, dur - 20)} accent>{sc.label}</Pill></div>}
      </>;
    }
    case 'crowd': {
      const n = Math.max(5, Math.min(11, sc.count ?? 9)), hi = Math.max(0, Math.min(n - 1, sc.highlight ?? Math.floor(n / 2)));
      const up = lerp(t, k, k + 10, 0, 1, Easing.bezier(0.3, 1.5, 0.6, 1));
      const gap = 700 / n;
      return box(620, <>
        <svg width={800} height={460} viewBox="0 0 800 460" style={{ position: 'absolute', top: 40 }}>
          <rect x={40} y={330} width={720} height={16} rx={8} fill={FILL2} />
          {Array.from({ length: n }).map((_, i) => {
            const isH = i === hi, o = lerp(t, 2 + i * 2, 8 + i * 2);
            return <g key={i} opacity={isH ? 1 : o * (1 - 0.45 * up)}><Figure x={50 + gap * (i + 0.5)} y={330} s={(isH ? 1.45 + 0.4 * up : 1.3) * Math.min(1, 8 / n)} c={isH && up > 0.3 ? A : INK} up={isH ? 70 * up : 0} /></g>;
          })}
          {up > 0.5 && <circle cx={50 + gap * (hi + 0.5)} cy={330 - 70 - 110} r={80 + 20 * Math.sin(t / 4)} fill="none" stroke={A} strokeWidth={4} opacity={0.35} />}
        </svg>
        {sc.label && <div style={{ position: 'absolute', top: 500, width: '100%' }}><Lbl size={64} color={A} o={up}>{sc.label}</Lbl></div>}
      </>);
    }
    case 'versus': {
      const win = sc.win ?? 'right', dim = lerp(t, k, k + 10);
      const side = (which: 'left' | 'right', d: { label?: string; prop?: string } = {}) => {
        const loser = which !== win;
        return <div style={{ position: 'absolute', left: which === 'left' ? -14 : 424, width: 390, top: 0, height: 600, opacity: loser ? 1 - 0.55 * dim : 1,
          transform: `scale(${loser ? 1 - 0.06 * dim : 1 + 0.04 * dim})`, filter: loser ? `grayscale(${dim})` : 'none' }}>
          <Plate enterAt={which === 'left' ? 1 : 5} style={{ left: 10, top: 0, width: 370, height: 560 }}>
            <div style={{ position: 'absolute', top: 40, left: 55 }}><Prop name={d.prop ?? 'person'} size={260} t={t} k={k} A={loser ? SOFT : A} /></div>
            <div style={{ position: 'absolute', top: 340, width: '100%', padding: '0 20px', boxSizing: 'border-box' }}><Lbl size={(d.label ?? '').length > 12 ? 40 : 50} color={!loser && dim > 0.5 ? A : INK}>{d.label}</Lbl></div>
          </Plate>
        </div>;
      };
      return <div style={{ position: 'absolute', left: 28, top, width: 800, height: 620 }}>
        {side('left', sc.left)}{side('right', sc.right)}
        <div style={{ position: 'absolute', left: 350, top: 230, width: 100, height: 100, borderRadius: 50, background: M.bg, boxShadow: '8px 8px 18px #b0b0b6,-8px -8px 18px #fff',
          display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontWeight: 800, fontSize: 38, color: SOFT, opacity: lerp(t, 6, 12) }}>VS</div>
      </div>;
    }
    case 'timeline': {
      const pts = (sc.points ?? []).slice(0, 3); const n = Math.max(2, pts.length);
      const prog = lerp(t, Math.min(k, 10), Math.min(k, 10) + 24);
      const xs = Array.from({ length: n }).map((_, i) => 150 + i * (500 / (n - 1)));
      return box(560, <svg width={800} height={560} viewBox="0 0 800 560" style={{ position: 'absolute' }}>
        <line x1={90} y1={250} x2={710} y2={250} stroke={FILL2} strokeWidth={18} strokeLinecap="round" />
        <line x1={90} y1={250} x2={90 + 620 * prog} y2={250} stroke={A} strokeWidth={18} strokeLinecap="round" />
        <polygon points="700,226 736,250 700,274" fill={prog > 0.97 ? A : FILL2} />
        {xs.map((x, i) => { const reached = prog >= (x - 90) / 620 - 0.01; const p = pts[i] ?? { label: '' }; return <g key={i} opacity={lerp(t, 2 + i * 4, 8 + i * 4)}>
          <circle cx={x} cy={250} r={reached ? 34 : 26} fill={reached ? A : FILL} stroke={INK} strokeWidth={5} />
          <text x={x} y={i % 2 ? 360 : 180} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={p.label.length > 9 ? 50 : 66} fill={reached ? INK : SOFT}>{p.label}</text>
          {p.sub && <text x={x} y={i % 2 ? 418 : 118} textAnchor="middle" fontFamily={FONT} fontWeight={600} fontSize={38} fill={M.sub}>{p.sub}</text>}</g>; })}
        <circle cx={90 + 620 * prog} cy={250} r={14} fill="#fff" />
        {sc.label && <text x={400} y={510} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={48} fill={A} opacity={lerp(t, 30, 36)}>{sc.label}</text>}
      </svg>);
    }
    case 'headline': {
      const head = (sc.headline ?? '').toUpperCase(); const shown = Math.round(head.length * lerp(t, 6, 6 + Math.max(10, head.length * 0.8)));
      const stamp = lerp(t, k, k + 6, 0, 1, Easing.bezier(0.3, 1.6, 0.6, 1));
      return <>
        <Plate enterAt={1} style={{ left: 68, top, width: 720, height: 680, background: '#f4f2ec' }}>
          <div style={{ position: 'absolute', top: 30, width: '100%', textAlign: 'center', fontFamily: 'Georgia, "Times New Roman", serif', fontSize: 58, fontWeight: 900, color: INK, letterSpacing: '0.02em' }}>{sc.masthead ?? 'THE DAILY NEWS'}</div>
          <div style={{ position: 'absolute', top: 108, left: 40, right: 40, height: 6, background: INK }} /><div style={{ position: 'absolute', top: 120, left: 40, right: 40, height: 2, background: INK }} />
          <div style={{ position: 'absolute', top: 150, left: 44, right: 44, fontFamily: 'Georgia, "Times New Roman", serif', fontSize: head.length > 34 ? 52 : 64, fontWeight: 900, lineHeight: 1.08, color: INK }}>{head.slice(0, shown)}</div>
          {[0, 1, 2, 3, 4].map((i) => <div key={i} style={{ position: 'absolute', left: 44, width: i % 2 ? 560 : 632, top: 470 + i * 34, height: 12, borderRadius: 6, background: '#d6d3cb' }} />)}
        </Plate>
        {sc.stamp && stamp > 0 && <div style={{ position: 'absolute', left: 28, width: 800, top: top + 280, display: 'flex', justifyContent: 'center' }}>
          <div style={{ transform: `rotate(-10deg) scale(${2.2 - 1.2 * stamp})`, opacity: Math.min(1, stamp * 1.5), border: `10px solid ${A}`, borderRadius: 18, padding: '10px 34px',
            fontFamily: FONT, fontWeight: 900, fontSize: 84, color: A, letterSpacing: '0.08em', background: 'rgba(244,242,236,0.6)' }}>{sc.stamp.toUpperCase()}</div></div>}
      </>;
    }
    case 'erase': {
      const txt = sc.text ?? ''; const n = txt.length;
      const ek = Math.max(k, Math.round(dur * 0.45)); const write = lerp(t, 2, 2 + Math.max(8, n * 1.2)); const er = lerp(t, ek, Math.min(dur - 6, ek + Math.max(12, n * 1.4)));
      return box(520, <>
        <div style={{ position: 'absolute', top: 150, width: '100%', textAlign: 'center', fontFamily: FONT, fontWeight: 800, fontSize: n > 14 ? 72 : 96, color: INK, letterSpacing: '0.02em' }}>
          {txt.split('').map((ch, i) => { const shown = i < n * write; const gone = i >= n * (1 - er); return <span key={i} style={{ opacity: shown ? (gone ? 0.08 : 1) : 0, filter: gone ? 'blur(6px)' : 'none',
            display: 'inline-block', transform: gone ? `translateY(${-20}px)` : 'none', transition: 'none' }}>{ch === ' ' ? ' ' : ch}</span>; })}
        </div>
        <div style={{ position: 'absolute', top: 300, left: 120 + 560 * (1 - er), width: 90, height: 60, borderRadius: 14, background: A, opacity: er > 0 && er < 1 ? 1 : 0, boxShadow: '6px 6px 14px #b0b0b6' }} />
        {sc.label && <div style={{ position: 'absolute', top: 400, width: '100%' }}><Lbl size={40} color={M.sub}>{sc.label}</Lbl></div>}
      </>);
    }
    case 'spark': {
      const ring = 14, go = Math.min(k, 12);
      return box(700, <svg width={800} height={700} viewBox="0 0 800 700" style={{ position: 'absolute' }}>
        {Array.from({ length: ring * 2 }).map((_, i) => { const r = i < ring ? 150 : 250, a = (i % ring) / ring * Math.PI * 2 + (i < ring ? 0 : 0.2);
          const lit = lerp(t, go + 6 + (i < ring ? 0 : 10) + (i % ring) * 0.6, go + 10 + (i < ring ? 0 : 10) + (i % ring) * 0.6);
          return <circle key={i} cx={400 + Math.cos(a) * r} cy={290 + Math.sin(a) * r} r={18} fill={lit > 0.5 ? A : FILL2} stroke={INK} strokeWidth={3} opacity={0.5 + 0.5 * lit} />; })}
        <g transform={`translate(400 290) scale(${0.6 + 0.6 * lerp(t, go, go + 6, 0, 1, Easing.bezier(0.3, 1.6, 0.6, 1))})`}>
          <path d="M0 -60 L14 -14 L60 0 L14 14 L0 60 L-14 14 L-60 0 L-14 -14 Z" fill={A} stroke={INK} strokeWidth={4} /></g>
        {[1, 2].map((j) => { const p = lerp(t, go + j * 6, go + j * 6 + 20); return <circle key={j} cx={400} cy={290} r={60 + 220 * p} fill="none" stroke={A} strokeWidth={5} opacity={(1 - p) * 0.6} />; })}
        {sc.label && <text x={400} y={650} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={54} fill={A} opacity={lerp(t, go + 20, go + 26)}>{sc.label}</text>}
      </svg>);
    }
    case 'journey': {
      const p = lerp(t, Math.min(k, 8), Math.min(dur - 10, Math.min(k, 8) + 40));
      const path = 'M110 420 C 260 420 260 150 420 180 S 600 380 690 170';
      const pt = (q: number) => { // sample the route roughly with a cubic chain
        const seg = q < 0.5 ? [[110, 420], [260, 420], [260, 150], [420, 180]] : [[420, 180], [580, 210], [600, 380], [690, 170]];
        const u = q < 0.5 ? q * 2 : (q - 0.5) * 2, b = (a: number, b2: number, c: number, d: number) => (1 - u) ** 3 * a + 3 * (1 - u) ** 2 * u * b2 + 3 * (1 - u) * u * u * c + u ** 3 * d;
        return [b(seg[0][0], seg[1][0], seg[2][0], seg[3][0]), b(seg[0][1], seg[1][1], seg[2][1], seg[3][1])];
      };
      const [vx, vy] = pt(p);
      return box(600, <svg width={800} height={600} viewBox="0 0 800 600" style={{ position: 'absolute' }}>
        <path d={path} fill="none" stroke={FILL2} strokeWidth={16} strokeLinecap="round" strokeDasharray="2 26" />
        <path d={path} fill="none" stroke={A} strokeWidth={10} strokeLinecap="round" pathLength={1} strokeDasharray={`${p} 1`} />
        {[[110, 420, sc.fromPlace], [690, 170, sc.toPlace]].map(([x, y, l], i) => <g key={i}><circle cx={x as number} cy={y as number} r={20} fill={i === 1 && p > 0.95 ? A : FILL} stroke={INK} strokeWidth={5} />
          {l && <text x={x as number} y={(y as number) + (i ? -44 : 74)} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={40} fill={INK}>{l as string}</text>}</g>)}
        <g transform={`translate(${vx - 70} ${vy - 120})`}><svg width={140} height={140} viewBox="0 0 200 200"><g>{(PROPS[sc.prop ?? 'bus'] ?? PROPS.bus)(t, k, A)}</g></svg></g>
        {sc.label && <text x={400} y={560} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={42} fill={A} opacity={lerp(t, 10, 16)}>{sc.label}</text>}
      </svg>);
    }
    case 'rise': {
      const bars = [0.25, 0.4, 0.55, 0.78, 1], g = lerp(t, Math.min(k, 8), Math.min(k, 8) + 26);
      return box(600, <svg width={800} height={600} viewBox="0 0 800 600" style={{ position: 'absolute' }}>
        <line x1={80} y1={500} x2={720} y2={500} stroke={INK} strokeWidth={6} strokeLinecap="round" />
        {bars.map((h, i) => { const hh = 380 * h * lerp(g, i * 0.12, i * 0.12 + 0.5); return <rect key={i} x={110 + i * 122} y={500 - hh} width={84} height={hh} rx={12} fill={i === bars.length - 1 ? A : FILL2} stroke={INK} strokeWidth={4} />; })}
        <path d="M150 400 L270 350 L390 300 L520 210 L640 90" fill="none" stroke={A} strokeWidth={8} strokeLinecap="round" pathLength={1} strokeDasharray={`${g} 1`} />
        {sc.label && <text x={400} y={565} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={42} fill={INK} opacity={lerp(t, 20, 26)}>{sc.label}</text>}
      </svg>);
    }
    default: return null;
  }
};
export const DRAW_KINDS = ['prop', 'crowd', 'versus', 'timeline', 'headline', 'erase', 'spark', 'journey', 'rise'];

// height of each drawn layout (for centring it in the frame)
export const DRAW_H: Record<string, number> = { prop: 640, crowd: 620, versus: 600, timeline: 560, headline: 680, erase: 520, spark: 700, journey: 600, rise: 600 };
