// Dark tech: a matte embossed dark surface. Every element — icons, logos, numbers, photos,
// diagrams — is pressed into or raised out of the same matte material, with one lime accent. Fast, springy, smooth.
import React from 'react';
import { BRAND, BRAND_URL } from './brand';
import { AbsoluteFill, Img, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

// ── tokens (the website's, scaled up for a 1080 × 1920 video) ──
export const G = {
  bg: '#171C18', hi: '#252A26', lo: '#101211', black: '#0D0F0E',
  ink: '#E9ECE7', soft: '#C5CBC3', sub: '#788078', accent: '#83A94B', glow: '#A6FF4D', onAccent: '#101211',
  rim: 'rgba(233,236,231,0.075)',
};
const D2 = 'rgba(0,0,0,0.85)', D1 = 'rgba(0,0,0,0.78)', L = 'rgba(233,236,231,0.055)';
export const RAISED = `20px 20px 44px ${D2}, -14px -14px 34px ${L}, inset 2px 2px 3px rgba(233,236,231,0.07)`;
export const RAISED_SM = `12px 12px 28px ${D2}, -9px -9px 22px ${L}, inset 2px 2px 2px rgba(233,236,231,0.06)`;
export const WELL = `inset 14px 14px 32px ${D1}, inset -12px -12px 28px ${L}`;
export const PRESSED = `inset 12px 12px 28px ${D1}, inset -9px -9px 22px ${L}`;
const LETTER = '0 -2px 0 rgba(0,0,0,0.85), 0 2px 0 rgba(233,236,231,0.06)';
export const MONO = '"JetBrains Mono", "SF Mono", Menlo, monospace';

// the website font, loaded once from public/grit/fonts
const fontHandle = typeof document !== 'undefined' ? delayRender('grit font') : null;
if (typeof document !== 'undefined') {
  Promise.all([500, 700, 800].map((w) => new FontFace('JetBrains Mono', `url(${staticFile(`grit/fonts/jetbrains-mono-latin-${w}-normal.woff2`)})`,
    { weight: String(w) }).load().then((f) => (document as any).fonts.add(f)))).catch(() => null)
    .finally(() => fontHandle !== null && continueRender(fontHandle));
}

const C = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const pop = (f: number, fps: number, at = 0, damping = 14) => spring({ frame: f - at, fps, config: { damping, stiffness: 190, mass: 0.7 } });
const fade = (f: number, at = 0, len = 7) => interpolate(f, [at, at + len], [0, 1], C);

export type GritItem = { icon?: string; label?: string; mask?: boolean; word?: string };
export type GritScene = {
  layout: 'hook' | 'icons' | 'stat' | 'steps' | 'versus' | 'flow' | 'orbit' | 'image' | 'cta';
  label?: string; lines?: string[]; accent?: string[]; items?: GritItem[];
  value?: number; prefix?: string; suffix?: string; unit?: string; pct?: number;
  left?: GritItem; right?: GritItem; win?: 'left' | 'right'; center?: GritItem; image?: string; url?: string;
};

// ── background: matte gradient, slow drifting dotted grid and two embossed rings (continuous across scenes) ──
export const GritBackground: React.FC = () => {
  const f = useCurrentFrame();
  const drift = (f * 0.35) % 64;
  return (
    <AbsoluteFill style={{ background: 'linear-gradient(150deg, #171C18 0%, #101211 52%, #0D0F0E 100%)' }}>
      <AbsoluteFill style={{ backgroundImage: 'radial-gradient(rgba(233,236,231,0.07) 2px, transparent 2.5px)', backgroundSize: '64px 64px',
        backgroundPosition: `${drift}px ${drift * 0.6}px`, maskImage: 'radial-gradient(ellipse 75% 60% at 50% 45%, black 20%, transparent 85%)',
        WebkitMaskImage: 'radial-gradient(ellipse 75% 60% at 50% 45%, black 20%, transparent 85%)' }} />
      {[{ x: -260, y: 260, r: 520, s: 0.02 }, { x: 720, y: 1300, r: 640, s: -0.015 }].map((o, i) => (
        <div key={i} style={{ position: 'absolute', left: o.x, top: o.y, width: o.r, height: o.r, borderRadius: '50%',
          boxShadow: `inset 10px 10px 30px rgba(0,0,0,0.55), inset -8px -8px 24px rgba(233,236,231,0.035)`,
          transform: `rotate(${f * o.s * 20}deg) translateY(${Math.sin(f / 90 + i) * 14}px)`, opacity: 0.9 }} />
      ))}
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 70% 55% at 50% 40%, rgba(131,169,75,0.07), transparent 70%)' }} />
    </AbsoluteFill>
  );
};

// ── shared pieces ──
const Glyph: React.FC<{ icon?: string; size: number; color?: string }> = ({ icon, size, color = G.glow }) =>
  icon ? <div style={{ width: size, height: size, background: color, WebkitMaskImage: `url(${staticFile(icon)})`, maskImage: `url(${staticFile(icon)})`,
    WebkitMaskSize: 'contain', maskSize: 'contain', WebkitMaskRepeat: 'no-repeat', maskRepeat: 'no-repeat', WebkitMaskPosition: 'center',
    maskPosition: 'center', filter: color === G.glow ? 'drop-shadow(0 0 10px rgba(166,255,77,0.35))' : undefined }} /> : null;

const Tile: React.FC<{ item: GritItem; size: number; at: number; k: number; accentOn?: boolean }> = ({ item, size, at, k, accentOn }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = pop(f, fps, at);
  const press = interpolate(f, [k, k + 5, k + 12], [0, 1, 0], C);
  const on = accentOn && f >= k;
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26, opacity: fade(f, at, 5),
      transform: `translateY(${(1 - s) * 70 + Math.sin((f + at * 7) / 15) * 9}px) scale(${0.7 + 0.3 * s})` }}>
      <div style={{ width: size, height: size, borderRadius: size * 0.28, background: G.bg, border: `2px solid ${G.rim}`,
        boxShadow: press > 0.5 ? PRESSED : RAISED, display: 'flex', alignItems: 'center', justifyContent: 'center',
        transform: `scale(${1 - 0.04 * press})` }}>
        <Glyph icon={item.icon} size={size * 0.46} color={on || !accentOn ? G.glow : G.soft} />
      </div>
      {item.label ? <div style={{ fontFamily: MONO, fontSize: 36, fontWeight: 700, color: G.ink, letterSpacing: '-0.01em',
        textShadow: LETTER, textAlign: 'center', maxWidth: size + 80 }}>{item.label}</div> : null}
    </div>
  );
};

const Pill: React.FC<{ text: string; at?: number }> = ({ text, at = 0 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = pop(f, fps, at, 16);
  return (
    <div style={{ display: 'inline-flex', alignItems: 'center', gap: 16, padding: '16px 30px', borderRadius: 999, background: G.lo,
      border: `2px solid ${G.rim}`, boxShadow: `inset 6px 6px 14px ${D1}, inset -5px -5px 12px ${L}`, opacity: fade(f, at, 6),
      transform: `translateY(${(1 - s) * -30}px)` }}>
      <div style={{ width: 16, height: 16, borderRadius: 8, background: G.glow, boxShadow: '0 0 16px rgba(166,255,77,0.6)' }} />
      <span style={{ fontFamily: MONO, fontSize: 30, fontWeight: 700, color: G.soft, letterSpacing: '0.14em', textTransform: 'uppercase' }}>{text}</span>
    </div>
  );
};

const Headline: React.FC<{ lines: string[]; accent?: string[]; at?: number; size?: number; align?: 'left' | 'center' }> = ({ lines, accent = [], at = 0, size, align = 'left' }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const longest = Math.max(...lines.map((l) => l.length), 1);
  const fs = size ?? (longest <= 9 ? 132 : longest <= 13 ? 108 : longest <= 17 ? 88 : longest <= 22 ? 72 : 60);
  const hot = (w: string) => accent.some((a) => a && w.toLowerCase().replace(/[^a-z0-9%]/g, '') === a.toLowerCase().replace(/[^a-z0-9%]/g, ''));
  let n = 0;
  return (
    <div style={{ textAlign: align, fontFamily: MONO, fontWeight: 800, fontSize: fs, lineHeight: 1.06, letterSpacing: '-0.045em' }}>
      {lines.map((line, i) => (
        <div key={i} style={{ overflow: 'hidden', paddingBottom: fs * 0.08 }}>
          {line.split(' ').map((w, j) => {
            const d = at + (n++) * 2.2;
            const s = pop(f, fps, d, 15);
            const glow = hot(w);
            return (
              <span key={j} style={{ display: 'inline-block', marginRight: fs * 0.28, color: glow ? G.glow : G.ink,
                textShadow: glow ? '0 0 28px rgba(166,255,77,0.35)' : LETTER, opacity: fade(f, d, 4),
                transform: `translateY(${(1 - s) * fs * 0.9}px) rotate(${(1 - s) * 4}deg)` }}>{w}</span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

const Top: React.FC<{ sc: GritScene; at?: number }> = ({ sc, at = 0 }) => (
  <div style={{ position: 'absolute', left: 0, top: 30, width: 856 }}>
    {sc.label ? <div style={{ marginBottom: 34 }}><Pill text={sc.label} at={at} /></div> : null}
    {sc.lines?.length ? <Headline lines={sc.lines} accent={sc.accent} at={at + 3} size={sc.lines.join(' ').length > 30 ? 64 : 80} /> : null}
  </div>
);
const topH = (sc: GritScene) => (sc.label ? 110 : 0) + (sc.lines?.length ? sc.lines.length * (sc.lines.join(' ').length > 30 ? 72 : 90) + 40 : 0);

// ── layouts ──
const Hook: React.FC<{ sc: GritScene; k: number }> = ({ sc }) => (
  <AbsoluteFill style={{ justifyContent: 'center' }}>
    <div style={{ position: 'absolute', top: 360, left: 0, width: 856 }}>
      {sc.label ? <div style={{ marginBottom: 46 }}><Pill text={sc.label} /></div> : null}
      <Headline lines={sc.lines ?? ['']} accent={sc.accent} at={2} />
    </div>
  </AbsoluteFill>
);

const Icons: React.FC<{ sc: GritScene; k: number; beats?: (number | undefined)[] }> = ({ sc, k, beats = [] }) => {
  const items = (sc.items ?? []).slice(0, 4);
  const size = items.length <= 1 ? 340 : items.length === 2 ? 290 : items.length === 3 ? 230 : 190;
  const top = Math.max(topH(sc) + 80, items.length <= 1 ? 480 : 520);
  return (
    <AbsoluteFill>
      <Top sc={sc} />
      <div style={{ position: 'absolute', top, left: 0, width: 856, display: 'flex', justifyContent: 'center', gap: items.length > 3 ? 28 : 44, flexWrap: 'wrap' }}>
        {items.map((it, i) => { const at = beats[i] ?? 6 + i * 4; return <Tile key={i} item={it} size={size} at={at} k={at + 6} accentOn={items.length > 1} />; })}
      </div>
    </AbsoluteFill>
  );
};

const Stat: React.FC<{ sc: GritScene; k: number }> = ({ sc, k }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const target = sc.value ?? 0;
  const t = interpolate(f, [Math.max(4, k - 6), Math.max(4, k - 6) + 22], [0, 1], { ...C, easing: (x) => 1 - Math.pow(1 - x, 4) });
  const v = target * t;
  const txt = (Math.abs(target) >= 100 ? Math.round(v).toLocaleString('en-US') : (Math.round(v * 10) / 10).toString());
  const pct = Math.min(1, Math.max(0, sc.pct ?? 0.78)) * t;
  const s = pop(f, fps, 2, 16);
  const R = 300, CIRC = 2 * Math.PI * (R - 40);
  const top = Math.max(topH(sc) + 40, 360);
  return (
    <AbsoluteFill>
      <Top sc={sc} />
      <div style={{ position: 'absolute', left: (856 - R * 2) / 2, top, width: R * 2, height: R * 2, borderRadius: '50%', background: G.bg,
        border: `2px solid ${G.rim}`, boxShadow: RAISED, transform: `scale(${0.75 + 0.25 * s})`, opacity: fade(f, 0, 5) }}>
        <div style={{ position: 'absolute', inset: 34, borderRadius: '50%', background: G.lo, boxShadow: WELL }} />
        <svg width={R * 2} height={R * 2} style={{ position: 'absolute', left: 0, top: 0, transform: 'rotate(-90deg)' }}>
          <circle cx={R} cy={R} r={R - 40} fill="none" stroke={G.glow} strokeWidth={14} strokeLinecap="round"
            strokeDasharray={CIRC} strokeDashoffset={CIRC * (1 - pct)} style={{ filter: 'drop-shadow(0 0 10px rgba(166,255,77,0.5))' }} />
        </svg>
        <div style={{ position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
          <div style={{ fontFamily: MONO, fontWeight: 800, fontSize: txt.length > 6 ? 104 : 148, color: G.ink, letterSpacing: '-0.05em', textShadow: LETTER }}>
            {sc.prefix ?? ''}{txt}<span style={{ color: G.glow }}>{sc.suffix ?? ''}</span>
          </div>
          {sc.unit ? <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 36, color: G.sub, letterSpacing: '0.1em', textTransform: 'uppercase', marginTop: 6 }}>{sc.unit}</div> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Steps: React.FC<{ sc: GritScene; k: number; beats?: (number | undefined)[] }> = ({ sc, k, beats = [] }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const items = (sc.items ?? []).slice(0, 4);
  const top = Math.max(topH(sc) + 50, 340);
  return (
    <AbsoluteFill>
      <Top sc={sc} />
      {items.map((it, i) => {
        const at = beats[i] ?? 6 + i * 6;
        const s = pop(f, fps, at, 16);
        const done = f >= at + 8;
        return (
          <div key={i} style={{ position: 'absolute', left: 0, top: top + i * 200, width: 856, height: 160, borderRadius: 44, background: G.bg,
            border: `2px solid ${G.rim}`, boxShadow: RAISED_SM, display: 'flex', alignItems: 'center', gap: 32, padding: '0 36px',
            opacity: fade(f, at, 5), transform: `translateX(${(1 - s) * 160}px)` }}>
            <div style={{ width: 92, height: 92, borderRadius: 30, background: done ? G.accent : G.lo, boxShadow: done ? RAISED_SM : WELL,
              display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONO, fontSize: 40, fontWeight: 800,
              color: done ? G.onAccent : G.sub }}>{it.icon ? <Glyph icon={it.icon} size={50} color={done ? G.onAccent : G.sub} /> : i + 1}</div>
            <div style={{ fontFamily: MONO, fontSize: (it.label ?? '').length > 22 ? 38 : 46, fontWeight: 700, color: G.ink, textShadow: LETTER }}>{it.label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const Versus: React.FC<{ sc: GritScene; k: number; beats?: (number | undefined)[] }> = ({ sc, k, beats = [] }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const sides = [sc.left ?? {}, sc.right ?? {}];
  const top = Math.max(topH(sc) + 60, 420);
  const won = f >= k;
  return (
    <AbsoluteFill>
      <Top sc={sc} />
      {sides.map((it, i) => {
        const at = beats[i] ?? 4 + i * 5;
        const s = pop(f, fps, at, 15);
        const winner = won && sc.win === (i ? 'right' : 'left');
        return (
          <div key={i} style={{ position: 'absolute', top, left: i ? 452 : 0, width: 404, height: 560, borderRadius: 56, background: G.bg,
            border: `2px solid ${winner ? 'rgba(166,255,77,0.35)' : G.rim}`, boxShadow: winner ? `${RAISED}, 0 0 60px rgba(166,255,77,0.18)` : RAISED,
            display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 40,
            opacity: fade(f, at, 5) * (won && sc.win && !winner ? 0.55 : 1), transform: `translateX(${(1 - s) * (i ? 200 : -200)}px) translateY(${Math.sin((f + i * 20) / 18) * 8}px)` }}>
            <div style={{ width: 200, height: 200, borderRadius: 60, background: G.lo, boxShadow: WELL, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <Glyph icon={it.icon} size={110} color={winner || !sc.win ? G.glow : G.soft} />
            </div>
            <div style={{ fontFamily: MONO, fontSize: (it.label ?? '').length > 12 ? 38 : 48, fontWeight: 800, color: G.ink, textAlign: 'center', padding: '0 20px', textShadow: LETTER }}>{it.label}</div>
          </div>
        );
      })}
      <div style={{ position: 'absolute', top: top + 230, left: 368, width: 120, height: 120, borderRadius: 60, background: G.bg, border: `2px solid ${G.rim}`,
        boxShadow: RAISED_SM, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: MONO, fontWeight: 800, fontSize: 38, color: G.glow,
        opacity: fade(f, 10, 5), transform: `scale(${pop(f, fps, 10)})` }}>VS</div>
    </AbsoluteFill>
  );
};

const Flow: React.FC<{ sc: GritScene; k: number; dur: number; beats?: (number | undefined)[] }> = ({ sc, k, dur, beats = [] }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const items = (sc.items ?? []).slice(0, 4);
  const n = Math.max(2, items.length);
  const top = Math.max(topH(sc) + 40, 340);
  const gap = Math.min(250, (1080 - top) / n);
  const pos = items.map((_, i) => ({ x: 60, y: top + i * gap }));  // one clean column: nodes on the left, labels to the right
  const draw = interpolate(f, [6, Math.max(14, Math.min(dur - 8, k + 10))], [0, 1], { ...C, easing: (x) => 1 - Math.pow(1 - x, 3) });
  const pulse = ((f * 1.4) % 100) / 100;
  return (
    <AbsoluteFill>
      <Top sc={sc} />
      <svg width={856} height={1320} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        {pos.slice(1).map((p, i) => {
          const a = pos[i], len = Math.hypot(p.x - a.x, p.y - a.y);
          const seg = Math.min(1, Math.max(0, draw * (n - 1) - i));
          return (
            <g key={i}>
              <line x1={a.x + 88} y1={a.y + 88} x2={p.x + 88} y2={p.y + 88} stroke="rgba(0,0,0,0.6)" strokeWidth={14} strokeLinecap="round" />
              <line x1={a.x + 88} y1={a.y + 88} x2={p.x + 88} y2={p.y + 88} stroke={G.glow} strokeWidth={6} strokeLinecap="round"
                strokeDasharray={len} strokeDashoffset={len * (1 - seg)} style={{ filter: 'drop-shadow(0 0 8px rgba(166,255,77,0.6))' }} />
              {seg >= 1 ? <circle cx={a.x + 88 + (p.x - a.x) * pulse} cy={a.y + 88 + (p.y - a.y) * pulse} r={10} fill={G.glow} /> : null}
            </g>
          );
        })}
      </svg>
      {items.map((it, i) => {
        const at = beats[i] ?? 4 + i * ((Math.max(14, k) - 4) / n);
        const s = pop(f, fps, at, 14);
        const lit = draw * (n - 1) >= i - 0.05;
        return (
          <div key={i} style={{ position: 'absolute', left: pos[i].x, top: pos[i].y, display: 'flex', alignItems: 'center', gap: 40,
            flexDirection: 'row', opacity: fade(f, at, 5), transform: `translateX(${(1 - s) * -60}px) scale(${0.7 + 0.3 * s})`, transformOrigin: '88px 88px' }}>
            <div style={{ width: 176, height: 176, borderRadius: 88, background: G.bg, border: `2px solid ${G.rim}`, boxShadow: RAISED_SM,
              display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <div style={{ width: 128, height: 128, borderRadius: 64, background: G.lo, boxShadow: WELL, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <Glyph icon={it.icon} size={70} color={lit ? G.glow : G.sub} />
              </div>
            </div>
            <div style={{ fontFamily: MONO, fontSize: (it.label ?? '').length > 14 ? 46 : 56, fontWeight: 800, color: lit ? G.ink : G.sub, maxWidth: 560, textShadow: LETTER }}>{it.label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const Orbit: React.FC<{ sc: GritScene; k: number; beats?: (number | undefined)[] }> = ({ sc, k, beats = [] }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const items = (sc.items ?? []).slice(0, 6);
  const cx = 428, cy = Math.max(topH(sc) + 380, 700), R = 330;
  const s = pop(f, fps, 2, 15);
  const rot = f * 0.5;
  return (
    <AbsoluteFill>
      <Top sc={sc} />
      <div style={{ position: 'absolute', left: cx - R, top: cy - R, width: R * 2, height: R * 2, borderRadius: '50%', boxShadow: `inset 8px 8px 22px rgba(0,0,0,0.6), inset -6px -6px 18px ${L}`,
        opacity: fade(f, 0, 8), transform: `scale(${0.8 + 0.2 * s})` }} />
      <div style={{ position: 'absolute', left: cx - 130, top: cy - 130, width: 260, height: 260, borderRadius: 130, background: G.bg, border: `2px solid ${G.rim}`,
        boxShadow: f >= k ? `${RAISED}, 0 0 80px rgba(166,255,77,0.22)` : RAISED, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
        transform: `scale(${s})` }}>
        <Glyph icon={sc.center?.icon} size={110} />
        {sc.center?.label ? <div style={{ fontFamily: MONO, fontSize: 30, fontWeight: 800, color: G.ink, marginTop: 10 }}>{sc.center.label}</div> : null}
      </div>
      {items.map((it, i) => {
        const a = ((360 / items.length) * i + rot - 90) * (Math.PI / 180);
        const at = beats[i] ?? 6 + i * 3;
        const p = pop(f, fps, at, 14);
        return (
          <div key={i} style={{ position: 'absolute', left: cx + Math.cos(a) * R * p - 70, top: cy + Math.sin(a) * R * p - 70, width: 140, height: 140,
            borderRadius: 42, background: G.bg, border: `2px solid ${G.rim}`, boxShadow: RAISED_SM, display: 'flex', alignItems: 'center', justifyContent: 'center',
            opacity: fade(f, at, 5) }}>
            <Glyph icon={it.icon} size={70} color={G.soft} />
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const Photo: React.FC<{ sc: GritScene; dur: number }> = ({ sc, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = pop(f, fps, 2, 16);
  const top = Math.max(topH(sc) + 40, 300);
  const h = Math.min(980, 1100 - top);
  return (
    <AbsoluteFill>
      <Top sc={sc} />
      <div style={{ position: 'absolute', left: 0, top, width: 856, height: h, borderRadius: 60, background: G.lo, boxShadow: WELL, padding: 26,
        opacity: fade(f, 0, 6), transform: `translateY(${(1 - s) * 120}px)` }}>
        <div style={{ width: '100%', height: '100%', borderRadius: 40, overflow: 'hidden', boxShadow: RAISED_SM }}>
          {sc.image ? <Img src={staticFile(sc.image)} style={{ width: '100%', height: '100%', objectFit: 'cover',
            filter: 'saturate(0.55) contrast(1.08) brightness(0.86)', transform: `scale(${interpolate(f, [0, dur], [1.06, 1.14], C)})` }} /> : null}
          <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(23,28,24,0) 55%, rgba(16,18,17,0.65) 100%), rgba(23,34,24,0.16)', mixBlendMode: 'multiply' }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Cta: React.FC<{ sc: GritScene; k: number; dur: number }> = ({ sc, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const press = Math.min(20, dur - 14);
  const p = interpolate(f, [press, press + 5, press + 12], [0, 1, 0.3], C);
  const s = pop(f, fps, 6, 15);
  return (
    <AbsoluteFill>
      <div style={{ position: 'absolute', top: 300, left: 0, width: 856 }}>
        <Headline lines={sc.lines?.length ? sc.lines : (BRAND ? ['Follow', BRAND] : ['Follow for more'])} accent={sc.accent?.length ? sc.accent : (BRAND ? [BRAND] : [])} at={0} align="center" />
      </div>
      <div style={{ position: 'absolute', top: 760, left: 128, width: 600, height: 170, borderRadius: 85, background: p > 0.5 ? G.accent : G.bg,
        border: `2px solid ${G.rim}`, boxShadow: p > 0.5 ? PRESSED : `${RAISED}, 0 0 50px rgba(166,255,77,0.15)`, display: 'flex', alignItems: 'center',
        justifyContent: 'center', gap: 22, opacity: fade(f, 6, 6), transform: `scale(${(0.8 + 0.2 * s) * (1 - 0.04 * p)})` }}>
        <div style={{ width: 22, height: 22, borderRadius: 11, background: p > 0.5 ? G.onAccent : G.glow, boxShadow: p > 0.5 ? 'none' : '0 0 18px rgba(166,255,77,0.7)' }} />
        <span style={{ fontFamily: MONO, fontSize: 54, fontWeight: 800, color: p > 0.5 ? G.onAccent : G.ink, letterSpacing: '-0.02em' }}>{sc.url ?? (BRAND_URL || BRAND)}</span>
      </div>
      <div style={{ position: 'absolute', top: 990, left: 0, width: 856, textAlign: 'center', fontFamily: MONO, fontSize: 32, fontWeight: 700, color: G.sub,
        letterSpacing: '0.16em', opacity: fade(f, 14, 8) }}>{''}</div>
    </AbsoluteFill>
  );
};

export const GritBody: React.FC<{ sc: GritScene; dur: number; k: number; beats?: (number | undefined)[] }> = ({ sc, dur, k, beats }) => {
  switch (sc.layout) {
    case 'icons': return <Icons sc={sc} k={k} beats={beats} />;
    case 'stat': return <Stat sc={sc} k={k} />;
    case 'steps': return <Steps sc={sc} k={k} beats={beats} />;
    case 'versus': return <Versus sc={sc} k={k} beats={beats} />;
    case 'flow': return <Flow sc={sc} k={k} dur={dur} beats={beats} />;
    case 'orbit': return <Orbit sc={sc} k={k} beats={beats} />;
    case 'image': return <Photo sc={sc} dur={dur} />;
    case 'cta': return <Cta sc={sc} k={k} dur={dur} />;
    case 'hook': default: return <Hook sc={sc} k={k} />;
  }
};

// ── word-by-word captions, 3 words at a time, the spoken word lit in lime (always moving with the voice) ──
export const GritCaptions: React.FC<{ words: { w: string; f: number }[]; hideFrom?: number }> = ({ words, hideFrom = 1e9 }) => {
  const f = useCurrentFrame();
  if (f >= hideFrom || !words.length) return null;
  const groups: { w: string; f: number }[][] = [];
  words.forEach((w, i) => { if (i % 3 === 0) groups.push([]); groups[groups.length - 1].push(w); });
  const gi = groups.findIndex((g, i) => f >= g[0].f - 2 && (i === groups.length - 1 || f < groups[i + 1][0].f - 2));
  if (gi < 0) return null;
  const g = groups[gi];
  const t = interpolate(f, [g[0].f - 2, g[0].f + 3], [0, 1], C);
  return (
    <div style={{ position: 'absolute', left: 0, top: 1395, width: 1080, display: 'flex', justifyContent: 'center', pointerEvents: 'none' }}>
      <div style={{ display: 'flex', gap: 26, padding: '18px 34px', borderRadius: 28, background: 'rgba(16,18,17,0.72)', border: `2px solid ${G.rim}`,
        boxShadow: RAISED_SM, opacity: t, transform: `translateY(${(1 - t) * 24}px) scale(${0.94 + 0.06 * t})` }}>
        {g.map((w, i) => {
          const on = f >= w.f - 2 && (i === g.length - 1 || f < g[i + 1].f - 2);
          return <span key={i} style={{ fontFamily: MONO, fontWeight: 800, fontSize: 56, letterSpacing: '-0.02em', color: on ? G.glow : G.ink,
            textShadow: on ? '0 0 18px rgba(166,255,77,0.45)' : LETTER, transform: `scale(${on ? 1.08 : 1})`, display: 'inline-block', margin: on ? '0 6px' : 0 }}>{w.w}</span>;
        })}
      </div>
    </div>
  );
};
