// Formats — ready-made animated video designs for businesses and creators (core/formats.py plans them):
//   selling:  promo · sale · beforeafter · menu · property · review · event · hiring
//   creators: top5 · howto · versus · myth · podcast · roundup
//   motion:   appshow · datastory · diagram · boldtype · particles · liquid · terminal · beat · parallax · newsflash
// One scene per spoken line: head, sub, num, icon (+ svg), part, rank, img. Every design lays itself out for the frame
// (vertical, square or wide) from one unit `u`. Music, sound effects and captions follow the owner's style settings.
import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig,
  continueRender, delayRender } from 'remotion';
import { BRAND, BRAND_LOGO } from './brand';

export type FmtBeat = { head: string; sub: string; num: string; icon: string; svg: string; part: string; rank: number; cta: boolean; img?: string };
export type FmtLine = FmtBeat & { i: number; say: string; sf: number; ef: number; from: number; to: number };
export type FmtSet = { accent?: string; bg?: string; ink?: string; size?: string; pace?: string; music?: string; music_vol?: number;
  captions?: boolean; currency?: string; badge?: string; layout?: string; wave?: string; chart?: string; wipe?: string };
export type FmtInfo = { look: string; title: string; g: Record<string, any>; set: FmtSet; env?: number[] };
type Word = { w: string; f: number };

const fontHandle = typeof document !== 'undefined' ? delayRender('format fonts') : null;
if (typeof document !== 'undefined') {
  const faces = [
    ...[400, 500, 600, 700, 800].map((w) => new FontFace('Inter', `url(${staticFile(`build/fonts/inter-latin-${w}-normal.woff2`)})`, { weight: String(w) })),
    new FontFace('Anton', `url(${staticFile('story/fonts/anton-latin-400-normal.woff2')})`, { weight: '400' }),
    ...[500, 700].map((w) => new FontFace('JetBrains Mono', `url(${staticFile(`grit/fonts/jetbrains-mono-latin-${w}-normal.woff2`)})`, { weight: String(w) })),
  ];
  Promise.all(faces.map((f) => f.load().then((x) => (document as any).fonts.add(x)))).catch(() => null)
    .finally(() => fontHandle !== null && continueRender(fontHandle));
}

const SANS = 'Inter, -apple-system, "Segoe UI", Roboto, sans-serif';
const BOLD = 'Anton, Impact, "Arial Narrow", sans-serif';
const MONO = '"JetBrains Mono", Menlo, monospace';
const SERIF = 'Georgia, "Times New Roman", serif';
const CL = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const EASE = Easing.bezier(0.16, 1, 0.3, 1);
const hash = (s: string) => [...(s || 'x')].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 9973, 7);
const rnd = (k: number) => { const x = Math.sin(k * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const hexA = (hex: string, a: number) => { const n = parseInt((hex || '#888888').slice(1), 16); return `rgba(${n >> 16},${(n >> 8) & 255},${n & 255},${a})`; };
const shade = (hex: string, k: number) => { const n = parseInt((hex || '#888888').slice(1), 16); const f = (v: number) => Math.max(0, Math.min(255, Math.round(v * k)));
  return '#' + [n >> 16, (n >> 8) & 255, n & 255].map((v) => f(v).toString(16).padStart(2, '0')).join(''); };
const light = (hex: string) => { const n = parseInt((hex || '#000000').slice(1), 16); return ((n >> 16) * 299 + ((n >> 8) & 255) * 587 + (n & 255) * 114) / 1000 > 150; };

// ── each look's own palette (the owner's settings override bg/ink/accent) ──
const PAL: Record<string, { bg: string; ink: string; accent: string; sub?: string }> = {
  promo: { bg: '#141018', ink: '#FFFFFF', accent: '#FF5A36' }, sale: { bg: '#0F0F12', ink: '#FFFFFF', accent: '#FF2E63' },
  beforeafter: { bg: '#0E1116', ink: '#FFFFFF', accent: '#2EC4B6' }, menu: { bg: '#15120E', ink: '#F5EBDD', accent: '#E9B44C' },
  property: { bg: '#0B1220', ink: '#FFFFFF', accent: '#3A86FF' }, review: { bg: '#FFF8EE', ink: '#1D1D1F', accent: '#FFB703' },
  event: { bg: '#140B2E', ink: '#FFFFFF', accent: '#8338EC' }, hiring: { bg: '#08201A', ink: '#FFFFFF', accent: '#06D6A0' },
  top5: { bg: '#0D0D12', ink: '#FFFFFF', accent: '#F72585' }, howto: { bg: '#F4F6FB', ink: '#10131A', accent: '#4361EE' },
  versus: { bg: '#0D0D12', ink: '#FFFFFF', accent: '#FF006E' }, myth: { bg: '#101014', ink: '#FFFFFF', accent: '#2EC4B6' },
  podcast: { bg: '#130B26', ink: '#FFFFFF', accent: '#7B61FF' }, roundup: { bg: '#F2F1EE', ink: '#111111', accent: '#E63946' },
  appshow: { bg: '#0A0A18', ink: '#FFFFFF', accent: '#5B5BFF' }, datastory: { bg: '#061922', ink: '#EAF7FB', accent: '#00B4D8' },
  diagram: { bg: '#0D1918', ink: '#EAF5F3', accent: '#2A9D8F' }, boldtype: { bg: '#0A0A0A', ink: '#FFFFFF', accent: '#FFFFFF' },
  particles: { bg: '#02040A', ink: '#FFFFFF', accent: '#7DF9FF' }, liquid: { bg: '#FFF0F6', ink: '#1B1020', accent: '#FF7AB6' },
  terminal: { bg: '#090C0A', ink: '#D7FFE3', accent: '#3DDC84' }, beat: { bg: '#09090B', ink: '#FFFFFF', accent: '#FFD60A' },
  parallax: { bg: '#0B0B0C', ink: '#FFFFFF', accent: '#FFB86B' }, newsflash: { bg: '#0A0F1E', ink: '#FFFFFF', accent: '#E10600' },
};
// a sound for each part of each look (files made by scripts/make_sounds.py)
const SFX: Record<string, Record<string, string> | string> = {
  promo: { hook: 'whoosh', feature: 'pop2', price: 'cash', cta: 'success' }, sale: { hook: 'boom', discount: 'cash', item: 'pop2', deadline: 'tick_tock', cta: 'success' },
  beforeafter: { before: 'whoosh_low', after: 'sparkle', result: 'success', cta: 'success' }, menu: { intro: 'chime', item: 'tap', cta: 'ding' },
  property: { intro: 'whoosh_low', feature: 'pop2', price: 'cash', location: 'thud', cta: 'ding' }, review: { intro: 'chime', quote: 'pop2', rating: 'sparkle', cta: 'ding' },
  event: { what: 'rise_short', date: 'thud', place: 'pop2', detail: 'tap', cta: 'success' }, hiring: { hook: 'boom', role: 'whip', perk: 'pop2', apply: 'success' },
  top5: { intro: 'rise_short', rank: 'thud', cta: 'success' }, howto: { intro: 'chime', step: 'pop2', tip: 'ding', cta: 'success' },
  versus: { intro: 'boom', a: 'whip', b: 'whip', verdict: 'success', cta: 'ding' }, myth: { intro: 'whoosh', myth: 'buzz', fact: 'ding', cta: 'success' },
  podcast: '', roundup: { intro: 'notify', story: 'swipe', cta: 'ding' }, appshow: { hook: 'whoosh', screen: 'swipe', feature: 'tap', cta: 'success' },
  datastory: { intro: 'whoosh_low', stat: 'blip', compare: 'blip', cta: 'ding' }, diagram: { intro: 'whoosh_low', node: 'pop2', result: 'success', cta: 'ding' },
  boldtype: 'thud', particles: 'sparkle', liquid: 'whoosh_low', terminal: { intro: 'notify', command: 'type', result: 'blip', cta: 'success' },
  beat: 'thud', parallax: 'whoosh_low', newsflash: { headline: 'glitch', detail: 'swipe', quote: 'pop2', cta: 'ding' },
};

// ── shared pieces ──
type Ctx = { W: number; H: number; u: number; land: boolean; sq: boolean; P: { bg: string; ink: string; accent: string }; set: FmtSet; g: Record<string, any>;
  pace: number; n: number; lines: FmtLine[]; info: FmtInfo; words: Word[] };
const C = React.createContext<Ctx>(null as any);
const useC = () => React.useContext(C);

const spr = (t: number, pace: number, delay = 0, damping = 15) =>
  spring({ frame: t - delay, fps: 30, config: { damping, mass: 0.6 / pace, stiffness: 120 * pace } });

// rises into place with a little blur
const Rise: React.FC<{ t: number; d?: number; y?: number; style?: React.CSSProperties; children: React.ReactNode }> = ({ t, d = 0, y = 40, style, children }) => {
  const { u, pace } = useC(); const p = spr(t, pace, d);
  return <div style={{ opacity: Math.min(1, p * 1.4), transform: `translateY(${(1 - p) * y * u}px)`, filter: `blur(${(1 - Math.min(1, p)) * 8}px)`, ...style }}>{children}</div>;
};
// words land one by one
const Words: React.FC<{ text: string; t: number; d?: number; gap?: number; style?: React.CSSProperties; hi?: string; hiColor?: string }> = ({ text, t, d = 0, gap = 3, style, hi, hiColor }) => {
  const { u, pace } = useC();
  const ws = (text || '').split(/\s+/).filter(Boolean);
  return <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: (style?.textAlign as any) === 'left' ? 'flex-start' : 'center', columnGap: '0.26em', rowGap: '0.06em', ...style }}>
    {ws.map((w, k) => { const p = spr(t, pace, d + k * gap, 13);
      const isHi = hi && w.toLowerCase().replace(/\W/g, '') && hi.toLowerCase().includes(w.toLowerCase().replace(/\W/g, ''));
      return <span key={k} style={{ display: 'inline-block', opacity: Math.min(1, p * 1.5), transform: `translateY(${(1 - p) * 0.45}em) scale(${0.9 + 0.1 * p})`,
        filter: `blur(${(1 - Math.min(1, p)) * 6 * u}px)`, color: isHi ? hiColor : undefined }}>{w}</span>; })}
  </div>;
};
// a number that counts up to what's written ("$49", "30%", "4.9")
const Count: React.FC<{ value: string; t: number; d?: number; style?: React.CSSProperties }> = ({ value, t, d = 0, style }) => {
  const { pace } = useC();
  const m = /(\d[\d,]*\.?\d*)/.exec(value || '');
  if (!m) return <span style={style}>{value}</span>;
  const target = parseFloat(m[1].replace(/,/g, ''));
  const dec = (m[1].split('.')[1] || '').length;
  const p = interpolate(t - d, [0, 26 / pace], [0, 1], { ...CL, easing: EASE });
  const v = (target * p).toFixed(dec);
  const shown = m[1].includes(',') ? Number(v).toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec }) : v;
  return <span style={{ fontVariantNumeric: 'tabular-nums', ...style }}>{value.slice(0, m.index)}{shown}{value.slice(m.index + m[1].length)}</span>;
};
// a Lucide icon drawn stroke by stroke
const Icon: React.FC<{ svg: string; size: number; color: string; t: number; d?: number; width?: number }> = ({ svg, size, color, t, d = 0, width = 1.8 }) => {
  const { pace } = useC();
  const p = interpolate(t - d, [0, 22 / pace], [0, 1], { ...CL, easing: EASE });
  if (!svg) return <div style={{ width: size, height: size }} />;
  return <svg viewBox="0 0 24 24" width={size} height={size} fill="none" stroke={color} strokeWidth={width} strokeLinecap="round" strokeLinejoin="round"
    style={{ strokeDasharray: 1, strokeDashoffset: 1 - p, overflow: 'visible' } as any} dangerouslySetInnerHTML={{ __html: svg }} />;
};
// a photo with a slow camera move
const Pic: React.FC<{ src: string; t: number; dur: number; style?: React.CSSProperties; zoom?: number; pan?: number; grade?: string }> = ({ src, t, dur, style, zoom = 0.12, pan = 0, grade }) => {
  const k = interpolate(t, [0, Math.max(30, dur)], [0, 1], CL);
  return <div style={{ overflow: 'hidden', position: 'relative', ...style }}>
    <Img src={staticFile(src)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover',
      transform: `scale(${1.04 + zoom * k}) translateX(${pan * k}%)`, filter: grade }} />
  </div>;
};
const Grain: React.FC<{ o?: number }> = ({ o = 0.06 }) => (
  <AbsoluteFill style={{ backgroundImage: `url(${staticFile('grain.png')})`, backgroundSize: '512px 512px', opacity: o, mixBlendMode: 'overlay', pointerEvents: 'none' }} />
);
const Btn: React.FC<{ text: string; t: number; d?: number; bg: string; ink: string }> = ({ text, t, d = 0, bg, ink }) => {
  const { u, pace } = useC(); const p = spr(t, pace, d, 11);
  const pulse = 1 + 0.035 * Math.sin((t - d) / 5) * Math.min(1, Math.max(0, (t - d - 20) / 10));
  return <div style={{ display: 'inline-flex', alignItems: 'center', gap: 18 * u, padding: `${30 * u}px ${62 * u}px`, borderRadius: 999, background: bg, color: ink,
    fontFamily: SANS, fontWeight: 800, fontSize: 52 * u, transform: `scale(${(0.6 + 0.4 * p) * pulse})`, opacity: Math.min(1, p * 1.4),
    boxShadow: `0 ${20 * u}px ${60 * u}px ${hexA(bg, 0.45)}` }}>{text}<span style={{ fontSize: 46 * u }}>→</span></div>;
};
const Logo: React.FC<{ size: number; style?: React.CSSProperties }> = ({ size, style }) => BRAND_LOGO ? (
  <div style={{ width: size, height: size, borderRadius: size * 0.22, background: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', ...style }}>
    <Img src={staticFile(BRAND_LOGO)} style={{ maxWidth: size * 0.78, maxHeight: size * 0.78, objectFit: 'contain' }} />
  </div>) : null;
const ctaText = (g: Record<string, any>, L: FmtLine, dflt: string) => (g.cta || (L.cta ? L.head : '') || dflt).replace(/[.!]+$/, '');
const money = (s: string, cur?: string) => { const v = (s || '').trim().replace(/[.,;:!]+$/, ''); if (!v || !cur) return v; return /^[\d.,]+$/.test(v) ? `${cur} ${v}` : v; };

// ── captions under any look (setting) ──
const Captions: React.FC<{ L: FmtLine; color: string; hi: string; bg?: string }> = ({ L, color, hi, bg }) => {
  const { u, words, H, land } = useC(); const f = useCurrentFrame();
  const ws = words.filter((w) => w.f >= L.from - 2 && w.f < L.to);
  if (!ws.length) return null;
  const cur = ws.filter((w) => w.f <= f).length - 1;
  const start = Math.max(0, Math.floor(Math.max(0, cur) / 5) * 5), group = ws.slice(start, start + 5);
  return <div style={{ position: 'absolute', left: 0, right: 0, bottom: (land ? 60 : 170) * u, display: 'flex', justifyContent: 'center', pointerEvents: 'none' }}>
    <div style={{ padding: `${12 * u}px ${22 * u}px`, borderRadius: 18 * u, background: bg ?? 'rgba(0,0,0,0.45)', fontFamily: SANS, fontWeight: 800,
      fontSize: 50 * u, color, maxWidth: '86%', textAlign: 'center', lineHeight: 1.15 }}>
      {group.map((w, k) => <span key={k} style={{ color: start + k === cur ? hi : color, marginRight: '0.25em' }}>{w.w}</span>)}
    </div>
    {void H}
  </div>;
};

// ── the looks: one component per look; each gets the line and its local frame ──
type SP = { L: FmtLine; t: number; dur: number; k: number };

const Promo: React.FC<SP> = ({ L, t, dur }) => {
  const { u, land, P, g, set, pace } = useC(); const f = useCurrentFrame();
  const price = money(L.part === 'price' ? (L.num || g.price) : g.price, set.currency);
  const float = Math.sin(f / 22) * 14 * u, tilt = Math.sin(f / 40) * 4;
  const card = (
    <div style={{ position: 'relative', width: land ? 620 * u : 720 * u, height: land ? 620 * u : 720 * u, transform: `translateY(${float}px) rotate(${tilt}deg) scale(${0.85 + 0.15 * spr(t, pace, 0)})` }}>
      <div style={{ position: 'absolute', inset: -40 * u, borderRadius: '50%', background: `radial-gradient(circle, ${hexA(P.accent, 0.55)}, transparent 65%)` }} />
      {L.img ? <Pic src={L.img} t={t} dur={dur} style={{ position: 'absolute', inset: 0, borderRadius: 60 * u, boxShadow: `0 ${50 * u}px ${110 * u}px rgba(0,0,0,0.55)` }} />
        : <div style={{ position: 'absolute', inset: 0, borderRadius: 60 * u, background: `linear-gradient(145deg, ${P.accent}, ${shade(P.accent, 0.55)})`, display: 'flex', alignItems: 'center', justifyContent: 'center',
          boxShadow: `0 ${50 * u}px ${110 * u}px rgba(0,0,0,0.55)` }}><Icon svg={L.svg} size={330 * u} color="#fff" t={t} d={4} width={1.4} /></div>}
      {price && (L.part === 'price' || L.part === 'cta') ? <div style={{ position: 'absolute', right: -40 * u, top: -30 * u, width: 250 * u, height: 250 * u, borderRadius: '50%',
        background: '#FFE14D', color: '#141018', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontWeight: 900,
        transform: `rotate(${-12 + (1 - spr(t, pace, 6, 9)) * 90}deg) scale(${spr(t, pace, 6, 9)})`, boxShadow: `0 ${20 * u}px ${40 * u}px rgba(0,0,0,0.35)` }}>
        {g.old_price ? <span style={{ fontSize: 34 * u, textDecoration: 'line-through', opacity: 0.6 }}>{money(g.old_price, set.currency)}</span> : null}
        <Count value={price} t={t} d={8} style={{ fontSize: (price.length > 6 ? 54 : 70) * u }} /></div> : null}
    </div>);
  const words = (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: land ? 'flex-start' : 'center', gap: 22 * u, maxWidth: land ? 760 * u : 940 * u }}>
      {L.part === 'feature' ? <Rise t={t}><div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 30 * u, letterSpacing: 6 * u, color: P.accent, textTransform: 'uppercase' }}>✦ {g.item || 'Why you\'ll love it'}</div></Rise> : null}
      <Words text={L.cta ? ctaText(g, L, 'Shop now') : L.head} t={t} d={3} style={{ fontFamily: SANS, fontWeight: 900, fontSize: (L.part === 'hook' ? 96 : 84) * u, lineHeight: 1.02, color: P.ink, textAlign: land ? 'left' : 'center', letterSpacing: -2 * u }} hi={g.item} hiColor={P.accent} />
      {L.sub && !L.cta ? <Rise t={t} d={10}><div style={{ fontFamily: SANS, fontSize: 40 * u, color: hexA(P.ink, 0.72), textAlign: land ? 'left' : 'center' }}>{L.sub}</div></Rise> : null}
      {L.cta ? <Btn text={ctaText(g, L, 'Shop now')} t={t} d={10} bg={P.accent} ink="#fff" /> : null}
    </div>);
  return <AbsoluteFill style={{ display: 'flex', flexDirection: land ? 'row' : 'column', alignItems: 'center', justifyContent: 'center', gap: (land ? 90 : 80) * u }}>
    {land ? <>{words}{card}</> : <>{card}{words}</>}
  </AbsoluteFill>;
};

const Sale: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g, set, pace } = useC(); const f = useCurrentFrame();
  const disc = g.discount || (L.num && /%/.test(L.num) ? L.num : '');
  const big = L.part === 'discount' || L.part === 'hook' ? (disc ? disc.replace(/\s/g, '') : 'SALE') : L.part === 'deadline' ? '' : '';
  const shake = L.part === 'hook' ? Math.sin(t * 2.2) * Math.max(0, 8 - t) * u : 0;
  const badge = set.badge || 'burst';
  const pts = Array.from({ length: 24 }, (_, i) => { const a = (i / 24) * Math.PI * 2, r = i % 2 ? 0.82 : 1; return `${50 + Math.cos(a) * 50 * r}% ${50 + Math.sin(a) * 50 * r}%`; }).join(',');
  const left = 7 - Math.floor(f / 300); void left;
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: land ? 'row' : 'column', gap: 60 * u, transform: `translateX(${shake}px)` }}>
    {big ? <div style={{ position: 'relative', width: 640 * u, height: 640 * u, display: 'flex', alignItems: 'center', justifyContent: 'center',
      transform: `rotate(${-8 + f * (badge === 'burst' ? 0.15 : 0)}deg) scale(${spr(t, pace, 0, 9)})` }}>
      <div style={{ position: 'absolute', inset: 0, background: P.accent, clipPath: badge === 'burst' ? `polygon(${pts})` : badge === 'circle' ? 'circle(50%)' : 'polygon(0 18%,82% 18%,100% 50%,82% 82%,0 82%)',
        boxShadow: `0 0 ${80 * u}px ${hexA(P.accent, 0.5)}` }} />
      <div style={{ position: 'relative', textAlign: 'center', fontFamily: BOLD, color: '#fff', lineHeight: 0.9, transform: `rotate(${8 - f * (badge === 'burst' ? 0.15 : 0)}deg)` }}>
        <div style={{ fontSize: (big.length > 4 ? 170 : 220) * u }}>{big}</div>{disc && big !== 'SALE' ? <div style={{ fontSize: 90 * u }}>OFF</div> : null}
      </div></div> : null}
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: land ? 'flex-start' : 'center', gap: 26 * u, maxWidth: (big && land ? 820 : 960) * u }}>
      {L.part === 'deadline' ? <Rise t={t}><div style={{ display: 'flex', gap: 16 * u }}>{['DAYS', 'HRS', 'MIN', 'SEC'].map((lab, k) => {
        const v = [2, 14, 59 - Math.floor(f / 30) % 60, 59 - Math.floor(f) % 60][k] ?? 0;
        return <div key={k} style={{ width: 150 * u, padding: `${18 * u}px 0`, borderRadius: 22 * u, background: '#1E1E24', textAlign: 'center', boxShadow: `inset 0 0 0 ${2 * u}px ${hexA(P.accent, 0.6)}` }}>
          <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 70 * u, color: '#fff' }}>{String(Math.max(0, v)).padStart(2, '0')}</div>
          <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 22 * u, color: P.accent, letterSpacing: 3 * u }}>{lab}</div></div>; })}</div></Rise> : null}
      <Words text={L.cta ? ctaText(g, L, 'Grab it now') : L.head} t={t} d={4} style={{ fontFamily: BOLD, fontSize: (big ? 92 : 120) * u, color: P.ink, textTransform: 'uppercase', lineHeight: 1, textAlign: land ? 'left' : 'center' }} />
      {L.part === 'item' && (L.num || g.price) ? <Rise t={t} d={8}><div style={{ fontFamily: SANS, fontWeight: 900, fontSize: 80 * u, color: '#FFE14D' }}>
        {g.old_price ? <span style={{ fontSize: 50 * u, color: hexA(P.ink, 0.5), textDecoration: 'line-through', marginRight: 22 * u }}>{money(g.old_price, set.currency)}</span> : null}
        <Count value={money(L.num || g.price, set.currency)} t={t} d={10} /></div></Rise> : null}
      {L.sub && !L.cta ? <Rise t={t} d={10}><div style={{ fontFamily: SANS, fontSize: 40 * u, color: hexA(P.ink, 0.75) }}>{L.sub}</div></Rise> : null}
      {L.cta ? <Btn text={ctaText(g, L, 'Shop the sale')} t={t} d={8} bg={P.accent} ink="#fff" /> : null}
      {g.date && L.part !== 'deadline' ? <Rise t={t} d={14}><div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 32 * u, color: P.accent, letterSpacing: 4 * u, textTransform: 'uppercase' }}>Ends {g.date}</div></Rise> : null}
    </div>
  </AbsoluteFill>;
};
const SaleBack: React.FC = () => { const { P, W, H } = useC(); const f = useCurrentFrame();
  return <AbsoluteFill style={{ background: `repeating-linear-gradient(-45deg, ${P.bg} 0 60px, ${shade(P.bg, 1.6)} 60px 120px)`, backgroundPosition: `${(f * 3) % 170}px 0`,
    opacity: 1 }}><AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, ${hexA(P.accent, 0.25)}, transparent 60%)` }} />{void W}{void H}</AbsoluteFill>; };

const BeforeAfter: React.FC<SP> = ({ L, t, dur }) => {
  const { u, land, P, lines, set, pace } = useC();
  const before = lines.find((x) => x.part === 'before' && x.img), after = [...lines].reverse().find((x) => x.part === 'after' && x.img);
  const after2 = after && before && after.img === before.img ? undefined : after;
  const isAfter = L.part !== 'before';
  const p = isAfter ? interpolate(t, [4, 34 / pace], [0, 1], { ...CL, easing: EASE }) : 0;
  const wipe = set.wipe || 'slider';
  const box = { width: land ? 1000 * u : 940 * u, height: land ? 760 * u : 980 * u };
  const side = (img: string | undefined, label: string, grey: boolean) => (
    <div style={{ position: 'absolute', inset: 0 }}>
      {img ? <Pic src={img} t={t} dur={dur} zoom={0.06} style={{ position: 'absolute', inset: 0 }} grade={grey ? 'grayscale(0.85) brightness(0.8)' : 'saturate(1.2)'} />
        : <div style={{ position: 'absolute', inset: 0, background: grey ? 'linear-gradient(160deg,#3a3d44,#22252b)' : `linear-gradient(160deg, ${P.accent}, ${shade(P.accent, 0.5)})`,
          display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Icon svg={L.svg} size={300 * u} color="#fff" t={t + 30} width={1.3} /></div>}
      <div style={{ position: 'absolute', top: 28 * u, [label === 'BEFORE' ? 'left' : 'right']: 28 * u, padding: `${10 * u}px ${22 * u}px`, borderRadius: 999,
        background: label === 'BEFORE' ? 'rgba(0,0,0,0.6)' : P.accent, color: '#fff', fontFamily: SANS, fontWeight: 800, fontSize: 28 * u, letterSpacing: 4 * u } as any}>{label}</div>
    </div>);
  const cut = wipe === 'split' ? 50 : 100 - p * 100;
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: land ? 'row' : 'column', gap: 54 * u }}>
    <div style={{ position: 'relative', ...box, borderRadius: 44 * u, overflow: 'hidden', boxShadow: `0 ${40 * u}px ${90 * u}px rgba(0,0,0,0.5)`,
      transform: `scale(${0.92 + 0.08 * spr(t, pace, 0)})` }}>
      {side(after2?.img || (isAfter ? L.img : undefined), 'AFTER', false)}
      <div style={{ position: 'absolute', inset: 0, clipPath: wipe === 'wipe' ? `inset(0 ${100 - cut}% 0 0)` : `inset(0 ${100 - cut}% 0 0)` }}>{side(before?.img || (!isAfter ? L.img : undefined), 'BEFORE', true)}</div>
      {wipe !== 'wipe' ? <div style={{ position: 'absolute', top: 0, bottom: 0, left: `${cut}%`, width: 6 * u, marginLeft: -3 * u, background: '#fff', boxShadow: '0 0 20px rgba(0,0,0,0.4)' }}>
        <div style={{ position: 'absolute', top: '50%', left: '50%', width: 86 * u, height: 86 * u, marginLeft: -43 * u, marginTop: -43 * u, borderRadius: '50%', background: '#fff',
          display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 40 * u, color: '#111', fontWeight: 900 }}>⇆</div></div> : null}
    </div>
    <div style={{ maxWidth: (land ? 640 : 940) * u, display: 'flex', flexDirection: 'column', gap: 18 * u, alignItems: land ? 'flex-start' : 'center' }}>
      <Words text={L.head} t={t} d={6} style={{ fontFamily: SANS, fontWeight: 900, fontSize: 74 * u, color: P.ink, lineHeight: 1.05, textAlign: land ? 'left' : 'center' }} />
      {L.sub ? <Rise t={t} d={12}><div style={{ fontFamily: SANS, fontSize: 38 * u, color: hexA(P.ink, 0.7), textAlign: land ? 'left' : 'center' }}>{L.sub}</div></Rise> : null}
    </div>
  </AbsoluteFill>;
};

const Menu: React.FC<SP> = ({ L, t, k }) => {
  const { u, land, P, g, set, lines, pace } = useC();
  const fromLines = lines.filter((x) => x.part === 'item').map((x) => ({ name: x.head, price: x.num }));
  const items: { name: string; price: string }[] = (g.items && g.items.length ? g.items : fromLines).slice(0, 7)
    .map((it: any) => ({ name: String(it.name || '').replace(/[,–—-]?\s*(?:[A-Z]{3}|[$€£₹])?\s*\d[\d,.]*\s*\.?$/, '').replace(/[,.]+$/, '').trim(), price: it.price }));
  const upto = L.part === 'item' ? Math.max(1, lines.filter((x, j) => x.part === 'item' && j <= k).length) : L.part === 'cta' ? items.length : 0;
  const cards = set.layout === 'cards';
  const pic = lines.find((x) => x.img)?.img;
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: land ? 'row' : 'column', gap: 50 * u }}>
    {pic && land ? <div style={{ width: 640 * u, height: 820 * u, borderRadius: 40 * u, overflow: 'hidden' }}><Pic src={pic} t={t + k * 40} dur={400} style={{ width: '100%', height: '100%' }} /></div> : null}
    <div style={{ width: (land ? 900 : 940) * u, padding: `${56 * u}px ${60 * u}px`, borderRadius: 36 * u, background: hexA('#000000', 0.25), border: `${2 * u}px solid ${hexA(P.accent, 0.5)}`,
      boxShadow: `inset 0 0 0 ${10 * u}px ${hexA(P.bg, 1)}, inset 0 0 0 ${12 * u}px ${hexA(P.accent, 0.35)}` }}>
      <div style={{ textAlign: 'center', fontFamily: SERIF, fontStyle: 'italic', fontSize: 74 * u, color: P.accent }}>{g.item || BRAND || g.title || 'Menu'}</div>
      <div style={{ textAlign: 'center', fontFamily: SANS, fontSize: 26 * u, letterSpacing: 10 * u, color: hexA(P.ink, 0.6), margin: `${10 * u}px 0 ${36 * u}px` }}>— {L.part === 'intro' ? (L.head || 'TODAY').toUpperCase() : 'MENU'} —</div>
      <div style={{ display: cards ? 'grid' : 'flex', gridTemplateColumns: cards ? '1fr 1fr' : undefined, flexDirection: 'column', gap: (cards ? 20 : 26) * u }}>
        {items.map((it, j) => { const on = j < upto, cur = j === upto - 1 && L.part === 'item'; const p = on ? spr(t, pace, j === upto - 1 ? 2 : -30) : 0;
          return <div key={j} style={{ display: 'flex', alignItems: 'baseline', gap: 14 * u, opacity: on ? 0.35 + 0.65 * p : 0.18, transform: `translateX(${(1 - p) * -30 * u}px)`,
            padding: cards ? `${18 * u}px` : 0, borderRadius: 18 * u, background: cards ? hexA(P.ink, cur ? 0.12 : 0.05) : 'transparent' }}>
            <span style={{ fontFamily: SERIF, fontSize: (cur ? 48 : 42) * u, color: cur ? P.accent : P.ink, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{it.name}</span>
            {!cards ? <span style={{ flex: 1, borderBottom: `${3 * u}px dotted ${hexA(P.ink, 0.3)}`, transform: `translateY(-${8 * u}px)` }} /> : null}
            <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40 * u, color: P.ink }}>{money(it.price, set.currency)}</span></div>; })}
      </div>
      {L.cta ? <div style={{ marginTop: 44 * u, display: 'flex', justifyContent: 'center' }}><Btn text={ctaText(g, L, 'Order now')} t={t} d={6} bg={P.accent} ink="#15120E" /></div> : null}
    </div>
  </AbsoluteFill>;
};

const Property: React.FC<SP> = ({ L, t, dur, k }) => {
  const { u, land, P, g, set, pace, W, H } = useC();
  const chips = L.part === 'price' || L.cta ? [] : [L.num].filter(Boolean);
  return <AbsoluteFill>
    {L.img ? <Pic src={L.img} t={t} dur={dur} zoom={0.16} pan={k % 2 ? 3 : -3} style={{ position: 'absolute', inset: 0 }} />
      : <AbsoluteFill style={{ background: `linear-gradient(160deg, ${shade(P.accent, 0.35)}, ${P.bg})` }} />}
    <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(0,0,0,0.35) 0%, transparent 30%, transparent 45%, rgba(0,0,0,0.85) 100%)' }} />
    <div style={{ position: 'absolute', left: 70 * u, right: 70 * u, bottom: (land ? 90 : 260) * u, display: 'flex', flexDirection: 'column', gap: 22 * u }}>
      {L.part === 'location' ? <Rise t={t}><div style={{ display: 'flex', alignItems: 'center', gap: 16 * u }}>
        <div style={{ width: 64 * u, height: 64 * u, borderRadius: '50% 50% 50% 0', transform: `rotate(-45deg) translateY(${(1 - spr(t, pace, 0, 8)) * -200 * u}px)`, background: P.accent, boxShadow: `0 0 0 ${10 * u}px ${hexA(P.accent, 0.3)}` }} />
        <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 40 * u, color: '#fff' }}>{g.place || L.sub || 'Prime location'}</span></div></Rise> : null}
      <Words text={L.head} t={t} d={3} style={{ fontFamily: SANS, fontWeight: 900, fontSize: 86 * u, color: '#fff', textAlign: 'left', lineHeight: 1.02, letterSpacing: -2 * u }} />
      <div style={{ display: 'flex', gap: 14 * u, flexWrap: 'wrap' }}>
        {[...chips, L.part === 'price' || L.cta ? money(L.num || g.price, set.currency) : ''].filter(Boolean).slice(0, 3).map((c, j) =>
          <Rise key={j} t={t} d={10 + j * 4}><div style={{ padding: `${14 * u}px ${26 * u}px`, borderRadius: 999, background: j === 0 && L.part === 'price' ? P.accent : 'rgba(255,255,255,0.16)',
            backdropFilter: 'blur(8px)', fontFamily: SANS, fontWeight: 800, fontSize: 38 * u, color: '#fff' }}>{L.part === 'price' ? <Count value={c} t={t} d={12} /> : c}</div></Rise>)}
      </div>
      {L.sub && L.part !== 'location' ? <Rise t={t} d={12}><div style={{ fontFamily: SANS, fontSize: 36 * u, color: 'rgba(255,255,255,0.8)' }}>{L.sub}</div></Rise> : null}
      {L.cta ? <div><Btn text={ctaText(g, L, 'Book a viewing')} t={t} d={8} bg={P.accent} ink="#fff" /></div> : null}
    </div>
    {void W}{void H}
  </AbsoluteFill>;
};

const Review: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g, pace } = useC();
  const rating = Math.max(1, Math.min(5, Math.round(parseFloat(L.part === 'rating' && L.num ? L.num : g.rating || '5') || 5)));
  const quote = L.part === 'quote' || L.part === 'intro';
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
    <div style={{ width: (land ? 1300 : 920) * u, padding: `${70 * u}px ${70 * u}px`, borderRadius: 48 * u, background: '#fff', boxShadow: `0 ${40 * u}px ${100 * u}px rgba(30,20,0,0.18)`,
      transform: `translateY(${(1 - spr(t, pace, 0)) * 60 * u}px) rotate(${(1 - spr(t, pace, 0)) * -3}deg)`, display: 'flex', flexDirection: 'column', gap: 30 * u }}>
      <div style={{ display: 'flex', gap: 10 * u }}>{Array.from({ length: 5 }, (_, j) => { const p = j < rating ? spr(t, pace, 4 + j * 4, 9) : 0;
        return <svg key={j} viewBox="0 0 24 24" width={70 * u} height={70 * u} style={{ transform: `scale(${0.7 + 0.3 * p}) rotate(${(1 - p) * -40}deg)` }}>
          <path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8L12 17.8 5.8 21l1.2-6.8-5-4.9 6.9-1z" fill={p > 0.5 ? P.accent : '#E6E1D6'} /></svg>; })}</div>
      <div style={{ fontFamily: SERIF, fontSize: 150 * u, lineHeight: 0.5, color: P.accent, height: 60 * u }}>“</div>
      <Words text={quote || L.cta ? L.head : (g.rating ? `Rated ${g.rating} out of 5` : L.head)} t={t} d={6} gap={2} style={{ fontFamily: SERIF, fontSize: 66 * u, lineHeight: 1.15, color: P.ink, textAlign: 'left' }} />
      {L.sub ? <Rise t={t} d={12}><div style={{ fontFamily: SANS, fontSize: 36 * u, color: hexA(P.ink, 0.6) }}>{L.sub}</div></Rise> : null}
      {g.person ? <Rise t={t} d={16}><div style={{ display: 'flex', alignItems: 'center', gap: 18 * u }}>
        <div style={{ width: 70 * u, height: 70 * u, borderRadius: '50%', background: P.accent, color: '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 34 * u }}>{g.person[0]}</div>
        <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 36 * u, color: P.ink }}>{g.person}</span></div></Rise> : null}
      {L.cta ? <div><Btn text={ctaText(g, L, 'Order today')} t={t} d={10} bg={P.accent} ink="#1D1D1F" /></div> : null}
    </div>
  </AbsoluteFill>;
};

const Event: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g, pace } = useC(); const f = useCurrentFrame();
  const date = (g.date || L.num || '').trim();
  const parts = date.match(/(\d{1,2})/) ? { d: date.match(/(\d{1,2})/)![1], m: (date.replace(/\d+(st|nd|rd|th)?/i, '').trim() || 'SOON').slice(0, 3).toUpperCase() } : { d: '★', m: (date || 'SOON').slice(0, 9).toUpperCase() };
  const flip = spr(t, pace, 0, 12);
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: land ? 'row' : 'column', gap: 70 * u }}>
    <div style={{ perspective: 1200 * u }}><div style={{ width: 420 * u, borderRadius: 40 * u, overflow: 'hidden', background: '#fff', boxShadow: `0 ${40 * u}px ${100 * u}px rgba(0,0,0,0.45)`,
      transform: `rotateX(${(1 - flip) * 90}deg) rotateZ(${Math.sin(f / 30) * 2}deg)`, transformOrigin: 'top' }}>
      <div style={{ background: P.accent, padding: `${22 * u}px 0`, textAlign: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 54 * u, color: '#fff', letterSpacing: 6 * u }}>{parts.m}</div>
      <div style={{ textAlign: 'center', fontFamily: SANS, fontWeight: 900, fontSize: 230 * u, color: '#15112A', lineHeight: 1.15 }}>{parts.d}</div>
    </div></div>
    <div style={{ display: 'flex', flexDirection: 'column', gap: 24 * u, alignItems: land ? 'flex-start' : 'center', maxWidth: (land ? 820 : 940) * u }}>
      <Rise t={t}><div style={{ fontFamily: SANS, fontWeight: 700, fontSize: 30 * u, letterSpacing: 8 * u, color: P.accent, textTransform: 'uppercase' }}>{L.part === 'cta' ? 'Save your spot' : L.part === 'place' ? '📍 Where' : L.part === 'date' ? '🗓 When' : 'You\'re invited'}</div></Rise>
      <Words text={L.cta ? ctaText(g, L, 'Book now') : L.part === 'place' && g.place ? g.place : L.head} t={t} d={4} style={{ fontFamily: SANS, fontWeight: 900, fontSize: 90 * u, color: P.ink, lineHeight: 1.02, textAlign: land ? 'left' : 'center' }} />
      {L.sub && !L.cta ? <Rise t={t} d={10}><div style={{ fontFamily: SANS, fontSize: 38 * u, color: hexA(P.ink, 0.75), textAlign: land ? 'left' : 'center' }}>{L.sub}</div></Rise> : null}
      {L.cta ? <Btn text={ctaText(g, L, 'Book now')} t={t} d={8} bg={P.accent} ink="#fff" /> : null}
    </div>
  </AbsoluteFill>;
};

const Hiring: React.FC<SP> = ({ L, t, k }) => {
  const { u, land, P, g, lines, pace } = useC();
  const perks = lines.filter((x, j) => x.part === 'perk' && j <= k);
  return <AbsoluteFill style={{ alignItems: land ? 'flex-start' : 'center', justifyContent: 'center', padding: `0 ${90 * u}px`, flexDirection: 'column', gap: 34 * u }}>
    <div style={{ fontFamily: BOLD, fontSize: (land ? 150 : 170) * u, lineHeight: 0.9, color: P.ink, textTransform: 'uppercase', textAlign: land ? 'left' : 'center' }}>
      {['We\'re', 'hiring'].map((w, j) => { const p = spr(t + (k > 0 ? 40 : 0), pace, j * 4, 10);
        return <div key={j} style={{ transform: `translateX(${(1 - p) * (j ? 1 : -1) * 300 * u}px)`, color: j ? P.accent : P.ink, opacity: p }}>{w}</div>; })}
    </div>
    {L.part !== 'hook' ? <Words text={L.part === 'role' ? (g.item || L.head) : L.cta || L.part === 'apply' ? ctaText(g, L, 'Apply now') : L.head} t={t} d={2}
      style={{ fontFamily: SANS, fontWeight: 800, fontSize: 64 * u, color: P.ink, textAlign: land ? 'left' : 'center' }} /> : L.sub ? <Rise t={t} d={10}><div style={{ fontFamily: SANS, fontSize: 44 * u, color: hexA(P.ink, 0.8) }}>{L.sub || L.head}</div></Rise> : null}
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 16 * u, justifyContent: land ? 'flex-start' : 'center', maxWidth: 980 * u }}>
      {perks.map((x, j) => <Rise key={j} t={x === L ? t : 60} d={x === L ? 6 : 0}><div style={{ display: 'flex', alignItems: 'center', gap: 12 * u, padding: `${16 * u}px ${26 * u}px`, borderRadius: 999,
        background: hexA(P.accent, x === L ? 0.95 : 0.18), color: x === L ? '#04140F' : P.ink, fontFamily: SANS, fontWeight: 700, fontSize: 34 * u }}>
        <Icon svg={x.svg} size={38 * u} color={x === L ? '#04140F' : P.accent} t={x === L ? t : 60} />{x.head}</div></Rise>)}
    </div>
    {L.part === 'apply' || L.cta ? <Btn text={ctaText(g, L, 'Apply now')} t={t} d={10} bg={P.accent} ink="#04140F" /> : null}
  </AbsoluteFill>;
};

const Top5: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g, pace } = useC(); const f = useCurrentFrame();
  const r = L.rank || 0;
  const p = spr(t, pace, 0, 10);
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: land ? 'row' : 'column', gap: 30 * u }}>
    {r ? <div style={{ position: 'relative', fontFamily: BOLD, fontSize: (land ? 620 : 560) * u, lineHeight: 0.8, color: 'transparent', WebkitTextStroke: `${6 * u}px ${P.accent}`,
      transform: `perspective(${1200 * u}px) rotateY(${(1 - p) * 90}deg) scale(${0.8 + 0.2 * p})` }}>
      <span style={{ position: 'absolute', left: 0, top: 0, color: P.accent, clipPath: `inset(${100 - interpolate(t, [6, 30], [0, 100], CL)}% 0 0 0)` }}>{r}</span>{r}
      <span style={{ position: 'absolute', left: '-0.35em', top: '0.02em', fontSize: '0.3em', color: P.ink, WebkitTextStroke: '0' as any }}>#</span></div>
      : <Rise t={t}><div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 34 * u, letterSpacing: 10 * u, color: P.accent }}>{L.cta ? 'THAT\'S THE LIST' : 'THE COUNTDOWN'}</div></Rise>}
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20 * u, alignItems: land ? 'flex-start' : 'center', maxWidth: (land ? 820 : 960) * u }}>
      <Words text={L.cta ? ctaText(g, L, 'Follow for more') : L.head} t={t} d={6} style={{ fontFamily: SANS, fontWeight: 900, fontSize: (r ? 84 : 100) * u, color: P.ink, textTransform: r ? 'none' : 'uppercase', lineHeight: 1.03, textAlign: land ? 'left' : 'center', letterSpacing: -1.5 * u }} />
      {L.sub ? <Rise t={t} d={12}><div style={{ fontFamily: SANS, fontSize: 40 * u, color: hexA(P.ink, 0.7), textAlign: land ? 'left' : 'center' }}>{L.sub}</div></Rise> : null}
    </div>
    <div style={{ position: 'absolute', top: 60 * u, left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: 14 * u }}>
      {[5, 4, 3, 2, 1].map((n) => <div key={n} style={{ width: 54 * u, height: 8 * u, borderRadius: 9, background: r && n >= r ? P.accent : hexA(P.ink, 0.18) }} />)}
    </div>
    {void f}
  </AbsoluteFill>;
};

const HowTo: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g, lines, pace } = useC();
  const steps = lines.filter((x) => x.part === 'step').length || 1;
  const r = L.rank || 0;
  const p = spr(t, pace, 0, 12);
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: land ? 'row' : 'column', gap: 60 * u }}>
    <div style={{ position: 'relative', width: 520 * u, height: 520 * u, borderRadius: '50%', background: '#fff', boxShadow: `0 ${30 * u}px ${80 * u}px ${hexA(P.accent, 0.25)}`,
      display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${0.8 + 0.2 * p})` }}>
      {L.img ? <Pic src={L.img} t={t} dur={200} style={{ position: 'absolute', inset: 14 * u, borderRadius: '50%' }} /> : <Icon svg={L.svg} size={260 * u} color={P.accent} t={t} d={4} width={1.6} />}
      {r ? <div style={{ position: 'absolute', left: -10 * u, top: -10 * u, width: 150 * u, height: 150 * u, borderRadius: '50%', background: P.accent, color: '#fff', display: 'flex',
        alignItems: 'center', justifyContent: 'center', fontFamily: SANS, fontWeight: 900, fontSize: 80 * u, transform: `scale(${spr(t, pace, 4, 9)})` }}>{r}</div> : null}
    </div>
    <div style={{ display: 'flex', flexDirection: 'column', gap: 22 * u, alignItems: land ? 'flex-start' : 'center', maxWidth: (land ? 860 : 940) * u }}>
      <Rise t={t}><div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 30 * u, letterSpacing: 6 * u, color: P.accent }}>{r ? `STEP ${r} OF ${steps}` : L.part === 'tip' ? '💡 PRO TIP' : L.cta ? 'YOU\'RE DONE' : 'HOW TO'}</div></Rise>
      <Words text={L.cta ? ctaText(g, L, 'Save this for later') : L.head} t={t} d={4} style={{ fontFamily: SANS, fontWeight: 900, fontSize: 84 * u, color: P.ink, lineHeight: 1.04, textAlign: land ? 'left' : 'center', letterSpacing: -1.5 * u }} />
      {L.sub ? <Rise t={t} d={10}><div style={{ fontFamily: SANS, fontSize: 40 * u, color: hexA(P.ink, 0.65), textAlign: land ? 'left' : 'center' }}>{L.sub}</div></Rise> : null}
    </div>
    <div style={{ position: 'absolute', left: 80 * u, right: 80 * u, bottom: 80 * u, height: 14 * u, borderRadius: 9, background: hexA(P.ink, 0.1) }}>
      <div style={{ height: '100%', borderRadius: 9, background: P.accent, width: `${interpolate(t, [0, 20], [Math.max(0, (r - 1) / steps), (r || (L.cta ? steps : 0)) / steps], CL) * 100}%` }} /></div>
  </AbsoluteFill>;
};

const Versus: React.FC<SP> = ({ L, t, k }) => {
  const { u, land, P, g, lines, pace } = useC();
  const A = g.a || 'This', B = g.b || 'That';
  const ca = P.accent, cb = '#3A86FF';
  const pts = (side: string) => lines.filter((x, j) => x.part === side && j <= k);
  const verdict = L.part === 'verdict' || L.cta;
  const winner = verdict ? (new RegExp(`\\b${(B || '').split(' ')[0]}\\b`, 'i').test(L.say) && !new RegExp(`\\b${(A || '').split(' ')[0]}\\b`, 'i').test(L.say) ? 'b' : 'a') : '';
  const col = (side: 'a' | 'b', name: string, c: string) => (
    <div style={{ flex: 1, position: 'relative', background: `linear-gradient(${land ? 180 : 160}deg, ${shade(c, 0.9)}, ${shade(c, 0.45)})`, display: 'flex', flexDirection: 'column',
      alignItems: 'center', justifyContent: 'center', gap: 22 * u, padding: 40 * u, opacity: verdict && winner && winner !== side ? 0.35 : 1 }}>
      {winner === side ? <div style={{ fontSize: 120 * u, transform: `translateY(${(1 - spr(t, pace, 6, 8)) * -200 * u}px)` }}>👑</div> : null}
      <div style={{ fontFamily: BOLD, fontSize: 110 * u, color: '#fff', textTransform: 'uppercase', textAlign: 'center', lineHeight: 0.95 }}>{name}</div>
      {pts(side).slice(-3).map((x, j, arr) => <div key={j} style={{ fontFamily: SANS, fontWeight: 700, fontSize: 36 * u, color: '#fff', background: 'rgba(0,0,0,0.22)', borderRadius: 18 * u,
        padding: `${12 * u}px ${20 * u}px`, textAlign: 'center', maxWidth: '92%', opacity: j === arr.length - 1 && x === L ? spr(t, pace, 2) : 0.85,
        transform: `scale(${j === arr.length - 1 && x === L ? 0.8 + 0.2 * spr(t, pace, 2) : 1})` }}>{x.head}</div>)}
    </div>);
  return <AbsoluteFill style={{ flexDirection: land ? 'row' : 'column' }}>
    {col('a', A, ca)}{col('b', B, cb)}
    <div style={{ position: 'absolute', left: '50%', top: '50%', width: 200 * u, height: 200 * u, marginLeft: -100 * u, marginTop: -100 * u, borderRadius: '50%', background: '#fff', color: '#111',
      display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: BOLD, fontSize: 100 * u, boxShadow: '0 20px 60px rgba(0,0,0,0.45)',
      transform: `scale(${L.part === 'intro' ? spr(t, pace, 4, 8) : 1}) rotate(${L.part === 'intro' ? (1 - spr(t, pace, 4, 8)) * 180 : 0}deg)` }}>VS</div>
    {verdict ? <div style={{ position: 'absolute', left: 0, right: 0, bottom: 120 * u, display: 'flex', justifyContent: 'center' }}>
      <Rise t={t} d={4}><div style={{ padding: `${20 * u}px ${36 * u}px`, borderRadius: 24 * u, background: '#fff', color: '#111', fontFamily: SANS, fontWeight: 900, fontSize: 52 * u, maxWidth: 900 * u, textAlign: 'center' }}>
        {L.cta ? ctaText(g, L, 'Follow for more') : L.head}</div></Rise></div> : null}
    {L.part === 'intro' ? <div style={{ position: 'absolute', left: 0, right: 0, top: 120 * u, display: 'flex', justifyContent: 'center' }}>
      <Words text={L.head} t={t} d={8} style={{ fontFamily: SANS, fontWeight: 900, fontSize: 60 * u, color: '#fff', maxWidth: 900 * u, textShadow: '0 6px 30px rgba(0,0,0,0.4)' }} /></div> : null}
  </AbsoluteFill>;
};

const Myth: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g, pace } = useC();
  const isMyth = L.part === 'myth', isFact = L.part === 'fact';
  const c = isMyth ? '#FF3B30' : isFact ? '#30D158' : P.accent;
  const stamp = spr(t, pace, 2, 9);
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 50 * u, padding: `0 ${80 * u}px` }}>
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 40%, ${hexA(c, 0.22)}, transparent 60%)` }} />
    {isMyth || isFact ? <div style={{ display: 'flex', alignItems: 'center', gap: 22 * u, padding: `${18 * u}px ${46 * u}px`, border: `${10 * u}px solid ${c}`, borderRadius: 24 * u,
      color: c, fontFamily: BOLD, fontSize: 150 * u, letterSpacing: 8 * u, transform: `rotate(${isMyth ? -8 : 6}deg) scale(${2.2 - 1.2 * stamp})`, opacity: Math.min(1, stamp * 1.5) }}>
      {isMyth ? '✕ MYTH' : '✓ FACT'}</div> : <Rise t={t}><div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 36 * u, letterSpacing: 10 * u, color: P.accent }}>{L.cta ? 'NOW YOU KNOW' : 'MYTH OR FACT?'}</div></Rise>}
    <Words text={L.cta ? ctaText(g, L, 'Follow for more') : L.head} t={t} d={10} style={{ fontFamily: SANS, fontWeight: 900, fontSize: (land ? 84 : 88) * u, color: P.ink, lineHeight: 1.05,
      textDecoration: isMyth && t > 28 ? `line-through ${hexA(c, 0.8)}` : 'none', maxWidth: 1100 * u }} />
    {L.sub ? <Rise t={t} d={16}><div style={{ fontFamily: SANS, fontSize: 40 * u, color: hexA(P.ink, 0.72), textAlign: 'center', maxWidth: 1000 * u }}>{L.sub}</div></Rise> : null}
  </AbsoluteFill>;
};

const Podcast: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g, set, info } = useC(); const f = useCurrentFrame();
  const env = info.env || [];
  const lvl = (k: number) => (env[Math.max(0, Math.min(env.length - 1, f - k))] ?? 30 + 30 * Math.sin((f - k) / 3)) / 100;
  const wave = set.wave || 'bars';
  const N = land ? 64 : 42;
  const waveEl = wave === 'circle'
    ? <div style={{ position: 'relative', width: 560 * u, height: 560 * u }}>{Array.from({ length: 60 }, (_, j) => { const a = (j / 60) * 360, h = 30 + lvl(j % 12) * 120 * (0.6 + 0.4 * rnd(j));
      return <div key={j} style={{ position: 'absolute', left: '50%', top: '50%', width: 8 * u, height: h * u, background: P.accent, borderRadius: 9, transformOrigin: `50% 0`, transform: `rotate(${a}deg) translate(-50%, ${190 * u}px)` }} />; })}
      <div style={{ position: 'absolute', inset: 150 * u, borderRadius: '50%', background: `linear-gradient(145deg, ${P.accent}, ${shade(P.accent, 0.5)})`, display: 'flex', alignItems: 'center', justifyContent: 'center',
        transform: `scale(${1 + lvl(0) * 0.06})` }}>{BRAND_LOGO ? <Logo size={170 * u} /> : <span style={{ fontFamily: SANS, fontWeight: 900, fontSize: 90 * u, color: '#fff' }}>🎙</span>}</div></div>
    : wave === 'line'
      ? <svg width={940 * u} height={260 * u} viewBox="0 0 940 260"><path d={Array.from({ length: 95 }, (_, j) => `${j ? 'L' : 'M'}${j * 10},${130 + Math.sin(j / 3 + f / 4) * lvl(j % 20) * 110 * Math.sin((j / 94) * Math.PI)}`).join(' ')} stroke={P.accent} strokeWidth={6} fill="none" strokeLinecap="round" /></svg>
      : <div style={{ display: 'flex', alignItems: 'center', gap: 8 * u, height: 260 * u }}>{Array.from({ length: N }, (_, j) => { const mid = 1 - Math.abs(j - N / 2) / (N / 2);
        return <div key={j} style={{ width: 12 * u, height: (16 + lvl(Math.abs(j - N / 2)) * 240 * (0.35 + 0.65 * mid) * (0.7 + 0.3 * rnd(j))) * u, borderRadius: 9, background: `linear-gradient(${P.accent}, ${shade(P.accent, 1.4)})` }} />; })}</div>;
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 60 * u }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 20 * u, padding: `${14 * u}px ${28 * u}px`, borderRadius: 999, background: hexA(P.ink, 0.08), border: `${2 * u}px solid ${hexA(P.ink, 0.15)}` }}>
      <span style={{ width: 18 * u, height: 18 * u, borderRadius: '50%', background: '#FF3B30', opacity: 0.5 + 0.5 * Math.abs(Math.sin(f / 10)) }} />
      <span style={{ fontFamily: SANS, fontWeight: 800, fontSize: 30 * u, color: P.ink, letterSpacing: 3 * u }}>{(g.item || BRAND || 'THE PODCAST').toUpperCase()}</span></div>
    {waveEl}
    {!set.captions ? <Words text={L.head} t={t} d={2} style={{ fontFamily: SANS, fontWeight: 900, fontSize: (land ? 72 : 80) * u, color: P.ink, maxWidth: 1000 * u, lineHeight: 1.05 }} /> : null}
  </AbsoluteFill>;
};

const Roundup: React.FC<SP> = ({ L, t, k }) => {
  const { u, land, P, g, lines, pace } = useC(); const f = useCurrentFrame();
  const total = lines.filter((x) => x.part === 'story').length;
  const date = new Date().toLocaleDateString('en-GB', { day: 'numeric', month: 'short' });
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
    <div style={{ position: 'absolute', top: 70 * u, left: 70 * u, right: 70 * u, display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', borderBottom: `${6 * u}px solid ${P.ink}`, paddingBottom: 14 * u }}>
      <span style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 70 * u, color: P.ink }}>This Week</span>
      <span style={{ fontFamily: SANS, fontWeight: 700, fontSize: 30 * u, color: P.accent }}>{date}</span></div>
    <div style={{ position: 'relative', width: (land ? 1400 : 930) * u, height: (land ? 600 : 1050) * u }}>
      {lines.slice(0, k + 1).filter((x) => x.part === 'story' || x === L).slice(-3).map((x, j, arr) => { const top = j === arr.length - 1; const p = top ? spr(t, pace, 0, 14) : 1;
        const back = arr.length - 1 - j;
        return <div key={x.i} style={{ position: 'absolute', inset: 0, borderRadius: 30 * u, background: '#fff', boxShadow: `0 ${20 * u}px ${60 * u}px rgba(0,0,0,0.12)`, overflow: 'hidden',
          transform: `translateY(${back * -36 * u + (1 - p) * 900 * u}px) scale(${1 - back * 0.05}) rotate(${top ? (1 - p) * 6 : 0}deg)`, opacity: back > 1 ? 0.5 : 1,
          display: 'flex', flexDirection: land ? 'row' : 'column' }}>
          {x.img ? <Pic src={x.img} t={t} dur={200} style={{ flex: land ? '0 0 46%' : '0 0 48%' }} /> : <div style={{ flex: land ? '0 0 30%' : '0 0 36%', background: `linear-gradient(135deg, ${P.accent}, ${shade(P.accent, 0.6)})`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Icon svg={x.svg} size={200 * u} color="#fff" t={top ? t : 99} /></div>}
          <div style={{ padding: 48 * u, display: 'flex', flexDirection: 'column', gap: 20 * u, justifyContent: 'center' }}>
            <span style={{ fontFamily: SANS, fontWeight: 800, fontSize: 28 * u, color: P.accent, letterSpacing: 4 * u }}>{x.part === 'story' ? `STORY ${x.rank} / ${total}` : x.cta ? 'THAT\'S A WRAP' : 'THE ROUNDUP'}</span>
            <span style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 64 * u, color: P.ink, lineHeight: 1.08 }}>{x.cta ? ctaText(g, x, 'Follow for next week') : x.head}</span>
            {x.sub ? <span style={{ fontFamily: SANS, fontSize: 34 * u, color: hexA(P.ink, 0.65) }}>{x.sub}</span> : null}</div></div>; })}
    </div>
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 60 * u, height: 70 * u, background: P.ink, display: 'flex', alignItems: 'center', overflow: 'hidden' }}>
      <div style={{ whiteSpace: 'nowrap', fontFamily: SANS, fontWeight: 700, fontSize: 32 * u, color: '#fff', transform: `translateX(${-(f * 4) % 2000}px)` }}>
        {Array.from({ length: 4 }, () => lines.filter((x) => x.part === 'story').map((x) => `  ●  ${x.head}`).join('')).join('')}</div></div>
  </AbsoluteFill>;
};

const AppShow: React.FC<SP> = ({ L, t, dur, k }) => {
  const { u, land: wide, sq, P, g, pace, H } = useC(); const f = useCurrentFrame();
  const land = wide || sq;
  const rot = Math.sin(f / 45) * 14 + (1 - spr(t, pace, 0, 18)) * (k % 2 ? 40 : -40);
  const tap = (t % 45) / 45;
  const phoneW = Math.min((land ? 470 : 560) * u, (H * (land ? 0.8 : 0.56)) / 2.05), phoneH = phoneW * 2.05;
  const screen = (
    <div style={{ position: 'absolute', inset: 16 * u, borderRadius: 60 * u, overflow: 'hidden', background: '#F7F7FB' }}>
      {L.img ? <Pic src={L.img} t={t} dur={dur} zoom={0} style={{ position: 'absolute', inset: 0, transform: `translateY(${-interpolate(t, [10, 80], [0, 12], CL)}%)` }} /> : <>
        <div style={{ height: 210 * u, background: `linear-gradient(135deg, ${P.accent}, ${shade(P.accent, 0.6)})`, padding: `${80 * u}px ${30 * u}px 0`, fontFamily: SANS, fontWeight: 800, fontSize: 40 * u, color: '#fff' }}>{g.item || BRAND || 'Your app'}</div>
        <div style={{ padding: 26 * u, display: 'flex', flexDirection: 'column', gap: 18 * u, transform: `translateY(${-interpolate(t, [20, 90], [0, 120], CL) * u}px)` }}>
          <div style={{ borderRadius: 26 * u, background: '#fff', padding: 26 * u, boxShadow: '0 6px 20px rgba(0,0,0,0.08)', display: 'flex', gap: 18 * u, alignItems: 'center' }}>
            <div style={{ width: 90 * u, height: 90 * u, borderRadius: 22 * u, background: hexA(P.accent, 0.12), display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Icon svg={L.svg} size={56 * u} color={P.accent} t={t} /></div>
            <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 30 * u, color: '#111', lineHeight: 1.15 }}>{L.head}</div></div>
          {[0, 1, 2, 3].map((j) => <div key={j} style={{ height: 96 * u, borderRadius: 22 * u, background: '#fff', boxShadow: '0 4px 14px rgba(0,0,0,0.05)', display: 'flex', alignItems: 'center', gap: 16 * u, padding: `0 ${22 * u}px` }}>
            <div style={{ width: 52 * u, height: 52 * u, borderRadius: '50%', background: hexA(P.accent, 0.2 + j * 0.15) }} />
            <div style={{ flex: 1 }}><div style={{ height: 14 * u, width: `${70 - j * 12}%`, borderRadius: 9, background: '#DADBE6' }} /><div style={{ height: 12 * u, width: '40%', borderRadius: 9, background: '#ECEDF3', marginTop: 10 * u }} /></div></div>)}
        </div></>}
      <div style={{ position: 'absolute', left: '62%', top: '58%', width: 90 * u, height: 90 * u, marginLeft: -45 * u, marginTop: -45 * u, borderRadius: '50%', border: `${4 * u}px solid ${P.accent}`,
        transform: `scale(${0.4 + tap * 1.2})`, opacity: t > 20 ? 1 - tap : 0 }} />
    </div>);
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: land ? 'row' : 'column', gap: 70 * u }}>
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% ${land ? 50 : 38}%, ${hexA(P.accent, 0.45)}, transparent 55%)` }} />
    <div style={{ perspective: 1800 * u }}><div style={{ position: 'relative', width: phoneW, height: phoneH, borderRadius: 74 * u, background: '#0E0E12',
      boxShadow: `0 ${60 * u}px ${120 * u}px rgba(0,0,0,0.6), inset 0 0 0 ${3 * u}px #2A2A33`, transform: `rotateY(${rot}deg) rotateX(${6 + Math.sin(f / 60) * 3}deg) translateY(${Math.sin(f / 25) * 10 * u}px)` }}>
      {screen}<div style={{ position: 'absolute', top: 30 * u, left: '50%', width: 150 * u, height: 40 * u, marginLeft: -75 * u, borderRadius: 30, background: '#000' }} /></div></div>
    <div style={{ display: 'flex', flexDirection: 'column', gap: 22 * u, alignItems: land ? 'flex-start' : 'center', maxWidth: (land ? 760 : 940) * u }}>
      <Words text={L.cta ? ctaText(g, L, 'Try it free') : L.head} t={t} d={4} style={{ fontFamily: SANS, fontWeight: 900, fontSize: 80 * u, color: P.ink, lineHeight: 1.03, textAlign: land ? 'left' : 'center', letterSpacing: -1.5 * u }} />
      {L.sub && !L.cta ? <Rise t={t} d={10}><div style={{ fontFamily: SANS, fontSize: 38 * u, color: hexA(P.ink, 0.7), textAlign: land ? 'left' : 'center' }}>{L.sub}</div></Rise> : null}
      {L.cta ? <Btn text={ctaText(g, L, 'Try it free')} t={t} d={8} bg={P.accent} ink="#fff" /> : null}
    </div>
  </AbsoluteFill>;
};

const DataStory: React.FC<SP> = ({ L, t, k }) => {
  const { u, land, P, set, lines, pace } = useC();
  const stats = lines.filter((x, j) => j <= k && /\d/.test(x.num)).slice(-5);
  const val = (s: string) => parseFloat((s.match(/\d[\d,]*\.?\d*/) || ['0'])[0].replace(/,/g, '')) || 0;
  const max = Math.max(1, ...stats.map((x) => val(x.num)));
  const chart = set.chart || 'bars';
  const W0 = (land ? 900 : 900) * u, H0 = (land ? 560 : 640) * u;
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: land ? 'row' : 'column', gap: 60 * u }}>
    <AbsoluteFill style={{ backgroundImage: `linear-gradient(${hexA(P.ink, 0.05)} 1px, transparent 1px), linear-gradient(90deg, ${hexA(P.ink, 0.05)} 1px, transparent 1px)`, backgroundSize: `${60 * u}px ${60 * u}px` }} />
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18 * u, alignItems: land ? 'flex-start' : 'center', maxWidth: (land ? 760 : 940) * u }}>
      {L.num && /\d/.test(L.num) ? <Count value={L.num} t={t} d={2} style={{ fontFamily: SANS, fontWeight: 900, fontSize: 200 * u, color: P.accent, lineHeight: 1, letterSpacing: -6 * u }} /> : null}
      <Words text={L.head} t={t} d={6} style={{ fontFamily: SANS, fontWeight: 800, fontSize: 64 * u, color: P.ink, lineHeight: 1.08, textAlign: land ? 'left' : 'center' }} />
      {L.sub ? <Rise t={t} d={12}><div style={{ fontFamily: SANS, fontSize: 36 * u, color: hexA(P.ink, 0.65) }}>{L.sub}</div></Rise> : null}
    </div>
    {stats.length && chart !== 'counters' ? <div style={{ position: 'relative', width: W0, height: H0, borderLeft: `${3 * u}px solid ${hexA(P.ink, 0.3)}`, borderBottom: `${3 * u}px solid ${hexA(P.ink, 0.3)}` }}>
      {chart === 'line' ? <svg width={W0} height={H0} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
        <path d={stats.map((x, j) => `${j ? 'L' : 'M'}${(j + 0.5) * W0 / stats.length},${H0 - val(x.num) / max * H0 * 0.88}`).join(' ')} stroke={P.accent} strokeWidth={8 * u} fill="none" strokeLinecap="round"
          pathLength={1} style={{ strokeDasharray: 1, strokeDashoffset: 1 - interpolate(t, [0, 26], [Math.max(0, (stats.length - 1.5) / stats.length), 1], CL) } as any} />
        {stats.map((x, j) => <circle key={j} cx={(j + 0.5) * W0 / stats.length} cy={H0 - val(x.num) / max * H0 * 0.88} r={14 * u} fill={P.bg} stroke={P.accent} strokeWidth={6 * u} />)}</svg>
        : <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'flex-end', justifyContent: 'space-around', padding: `0 ${20 * u}px` }}>
          {stats.map((x, j) => { const last = j === stats.length - 1 && x === L; const p = last ? spr(t, pace, 4, 16) : 1;
            return <div key={j} style={{ width: `${70 / stats.length}%`, height: `${val(x.num) / max * 88 * p}%`, borderRadius: `${14 * u}px ${14 * u}px 0 0`,
              background: last ? `linear-gradient(${shade(P.accent, 1.3)}, ${P.accent})` : hexA(P.accent, 0.35), position: 'relative' }}>
              <div style={{ position: 'absolute', top: -56 * u, left: 0, right: 0, textAlign: 'center', fontFamily: SANS, fontWeight: 800, fontSize: 32 * u, color: P.ink, opacity: p }}>{x.num}</div></div>; })}</div>}
    </div> : null}
  </AbsoluteFill>;
};

const Diagram: React.FC<SP> = ({ L, t, k }) => {
  const { u, land, P, lines, pace, g } = useC();
  const nodes = lines.filter((x, j) => (x.part === 'node' || x.part === 'result') && j <= k).slice(-5);
  const n = Math.max(1, nodes.length);
  const box = { w: (land ? 380 : 820) * u, h: (land ? 360 : 200) * u };
  const gap = (land ? 90 : 60) * u;
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column', gap: 50 * u }}>
    <AbsoluteFill style={{ backgroundImage: `radial-gradient(${hexA(P.ink, 0.12)} ${1.5 * u}px, transparent ${1.5 * u}px)`, backgroundSize: `${40 * u}px ${40 * u}px` }} />
    {L.part === 'intro' || L.cta ? <Words text={L.cta ? ctaText(g, L, 'Follow for more') : L.head} t={t} d={2} style={{ fontFamily: SANS, fontWeight: 900, fontSize: 84 * u, color: P.ink, maxWidth: 1000 * u, lineHeight: 1.05 }} /> : null}
    <div style={{ display: 'flex', flexDirection: land ? 'row' : 'column', alignItems: 'center', gap }}>
      {nodes.map((x, j) => { const isNew = x === L; const p = isNew ? spr(t, pace, 8, 12) : 1; const line = isNew ? interpolate(t, [0, 12], [0, 1], CL) : 1;
        return <React.Fragment key={x.i}>
          {j > 0 ? <div style={{ position: 'relative', width: land ? gap : 6 * u, height: land ? 6 * u : gap, margin: land ? `0 ${-gap}px` : `${-gap}px 0`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div style={{ width: land ? `${line * 100}%` : 6 * u, height: land ? 6 * u : `${line * 100}%`, background: P.accent, alignSelf: 'flex-start' }} />
            <div style={{ position: 'absolute', [land ? 'right' : 'bottom']: -6 * u, width: 0, height: 0, opacity: line > 0.9 ? 1 : 0,
              borderLeft: land ? `${18 * u}px solid ${P.accent}` : `${12 * u}px solid transparent`, borderRight: land ? 'none' : `${12 * u}px solid transparent`,
              borderTop: land ? `${12 * u}px solid transparent` : `${18 * u}px solid ${P.accent}`, borderBottom: land ? `${12 * u}px solid transparent` : 'none' } as any} /></div> : null}
          <div style={{ width: box.w, height: box.h, borderRadius: 30 * u, background: x.part === 'result' ? P.accent : hexA(P.ink, 0.06), border: `${3 * u}px solid ${x.part === 'result' ? P.accent : hexA(P.accent, 0.6)}`,
            display: 'flex', flexDirection: land ? 'column' : 'row', alignItems: 'center', justifyContent: 'center', gap: 20 * u, padding: 20 * u, transform: `scale(${p})`, opacity: Math.min(1, p * 1.4),
            boxShadow: isNew ? `0 0 ${60 * u}px ${hexA(P.accent, 0.4)}` : 'none' }}>
            <Icon svg={x.svg} size={(land ? 110 : 110) * u} color={x.part === 'result' ? P.bg : P.accent} t={isNew ? t : 99} d={10} />
            <span style={{ fontFamily: SANS, fontWeight: 800, fontSize: (land ? 46 : 52) * u, color: x.part === 'result' ? P.bg : P.ink, textAlign: land ? 'center' : 'left', lineHeight: 1.1 }}>{x.head}</span></div>
        </React.Fragment>; })}
    </div>
    {L.sub && L.part !== 'intro' ? <Rise t={t} d={14}><div style={{ fontFamily: SANS, fontSize: 38 * u, color: hexA(P.ink, 0.7), maxWidth: 1000 * u, textAlign: 'center' }}>{L.sub}</div></Rise> : null}
    {void n}
  </AbsoluteFill>;
};

const BoldType: React.FC<SP> = ({ L, t, k }) => {
  const { u, land, P, g, pace, W } = useC(); const f = useCurrentFrame();
  const ws = (L.cta ? ctaText(g, L, 'Follow for more') : L.head).toUpperCase().split(/\s+/).filter(Boolean);
  const inv = k % 2 === 1;
  const bg = inv ? P.ink : P.bg, ink = inv ? P.bg : P.ink;
  const size = Math.min((land ? 210 : 190) * u, (W * 0.88) / Math.max(4, Math.max(...ws.map((w) => w.length)) * 0.52));
  return <AbsoluteFill style={{ background: bg, alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
    <div style={{ position: 'absolute', top: '8%', whiteSpace: 'nowrap', fontFamily: BOLD, fontSize: 160 * u, color: 'transparent', WebkitTextStroke: `${2 * u}px ${hexA(ink, 0.2)}`,
      transform: `translateX(${-((f * 6) % 1600)}px)` }}>{Array.from({ length: 6 }, () => (BRAND || ws.join(' ')).toUpperCase()).join(' · ')}</div>
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', lineHeight: 0.92 }}>
      {ws.map((w, j) => { const p = spr(t, pace, j * 3, 11); const out = j % 2 === 1;
        return <div key={j} style={{ fontFamily: BOLD, fontSize: size, color: out ? 'transparent' : ink, WebkitTextStroke: out ? `${4 * u}px ${ink}` : '0',
          transform: `translateX(${(1 - p) * (j % 2 ? 1 : -1) * 700 * u}px) scaleX(${0.7 + 0.3 * p}) skewX(${(1 - p) * -18}deg)`, letterSpacing: (1 - p) * 40 * u }}>{w}</div>; })}
    </div>
    <div style={{ position: 'absolute', bottom: '8%', whiteSpace: 'nowrap', fontFamily: BOLD, fontSize: 160 * u, color: 'transparent', WebkitTextStroke: `${2 * u}px ${hexA(ink, 0.2)}`,
      transform: `translateX(${((f * 6) % 1600) - 1600}px)` }}>{Array.from({ length: 6 }, () => (BRAND || ws.join(' ')).toUpperCase()).join(' · ')}</div>
  </AbsoluteFill>;
};

const Particles: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g, pace, W, H } = useC(); const f = useCurrentFrame();
  const gather = interpolate(t, [0, 34 / pace], [0, 1], { ...CL, easing: EASE });
  const N = 140;
  const R = 300 * u;
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: land ? 'row' : 'column', gap: 50 * u }}>
    <AbsoluteFill>{Array.from({ length: N }, (_, j) => {
      const a = rnd(j) * Math.PI * 2 + f / (60 + rnd(j + 7) * 80), rr = R * (0.85 + rnd(j + 3) * 0.3);
      const fx = W / 2 + Math.cos(a) * W * (0.2 + rnd(j + 1) * 0.6), fy = H / 2 + Math.sin(a * 1.3) * H * (0.2 + rnd(j + 2) * 0.5);
      const tx = (land ? W * 0.3 : W / 2) + Math.cos(a) * rr, ty = (land ? H / 2 : H * 0.38) + Math.sin(a) * rr;
      const x = fx + (tx - fx) * gather, y = fy + (ty - fy) * gather, s = (3 + rnd(j + 5) * 7) * u;
      return <div key={j} style={{ position: 'absolute', left: x, top: y, width: s, height: s, borderRadius: '50%', background: j % 5 ? P.accent : '#fff',
        boxShadow: `0 0 ${s * 2.5}px ${P.accent}`, opacity: 0.35 + 0.65 * rnd(j + 9) }} />; })}</AbsoluteFill>
    <div style={{ width: 2 * R, height: 2 * R, display: 'flex', alignItems: 'center', justifyContent: 'center', filter: `drop-shadow(0 0 ${30 * u}px ${P.accent})`, opacity: gather }}>
      <Icon svg={L.svg} size={R * 1.05} color="#fff" t={t} d={14} width={1.2} /></div>
    <div style={{ maxWidth: (land ? 760 : 960) * u }}>
      <Words text={L.cta ? ctaText(g, L, 'Follow for more') : L.head} t={t} d={16} style={{ fontFamily: SANS, fontWeight: 800, fontSize: 80 * u, color: P.ink, lineHeight: 1.05, textAlign: land ? 'left' : 'center',
        textShadow: `0 0 ${40 * u}px ${hexA(P.accent, 0.7)}` }} /></div>
  </AbsoluteFill>;
};

const Liquid: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g } = useC(); const f = useCurrentFrame();
  const blob = (seed: number, cx: number, cy: number, r: number, color: string) => {
    const pts = Array.from({ length: 9 }, (_, j) => { const a = (j / 9) * Math.PI * 2; const rr = r * (1 + 0.18 * Math.sin(f / 22 + seed + j * 1.7));
      return [cx + Math.cos(a) * rr, cy + Math.sin(a) * rr]; });
    const d = pts.map((p, j) => { const n = pts[(j + 1) % pts.length]; const mx = (p[0] + n[0]) / 2, my = (p[1] + n[1]) / 2; return `${j ? '' : `M${mx},${my} `}Q${n[0]},${n[1]} ${(n[0] + pts[(j + 2) % pts.length][0]) / 2},${(n[1] + pts[(j + 2) % pts.length][1]) / 2}`; }).join(' ');
    return <path d={d} fill={color} />;
  };
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
    <svg viewBox="0 0 1000 1000" preserveAspectRatio="xMidYMid slice" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', filter: `blur(${18 * u}px)` }}>
      {blob(1, 300 + Math.sin(f / 50) * 60, 300, 260, hexA(P.accent, 0.85))}{blob(4, 700, 650 + Math.cos(f / 45) * 50, 280, hexA(shade(P.accent, 0.7), 0.7))}
      {blob(7, 650, 250, 170, 'rgba(255,214,102,0.7)')}{blob(9, 250, 780, 200, 'rgba(120,170,255,0.55)')}</svg>
    <div style={{ padding: `${70 * u}px ${80 * u}px`, borderRadius: 50 * u, background: 'rgba(255,255,255,0.55)', backdropFilter: `blur(${30 * u}px)`, border: `${2 * u}px solid rgba(255,255,255,0.8)`,
      maxWidth: (land ? 1300 : 900) * u, boxShadow: `0 ${30 * u}px ${80 * u}px rgba(0,0,0,0.08)` }}>
      <Words text={L.cta ? ctaText(g, L, 'Follow for more') : L.head} t={t} d={2} style={{ fontFamily: SANS, fontWeight: 800, fontSize: 84 * u, color: P.ink, lineHeight: 1.05, letterSpacing: -2 * u }} />
      {L.sub ? <Rise t={t} d={10}><div style={{ fontFamily: SANS, fontSize: 38 * u, color: hexA(P.ink, 0.65), textAlign: 'center', marginTop: 18 * u }}>{L.sub}</div></Rise> : null}
    </div>
  </AbsoluteFill>;
};

const Terminal: React.FC<SP> = ({ L, t, k }) => {
  const { u, land, P, g, lines } = useC(); const f = useCurrentFrame();
  const cmd = (x: FmtLine) => (x.cta ? ctaText(g, x, 'follow --for-more') : (x.say.length <= 70 ? x.say : x.head)).toLowerCase().replace(/[^a-z0-9 \-.]/g, '').trim().replace(/\s+/g, ' ');
  const hist = lines.slice(Math.max(0, k - 3), k);
  const typed = cmd(L).slice(0, Math.floor(Math.max(0, t - 4) * 1.8));
  const done = typed.length >= cmd(L).length;
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
    <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 40%, ${hexA(P.accent, 0.12)}, transparent 60%)` }} />
    <div style={{ width: (land ? 1500 : 960) * u, height: (land ? 780 : 1300) * u, borderRadius: 30 * u, background: '#0F1411', border: `${2 * u}px solid #223027`, overflow: 'hidden',
      boxShadow: `0 ${40 * u}px ${120 * u}px rgba(0,0,0,0.6), 0 0 ${80 * u}px ${hexA(P.accent, 0.15)}` }}>
      <div style={{ height: 70 * u, background: '#18201B', display: 'flex', alignItems: 'center', gap: 14 * u, padding: `0 ${26 * u}px` }}>
        {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <span key={c} style={{ width: 22 * u, height: 22 * u, borderRadius: '50%', background: c }} />)}
        <span style={{ flex: 1, textAlign: 'center', fontFamily: MONO, fontSize: 26 * u, color: '#7E9486' }}>{(BRAND || 'office').toLowerCase().replace(/\s+/g, '-')} — zsh</span></div>
      <div style={{ padding: 40 * u, fontFamily: MONO, fontSize: (land ? 40 : 50) * u, lineHeight: 1.45, color: P.ink }}>
        {hist.map((x) => <div key={x.i} style={{ opacity: 0.45 }}><span style={{ color: P.accent }}>❯ </span>{cmd(x)}{x.sub ? <div style={{ color: '#9FB3A6' }}>{x.sub}</div> : null}</div>)}
        <div><span style={{ color: P.accent }}>❯ </span>{typed}<span style={{ opacity: Math.floor(f / 8) % 2 ? 1 : 0, background: P.ink, display: 'inline-block', width: '0.6em', height: '1.1em', verticalAlign: 'middle' }} /></div>
        {done && (L.sub || L.part === 'result') ? <div style={{ color: '#9FB3A6', opacity: interpolate(t, [cmd(L).length / 1.8 + 6, cmd(L).length / 1.8 + 14], [0, 1], CL) }}>
          <span style={{ color: P.accent }}>✓ </span>{L.sub || L.head}</div> : null}
      </div>
    </div>
  </AbsoluteFill>;
};

const Beat: React.FC<SP> = ({ L, t }) => {
  const { u, land, P, g, info, pace } = useC(); const f = useCurrentFrame();
  const env = info.env || [];
  const lv = (env[Math.min(env.length - 1, f)] ?? 40) / 100;
  const beat = Math.pow(Math.max(0, Math.cos((f / 15) * Math.PI)), 8);
  return <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
    {Array.from({ length: 6 }, (_, j) => <div key={j} style={{ position: 'absolute', left: '50%', top: '50%', width: (300 + j * 170) * u, height: (300 + j * 170) * u,
      marginLeft: -(150 + j * 85) * u, marginTop: -(150 + j * 85) * u, borderRadius: '50%', border: `${(3 + lv * 6) * u}px solid ${hexA(P.accent, 0.5 - j * 0.07)}`,
      transform: `scale(${1 + beat * 0.06 * (j + 1) + lv * 0.05})` }} />)}
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: '22%', display: 'flex', alignItems: 'flex-end', gap: 6 * u, padding: `0 ${20 * u}px`, opacity: 0.5 }}>
      {Array.from({ length: 48 }, (_, j) => <div key={j} style={{ flex: 1, height: `${10 + (env[Math.max(0, f - (j % 16))] ?? 30) * 0.9 * (0.5 + rnd(j) * 0.5)}%`, background: P.accent, borderRadius: 6 }} />)}</div>
    <div style={{ maxWidth: (land ? 1300 : 920) * u, transform: `scale(${1 + beat * 0.03})` }}>
      <Words text={L.cta ? ctaText(g, L, 'Follow for more') : L.head} t={t} d={0} gap={2} style={{ fontFamily: BOLD, fontSize: 130 * u, color: P.ink, textTransform: 'uppercase', lineHeight: 0.98 }}
        hi={L.num} hiColor={P.accent} /></div>
    {void pace}
  </AbsoluteFill>;
};

const Parallax: React.FC<SP> = ({ L, t, dur, k }) => {
  const { u, land, P, g, pace } = useC();
  const m = interpolate(t, [0, Math.max(40, dur)], [0, 1], CL);
  const leak = interpolate(t, [0, 40], [-60, 160], CL);
  return <AbsoluteFill style={{ overflow: 'hidden' }}>
    {L.img ? <>
      <Pic src={L.img} t={t} dur={dur} zoom={0.22} pan={k % 2 ? 4 : -4} style={{ position: 'absolute', inset: '-4%', filter: 'blur(2px) brightness(0.65)' }} />
      <div style={{ position: 'absolute', left: '8%', right: '8%', top: land ? '12%' : '14%', bottom: land ? '12%' : '30%', borderRadius: 34 * u, overflow: 'hidden', boxShadow: `0 ${40 * u}px ${100 * u}px rgba(0,0,0,0.6)`,
        transform: `translateY(${(1 - m) * 30 * u}px) scale(${1.02 - m * 0.04})` }}><Pic src={L.img} t={t} dur={dur} zoom={0.1} pan={k % 2 ? -3 : 3} style={{ position: 'absolute', inset: 0 }} /></div></>
      : <AbsoluteFill style={{ background: `linear-gradient(160deg, ${shade(P.accent, 0.5)}, ${P.bg})` }} />}
    <AbsoluteFill style={{ background: `linear-gradient(100deg, transparent ${leak - 30}%, ${hexA(P.accent, 0.35)} ${leak}%, transparent ${leak + 30}%)`, mixBlendMode: 'screen' }} />
    <div style={{ position: 'absolute', left: 80 * u, right: 80 * u, bottom: (land ? 110 : 230) * u, transform: `translateY(${(1 - m) * -40 * u}px)` }}>
      <Words text={L.cta ? ctaText(g, L, 'Follow for more') : L.head} t={t} d={6} style={{ fontFamily: SERIF, fontSize: 96 * u, color: '#fff', lineHeight: 1.02, textAlign: 'left', textShadow: '0 10px 40px rgba(0,0,0,0.6)' }} />
      {L.sub ? <Rise t={t} d={14}><div style={{ fontFamily: SANS, fontSize: 36 * u, color: 'rgba(255,255,255,0.85)', marginTop: 14 * u, letterSpacing: 2 * u }}>{L.sub}</div></Rise> : null}
    </div>
    {void pace}
  </AbsoluteFill>;
};

const NewsFlash: React.FC<SP> = ({ L, t, dur, k }) => {
  const { u, land, P, g, lines, pace } = useC(); const f = useCurrentFrame();
  const p = spr(t, pace, 0, 16);
  return <AbsoluteFill>
    {L.img ? <Pic src={L.img} t={t} dur={dur} zoom={0.14} pan={k % 2 ? 2 : -2} style={{ position: 'absolute', inset: 0, filter: 'brightness(0.7)' }} />
      : <AbsoluteFill style={{ background: `radial-gradient(circle at 70% 30%, #1B2A55, ${P.bg} 70%)` }}>
        <svg viewBox="0 0 100 100" preserveAspectRatio="xMidYMid slice" style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', opacity: 0.18 }}>
          {Array.from({ length: 12 }, (_, j) => <circle key={j} cx="70" cy="30" r={j * 6 + ((f / 6) % 6)} fill="none" stroke="#fff" strokeWidth="0.15" />)}</svg>
        <div style={{ position: 'absolute', right: '12%', top: '20%', width: 260 * u, height: 260 * u, opacity: 0.9 }}><Icon svg={L.svg} size={260 * u} color="#fff" t={t} width={1.2} /></div></AbsoluteFill>}
    <div style={{ position: 'absolute', top: 70 * u, left: 60 * u, display: 'flex', alignItems: 'center', gap: 14 * u }}>
      <div style={{ padding: `${10 * u}px ${22 * u}px`, background: P.accent, color: '#fff', fontFamily: SANS, fontWeight: 900, fontSize: 34 * u, letterSpacing: 3 * u,
        opacity: k === 0 ? 0.6 + 0.4 * Math.abs(Math.sin(f / 6)) : 1 }}>{k === 0 ? 'BREAKING' : 'LIVE'}</div>
      <div style={{ padding: `${10 * u}px ${18 * u}px`, background: 'rgba(0,0,0,0.6)', color: '#fff', fontFamily: MONO, fontSize: 28 * u }}>{new Date().toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })}</div></div>
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: (land ? 140 : 300) * u }}>
      <div style={{ marginLeft: 60 * u, display: 'inline-block', padding: `${12 * u}px ${24 * u}px`, background: P.accent, color: '#fff', fontFamily: SANS, fontWeight: 800, fontSize: 30 * u,
        transform: `translateX(${(1 - p) * -600 * u}px)` }}>{(g.item || BRAND || 'NEWS').toUpperCase()}</div>
      <div style={{ background: 'rgba(255,255,255,0.96)', padding: `${26 * u}px ${60 * u}px`, transform: `translateX(${(1 - p) * -1400 * u}px)` }}>
        <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: (land ? 64 : 62) * u, color: '#0A0F1E', lineHeight: 1.08 }}>{L.cta ? ctaText(g, L, 'Follow for updates') : L.head}</div>
        {L.sub ? <div style={{ fontFamily: SANS, fontWeight: 500, fontSize: 34 * u, color: '#3A4255', marginTop: 8 * u }}>{L.sub}</div> : null}</div>
    </div>
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: (land ? 50 : 200) * u, height: 64 * u, background: '#0A0F1E', display: 'flex', alignItems: 'center', overflow: 'hidden' }}>
      <div style={{ background: P.accent, height: '100%', display: 'flex', alignItems: 'center', padding: `0 ${22 * u}px`, fontFamily: SANS, fontWeight: 900, fontSize: 28 * u, color: '#fff', zIndex: 1 }}>UPDATES</div>
      <div style={{ whiteSpace: 'nowrap', fontFamily: SANS, fontWeight: 600, fontSize: 30 * u, color: '#fff', transform: `translateX(${-(f * 4) % 2400}px)`, paddingLeft: 30 * u }}>
        {Array.from({ length: 3 }, () => lines.map((x) => x.head).join('   ▪   ')).join('   ▪   ')}</div></div>
  </AbsoluteFill>;
};

const LOOKS: Record<string, React.FC<SP>> = { promo: Promo, sale: Sale, beforeafter: BeforeAfter, menu: Menu, property: Property, review: Review, event: Event,
  hiring: Hiring, top5: Top5, howto: HowTo, versus: Versus, myth: Myth, podcast: Podcast, roundup: Roundup, appshow: AppShow, datastory: DataStory,
  diagram: Diagram, boldtype: BoldType, particles: Particles, liquid: Liquid, terminal: Terminal, beat: Beat, parallax: Parallax, newsflash: NewsFlash };

// the look's backdrop behind every scene
const Back: React.FC<{ look: string }> = ({ look }) => {
  const { P } = useC(); const f = useCurrentFrame();
  if (look === 'sale') return <SaleBack />;
  if (look === 'versus' || look === 'property' || look === 'parallax' || look === 'newsflash' || look === 'boldtype') return <AbsoluteFill style={{ background: P.bg }} />;
  const glow = light(P.bg) ? 0.18 : 0.3;
  return <AbsoluteFill style={{ background: P.bg }}>
    <AbsoluteFill style={{ background: `radial-gradient(circle at ${50 + Math.sin(f / 90) * 20}% ${40 + Math.cos(f / 110) * 15}%, ${hexA(P.accent, glow)}, transparent 55%)` }} />
  </AbsoluteFill>;
};

export const FormatEpisode: React.FC<{ look: string; lines: FmtLine[]; words: Word[]; info: FmtInfo; accent?: string }> = ({ look, lines, words, info, accent }) => {
  const { width: W, height: H } = useVideoConfig();
  const f = useCurrentFrame();
  const set = info.set || {};
  const base = PAL[look] || PAL.promo;
  const P = { bg: set.bg || base.bg, ink: set.ink || base.ink, accent: set.accent || accent || base.accent };
  const sizeK = set.size === 's' ? 0.88 : set.size === 'l' ? 1.12 : 1;
  const u = (Math.min(W, H) / 1080) * sizeK * (W / H > 1.2 ? 0.92 : Math.abs(W / H - 1) < 0.2 ? 0.76 : 1);
  const pace = set.pace === 'calm' ? 0.75 : set.pace === 'punchy' ? 1.35 : 1;
  const ctx: Ctx = { W, H, u, land: W / H > 1.2, sq: Math.abs(W / H - 1) < 0.2, P, set, g: info.g || {}, pace, n: lines.length, lines, info, words };
  const Look = LOOKS[look] || Promo;
  const k = Math.max(0, lines.findIndex((L) => f >= L.from && f < L.to));
  const cur = lines[k] || lines[0];
  const total = lines.length ? lines[lines.length - 1].to : 1;
  const mood = set.music && set.music !== 'off' ? set.music : '';
  const vol = ((set.music_vol ?? 35) / 100) * 0.45;
  const env = info.env || [];
  const sfx = (L: FmtLine) => { const s = SFX[look]; return typeof s === 'string' ? s : (s || {})[L.part] || ''; };
  if (!cur) return <AbsoluteFill style={{ background: P.bg }} />;
  return <C.Provider value={ctx}>
    <AbsoluteFill style={{ background: P.bg, overflow: 'hidden' }}>
      <Back look={look} />
      <Look key={cur.i} L={cur} t={f - cur.from} dur={cur.to - cur.from} k={k} />
      {set.captions && look !== 'terminal' ? <Captions L={cur} color={light(P.bg) && !['property', 'parallax', 'newsflash'].includes(look) ? P.ink : '#fff'} hi={P.accent}
        bg={light(P.bg) && !['property', 'parallax', 'newsflash'].includes(look) ? 'rgba(255,255,255,0.75)' : undefined} /> : null}
      <Grain o={light(P.bg) ? 0.04 : 0.07} />
      {lines.map((L) => { const name = sfx(L); return name ? <Sequence key={'s' + L.i} from={L.from} durationInFrames={45} layout="none"><Audio src={staticFile(`sfx/${name}.wav`)} volume={0.22} /></Sequence> : null; })}
      {look === 'terminal' ? lines.map((L) => <Sequence key={'k' + L.i} from={L.from + 4} durationInFrames={Math.min(60, Math.ceil(L.say.length / 1.8))} layout="none">
        <Audio src={staticFile('sfx/keytap.wav')} loop volume={0.08} /></Sequence>) : null}
      {mood ? <Audio src={staticFile(`music/${mood}.mp3`)} loop volume={(fr) => {
        const duck = env.length ? 1 - 0.45 * Math.min(1, (env[Math.min(env.length - 1, fr)] || 0) / 55) : 0.75;
        const fade = interpolate(fr, [0, 12, total - 40, total], [0, 1, 1, 0], CL);
        return vol * duck * fade; }} /> : null}
    </AbsoluteFill>
  </C.Provider>;
};
export const FORMAT_LOOKS = Object.keys(LOOKS);
void hash;
