// Playful shapes style: flat 2D shape characters with moods, arms, speech bubbles and squash & stretch.
// All positions are canvas coordinates (1080 × 1920) inside a full-bleed container.
import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT, SAFE, W, H } from '../../../shared/theme';
import { ICON_PATHS } from '../../../shared/matte';

export const COLORS: Record<string, string> = {
  blue: '#4D7CFE', coral: '#FF7A6B', yellow: '#FFC24B', mint: '#2FBF9B', purple: '#9B7BFF', pink: '#FF8FC0', orange: '#FF9A3D', green: '#5CC15A', grey: '#9AA0AC',
};
const INK = '#1E1E28';
const BGS = ['#FFF3E4', '#EAF2FF', '#FFEFF3', '#EDFBF5', '#F3EEFF', '#FFF8DC'];
export type Mood = 'happy' | 'sad' | 'angry' | 'surprised' | 'calm' | 'love' | 'worried';
export type Arms = 'crossed' | 'up' | 'open' | 'wave' | 'hug' | 'down';
export type Char = { color?: string; mood?: Mood; arms?: Arms; bubble?: string };
type Sc = { kind: string; title?: string[]; left?: Char; right?: Char; prop?: string; bg?: number };

const full: React.CSSProperties = { position: 'absolute', left: -SAFE.left, top: -SAFE.top, width: W, height: H, overflow: 'hidden' };
const col = (c?: string, d = 'blue') => COLORS[(c ?? d).toLowerCase()] ?? (c && c.startsWith('#') ? c : COLORS[d]);

// ── a character: round body, face, arms, legs ──
export const Blob: React.FC<{ x: number; y: number; size: number; c: Char; facing?: 1 | -1; enterAt?: number; bounceAt?: number[]; dc?: string }> = ({
  x, y, size, c, facing = 1, enterAt = 0, bounceAt = [], dc = 'blue' }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const pop = spring({ frame: f - enterAt, fps, config: { damping: 11, stiffness: 160 } });
  // squash & stretch on each bounce, gentle breathing otherwise
  let sq = 0;
  for (const b of bounceAt) { if (f >= b && f < b + 16) sq = Math.sin(((f - b) / 16) * Math.PI) * (1 - (f - b) / 16); }
  const breathe = Math.sin((f + x) / 14) * 0.015;
  const sy = 1 + breathe - sq * 0.18, sx = 1 - breathe + sq * 0.14;
  const hop = -Math.max(0, sq) * 40;
  const blink = (f + Math.round(x)) % 90 < 4 ? 0.12 : 1;
  const mood = c.mood ?? 'happy', arms = c.arms ?? 'down';
  const body = col(c.color, dc);
  const look = facing * 5;
  const wave = Math.sin(f / 4) * 16;
  const mouth: Record<Mood, React.ReactNode> = {
    happy: <path d="M78 150 Q100 172 122 150" stroke={INK} strokeWidth="7" fill="none" strokeLinecap="round" />,
    love: <path d="M78 148 Q100 176 122 148" stroke={INK} strokeWidth="7" fill="none" strokeLinecap="round" />,
    calm: <path d="M86 152 Q100 162 114 152" stroke={INK} strokeWidth="7" fill="none" strokeLinecap="round" />,
    sad: <path d="M80 164 Q100 144 120 164" stroke={INK} strokeWidth="7" fill="none" strokeLinecap="round" />,
    angry: <path d="M82 160 Q100 150 118 160" stroke={INK} strokeWidth="7" fill="none" strokeLinecap="round" />,
    worried: <path d="M80 158 Q90 150 100 158 Q110 166 120 158" stroke={INK} strokeWidth="6" fill="none" strokeLinecap="round" />,
    surprised: <ellipse cx="100" cy="156" rx="11" ry="14" fill={INK} />,
  };
  const brows: Partial<Record<Mood, React.ReactNode>> = {
    angry: <><path d="M60 82 L88 94" stroke={INK} strokeWidth="7" strokeLinecap="round" /><path d="M140 82 L112 94" stroke={INK} strokeWidth="7" strokeLinecap="round" /></>,
    worried: <><path d="M62 92 L88 82" stroke={INK} strokeWidth="6" strokeLinecap="round" /><path d="M138 92 L112 82" stroke={INK} strokeWidth="6" strokeLinecap="round" /></>,
    sad: <><path d="M62 90 L88 84" stroke={INK} strokeWidth="6" strokeLinecap="round" /><path d="M138 90 L112 84" stroke={INK} strokeWidth="6" strokeLinecap="round" /></>,
    surprised: <><path d="M64 78 Q76 70 88 78" stroke={INK} strokeWidth="6" fill="none" strokeLinecap="round" /><path d="M112 78 Q124 70 136 78" stroke={INK} strokeWidth="6" fill="none" strokeLinecap="round" /></>,
  };
  const A = (d: string, key: string, rot = 0, ox = 0, oy = 0) => <path key={key} d={d} stroke={body} strokeWidth="14" fill="none" strokeLinecap="round"
    transform={rot ? `rotate(${rot} ${ox} ${oy})` : undefined} style={{ filter: 'brightness(0.85)' }} />;
  const armsEl: Record<Arms, React.ReactNode> = {
    down: [A('M22 130 Q6 160 14 190', 'l'), A('M178 130 Q194 160 186 190', 'r')],
    open: [A('M22 128 Q-8 140 -22 120', 'l'), A('M178 128 Q208 140 222 120', 'r')],
    up: [A('M24 120 Q0 80 -6 40', 'l'), A('M176 120 Q200 80 206 40', 'r')],
    wave: [A('M22 130 Q6 160 14 190', 'l'), A('M176 120 Q200 80 206 40', 'r', wave, 176, 120)],
    crossed: [A('M40 150 Q100 182 150 160', 'l'), A('M160 150 Q100 188 50 162', 'r')],
    hug: facing > 0 ? [A('M22 132 Q-6 150 -10 170', 'l'), A('M178 128 Q230 130 262 140', 'r')] : [A('M22 128 Q-30 130 -62 140', 'l'), A('M178 132 Q206 150 210 170', 'r')],
  };
  return (
    <div style={{ position: 'absolute', left: x - size / 2, top: y - size * 1.3 + hop, width: size, height: size * 1.3,
      transform: `scale(${pop * sx}, ${pop * sy})`, transformOrigin: '50% 100%' }}>
      <svg viewBox="-70 -10 340 290" width={size * 1.7} height={size * 1.45} style={{ position: 'absolute', left: -size * 0.35, top: -size * 0.05, overflow: 'visible' }}>
        <ellipse cx="100" cy="262" rx="70" ry="10" fill="rgba(0,0,0,0.08)" />
        <path d="M78 205 L74 250" stroke={INK} strokeWidth="10" strokeLinecap="round" /><path d="M122 205 L126 250" stroke={INK} strokeWidth="10" strokeLinecap="round" />
        {arms !== 'crossed' && armsEl[arms]}
        <circle cx="100" cy="120" r="92" fill={body} />
        <ellipse cx="80" cy="70" rx="34" ry="20" fill="rgba(255,255,255,0.18)" />
        <g transform={`translate(${look} 0)`}>
          <ellipse cx="76" cy="110" rx="15" ry={17 * blink} fill="#fff" /><ellipse cx="124" cy="110" rx="15" ry={17 * blink} fill="#fff" />
          {blink > 0.5 && <><circle cx={78 + look * 0.6} cy="113" r="7" fill={INK} /><circle cx={126 + look * 0.6} cy="113" r="7" fill={INK} /></>}
          {brows[mood]}
          {mood === 'love' && <><circle cx="58" cy="140" r="10" fill="#FF8FA8" opacity="0.7" /><circle cx="142" cy="140" r="10" fill="#FF8FA8" opacity="0.7" /></>}
          {mouth[mood]}
        </g>
        {arms === 'crossed' && armsEl.crossed}
      </svg>
    </div>
  );
};

// ── speech bubble ──
export const Bubble: React.FC<{ x: number; y: number; text: string; at: number; tail?: 'left' | 'right' | 'down'; maxW?: number }> = ({ x, y, text, at, tail = 'down', maxW = 460 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = spring({ frame: f - at, fps, config: { damping: 10, stiffness: 200 } });
  if (f < at) return null;
  const size = text.length <= 10 ? 48 : text.length <= 22 ? 42 : 36;
  return <div style={{ position: 'absolute', left: x - maxW / 2, top: y, width: maxW, display: 'flex', justifyContent: 'center', transform: `scale(${p})`, transformOrigin: '50% 100%' }}>
    <div style={{ position: 'relative', background: '#fff', color: INK, fontFamily: FONT, fontWeight: 800, fontSize: size, lineHeight: 1.15, padding: '22px 30px', borderRadius: 36,
      boxShadow: `0 8px 0 rgba(30,30,40,0.12)`, border: `5px solid ${INK}`, textAlign: 'center', maxWidth: maxW }}>
      {text}
      <div style={{ position: 'absolute', bottom: -26, left: tail === 'left' ? 50 : tail === 'right' ? undefined : '50%', right: tail === 'right' ? 50 : undefined,
        marginLeft: tail === 'down' ? -18 : 0, width: 0, height: 0, borderLeft: '18px solid transparent', borderRight: '18px solid transparent', borderTop: `26px solid ${INK}` }} />
    </div>
  </div>;
};

// ── props ──
const HEART = 'M50 88 C20 66 4 48 4 30 C4 16 15 6 28 6 C38 6 46 12 50 20 C54 12 62 6 72 6 C85 6 96 16 96 30 C96 48 80 66 50 88 Z';
export const Prop: React.FC<{ name: string; x: number; y: number; size: number; at?: number; joinAt?: number; color?: string }> = ({ name, x, y, size, at = 0, joinAt = 9999, color }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = spring({ frame: f - at, fps, config: { damping: 9, stiffness: 170 } });
  const bob = Math.sin(f / 8) * 8;
  const box: React.CSSProperties = { position: 'absolute', left: x - size / 2, top: y - size / 2 + bob, width: size, height: size, transform: `scale(${p})` };
  if (name === 'heart' || name === 'cracked-heart') {
    const cracked = name === 'cracked-heart';
    const j = cracked ? interpolate(f, [joinAt, joinAt + 12], [1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : 0;
    const c = color ?? '#FF5D73';
    if (!cracked) return <svg viewBox="0 0 100 94" style={box}><path d={HEART} fill={c} stroke={INK} strokeWidth="4" /></svg>;
    return <svg viewBox="0 0 100 94" style={{ ...box, overflow: 'visible' }}>
      <defs><clipPath id="hl"><path d="M0 0 L50 0 L44 30 L56 46 L46 62 L52 94 L0 94 Z" /></clipPath><clipPath id="hr"><path d="M50 0 L100 0 L100 94 L52 94 L46 62 L56 46 L44 30 Z" /></clipPath></defs>
      <g transform={`translate(${-10 * j} ${4 * j}) rotate(${-8 * j} 50 50)`}><path d={HEART} fill={c} stroke={INK} strokeWidth="4" clipPath="url(#hl)" /></g>
      <g transform={`translate(${10 * j} ${4 * j}) rotate(${8 * j} 50 50)`}><path d={HEART} fill={c} stroke={INK} strokeWidth="4" clipPath="url(#hr)" /></g>
      {j > 0.05 && <path d="M50 0 L44 30 L56 46 L46 62 L52 94" stroke={INK} strokeWidth="3" fill="none" opacity={j} />}
    </svg>;
  }
  const d = ICON_PATHS[name] ?? ICON_PATHS.star;
  return <div style={{ ...box, borderRadius: '50%', background: color ?? '#FFC24B', border: `6px solid ${INK}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
    boxShadow: '0 10px 0 rgba(30,30,40,0.12)' }}>
    <svg viewBox="0 0 24 24" width={size * 0.55} height={size * 0.55}><path d={d} stroke={INK} strokeWidth="2.4" fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
  </div>;
};

const Title: React.FC<{ lines?: string[]; accent: string; y?: number }> = ({ lines, accent, y = 330 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  if (!lines || !lines.length) return null;
  const n = Math.max(...lines.map((l) => l.length));
  const size = n <= 10 ? 104 : n <= 15 ? 88 : n <= 20 ? 74 : 62;
  let i = 0;
  return <div style={{ position: 'absolute', top: y, left: 60, width: W - 120, textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: size, lineHeight: 1.08, color: INK }}>
    {lines.map((l, li) => <div key={li}>{l.split(' ').map((w, wi) => {
      const k = i++; const p = spring({ frame: f - 2 - k * 3, fps, config: { damping: 12, stiffness: 200 } });
      return <span key={wi} style={{ display: 'inline-block', marginRight: '0.25em', transform: `translateY(${(1 - p) * 40}px) scale(${0.8 + 0.2 * p})`, opacity: p,
        color: li === lines.length - 1 && wi === l.split(' ').length - 1 ? accent : INK }}>{w}</span>;
    })}</div>)}
  </div>;
};

export const ShapeScene: React.FC<{ sc: Sc; dur: number; accent: string; k: number; index: number }> = ({ sc, dur, accent, k, index }) => {
  const f = useCurrentFrame();
  const bg = BGS[(sc.bg ?? index) % BGS.length];
  const L = sc.left ?? {}, R = sc.right ?? {};
  const b1 = Math.min(Math.max(8, k), dur - 30), b2 = Math.min(b1 + 22, dur - 12);
  const baseY = 1420;
  const deco = <>{[[140, 260, 26], [930, 380, 18], [120, 1560, 20], [960, 1500, 30], [520, 180, 14]].map(([x, y, r], i) =>
    <div key={i} style={{ position: 'absolute', left: x, top: y + Math.sin((f + i * 20) / 20) * 10, width: r, height: r, borderRadius: '50%', background: accent, opacity: 0.18 }} />)}</>;
  let body: React.ReactNode = null;
  switch (sc.kind) {
    case 'duo':
      body = <>
        <Blob x={300} y={baseY} size={300} c={L} facing={1} enterAt={0} bounceAt={L.bubble ? [b1] : []} dc="blue" />
        <Blob x={780} y={baseY} size={300} c={R} facing={-1} enterAt={4} bounceAt={R.bubble ? [b2] : []} dc="coral" />
        {L.bubble && <Bubble x={330} y={760} text={L.bubble} at={b1} tail="left" maxW={460} />}
        {R.bubble && <Bubble x={750} y={L.bubble ? 900 : 760} text={R.bubble} at={L.bubble ? b2 : b1} tail="right" maxW={460} />}
      </>; break;
    case 'versus':
      body = <>
        <Blob x={230} y={baseY} size={280} c={{ mood: 'angry', arms: 'crossed', ...L }} facing={1} bounceAt={[b1]} dc="blue" />
        <Blob x={850} y={baseY} size={280} c={{ mood: 'angry', arms: 'crossed', ...R }} facing={-1} bounceAt={[b2]} dc="coral" />
        <Prop name={sc.prop ?? 'bolt'} x={540} y={1140} size={200} at={b1} color={accent} />
        {L.bubble && <Bubble x={300} y={760} text={L.bubble} at={b1} tail="left" maxW={420} />}
        {R.bubble && <Bubble x={780} y={900} text={R.bubble} at={b2} tail="right" maxW={420} />}
      </>; break;
    case 'together':
      body = <>
        <Blob x={410} y={baseY} size={290} c={{ mood: 'love', arms: 'hug', ...L }} facing={1} enterAt={0} bounceAt={[b1]} dc="blue" />
        <Blob x={670} y={baseY} size={290} c={{ mood: 'love', arms: 'hug', ...R }} facing={-1} enterAt={3} bounceAt={[b1]} dc="coral" />
        <Prop name={sc.prop ?? 'heart'} x={540} y={900} size={220} at={4} joinAt={b1} />
      </>; break;
    case 'object':
      body = <>
        <Prop name={sc.prop ?? 'star'} x={540} y={1000} size={420} at={4} color={sc.prop && sc.prop.includes('heart') ? undefined : accent} />
        <Blob x={870} y={1560} size={170} c={{ mood: 'surprised', arms: 'up', ...L }} facing={-1} enterAt={8} bounceAt={[b1]} dc="yellow" />
      </>; break;
    case 'text':
      body = <Blob x={540} y={1500} size={220} c={{ mood: 'happy', arms: 'up', ...L }} enterAt={6} bounceAt={[b1]} dc="mint" />;
      break;
    case 'cta': {
      const press = Math.min(18, dur - 12);
      const pr = interpolate(f, [press, press + 4, press + 10], [1, 0.9, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
      body = <>
        <Blob x={540} y={1460} size={300} c={{ mood: 'happy', arms: 'wave', ...L }} enterAt={0} bounceAt={[press]} dc="blue" />
        <div style={{ position: 'absolute', top: 820, width: '100%', display: 'flex', justifyContent: 'center' }}>
          <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 68, color: '#fff', background: accent, padding: '24px 76px', borderRadius: 999, border: `6px solid ${INK}`,
            transform: `scale(${pr})`, boxShadow: '0 12px 0 rgba(30,30,40,0.18)' }}>FOLLOW</div>
        </div>
      </>; break;
    }
    case 'solo':
    default:
      body = <>
        <Blob x={540} y={baseY + 40} size={360} c={L} facing={1} enterAt={0} bounceAt={[b1]} dc="blue" />
        {L.bubble && <Bubble x={540} y={720} text={L.bubble} at={b1} maxW={620} />}
        {sc.prop && <Prop name={sc.prop} x={860} y={980} size={170} at={b1} joinAt={b1 + 10} />}
      </>;
  }
  return <div style={{ ...full, background: bg }}>
    {deco}
    <Title lines={sc.kind === 'cta' ? (sc.title ?? ['Follow for more']) : sc.title} accent={accent} y={sc.kind === 'text' ? 640 : 300} />
    {body}
  </div>;
};
