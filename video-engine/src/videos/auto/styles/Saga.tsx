// Saga — cinematic stories (2-3 minutes, vertical or horizontal).
// Royal black and gold with crimson, royal purple and ember moods; Cinzel capitals, Playfair captions; full-screen
// pictures with a slow camera, big statements, counters, dates, journeys, chapter cards and the final name REVEAL.
import React from 'react';
import { BRAND_UP } from './brand';
import { AbsoluteFill, Audio, Easing, Img, Sequence, continueRender, delayRender, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

export type SagaG = { type: 'image' | 'statement' | 'number' | 'year' | 'journey' | 'reveal' | 'cta'; tone?: string; image?: string; text?: string;
  value?: number; unit?: string; label?: string; from?: string; to?: string; name?: string; emblem?: string; chapter?: { n: number; title: string } };
export type SagaScene = { id: string; s: number; from: number; dur: number; sf: number; ef: number; g: SagaG };
export type SagaWord = { w: string; f: number };

const fontHandle = typeof document !== 'undefined' ? delayRender('saga fonts') : null;
if (typeof document !== 'undefined') {
  const F = (fam: string, file: string, weight: string, style = 'normal') => new FontFace(fam, `url(${staticFile(`saga/fonts/${file}`)})`, { weight, style });
  const faces = [F('Cinzel', 'cinzel-latin-700-normal.woff2', '700'), F('Cinzel', 'cinzel-latin-900-normal.woff2', '900'),
    F('Cinzel Decorative', 'cinzel-decorative-latin-900-normal.woff2', '900'), F('Cinzel Decorative', 'cinzel-decorative-latin-700-normal.woff2', '700'),
    F('Playfair Display', 'playfair-display-latin-800-normal.woff2', '800'), F('Playfair Display', 'playfair-display-latin-800-italic.woff2', '800', 'italic')];
  Promise.all(faces.map((f) => f.load().then((x) => (document as any).fonts.add(x)))).catch(() => null)
    .finally(() => fontHandle !== null && continueRender(fontHandle));
}

const C = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const OUT = Easing.bezier(0.16, 1, 0.3, 1);
const ROMAN = ['', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII'];
const TONE: Record<string, { a: string; b: string; c: string }> = {
  gold: { a: '#C9A24A', b: '#3B2A0E', c: '#F3D88C' },
  crimson: { a: '#B3263A', b: '#3A0710', c: '#F0A0A8' },
  royal: { a: '#7A4BB8', b: '#1D0F33', c: '#D9C4FF' },
  ember: { a: '#D9692B', b: '#3A1406', c: '#FFC48A' },
};
const GOLD = 'linear-gradient(180deg, #FFF4CF 0%, #F0CF78 28%, #C79A3E 55%, #F7DD93 74%, #8E6620 100%)';
const TITLE = '"Cinzel", "Trajan Pro", serif';
const DECO = '"Cinzel Decorative", "Cinzel", serif';
const CAP = '"Playfair Display", Georgia, serif';
const goldText: React.CSSProperties = { background: GOLD, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent',
  filter: 'drop-shadow(0 4px 0 rgba(0,0,0,0.55)) drop-shadow(0 0 26px rgba(201,162,74,0.35))' } as React.CSSProperties;

// a font size that keeps the longest line inside the frame (no more clipped words)
const fit = (lines: string[], maxW: number, base: number, k = 0.72) => {
  const longest = Math.max(1, ...lines.map((l) => l.length));
  return Math.min(base, maxW / (longest * k));
};
const splitLines = (text: string, per = 12) => {
  const out: string[] = [''];
  for (const w of (text || '').split(/\s+/).filter(Boolean)) {
    if ((out[out.length - 1] + ' ' + w).trim().length > per && out[out.length - 1]) out.push(w); else out[out.length - 1] = (out[out.length - 1] + ' ' + w).trim();
  }
  return out.slice(0, 3);
};

// ── the stage behind everything: moving smoke in the scene's mood, light rays, rising gold dust, grain, vignette ──
const Backdrop: React.FC<{ f: number; tone: string; seed: number }> = ({ f, tone, seed }) => {
  const { width: W, height: H } = useVideoConfig();
  const t = TONE[tone] ?? TONE.gold;
  const blob = (i: number) => {
    const x = 50 + Math.sin(f / (140 + i * 37) + seed + i) * 30, y = 45 + Math.cos(f / (170 + i * 29) + seed * 2 + i) * 25;
    return `radial-gradient(ellipse ${60 + i * 12}% ${45 + i * 10}% at ${x}% ${y}%, ${i === 1 ? t.a : t.b}${i === 1 ? '55' : 'CC'} 0%, transparent 70%)`;
  };
  return (
    <AbsoluteFill style={{ background: '#060508' }}>
      <AbsoluteFill style={{ background: [blob(0), blob(1), blob(2)].join(',') }} />
      <AbsoluteFill style={{ background: `conic-gradient(from ${f * 0.08 + seed * 40}deg at 50% -10%, transparent 0deg, ${t.a}18 8deg, transparent 16deg, transparent 40deg, ${t.a}12 48deg, transparent 58deg, transparent 360deg)`, mixBlendMode: 'screen' }} />
      <Dust f={f} color={t.c} n={Math.round(46 * (W * H) / (1080 * 1920))} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 80% 70% at 50% 45%, transparent 40%, rgba(0,0,0,0.85) 100%)' }} />
    </AbsoluteFill>
  );
};

const Dust: React.FC<{ f: number; color: string; n: number }> = ({ f, color, n }) => {
  const { width: W, height: H } = useVideoConfig();
  return (
    <AbsoluteFill>
      {Array.from({ length: n }).map((_, i) => {
        const sp = 0.4 + random(`ds${i}`) * 1.2, x = random(`dx${i}`) * W + Math.sin(f / 50 + i) * 18;
        const y = (H + 40 - ((random(`dy${i}`) * H + f * sp) % (H + 80)));
        const r = 1.5 + random(`dr${i}`) * 3.5, tw = 0.35 + 0.65 * Math.abs(Math.sin(f / (18 + i % 9) + i));
        return <div key={i} style={{ position: 'absolute', left: x, top: y, width: r * 2, height: r * 2, borderRadius: '50%', background: color, opacity: 0.55 * tw,
          boxShadow: `0 0 ${r * 4}px ${color}` }} />;
      })}
    </AbsoluteFill>
  );
};

const Grain: React.FC<{ f: number }> = ({ f }) => (
  <AbsoluteFill style={{ backgroundImage: `url(${staticFile('grain.png')})`, backgroundPosition: `${(f * 37) % 300}px ${(f * 53) % 300}px`, opacity: 0.09, mixBlendMode: 'overlay' }} />
);

const Ornament: React.FC<{ w: number; p: number; color?: string }> = ({ w, p, color = '#C9A24A' }) => (
  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, width: w, opacity: p }}>
    <div style={{ height: 2, width: (w / 2 - 30) * p, background: `linear-gradient(90deg, transparent, ${color})` }} />
    <div style={{ width: 14, height: 14, transform: 'rotate(45deg)', border: `2px solid ${color}`, background: '#0B0906' }} />
    <div style={{ height: 2, width: (w / 2 - 30) * p, background: `linear-gradient(270deg, transparent, ${color})` }} />
  </div>
);

// ── layouts ──
const ImageShot: React.FC<{ f: number; dur: number; src: string; i: number; tone: string }> = ({ f, dur, src, i, tone }) => {
  const { height: H } = useVideoConfig();
  const t = TONE[tone] ?? TONE.gold;
  const zoomIn = i % 3 !== 1;
  const p = interpolate(f, [0, Math.max(30, dur + 12)], [0, 1], C);
  const s = zoomIn ? 1.08 + 0.12 * p : 1.2 - 0.1 * p;
  const dx = ((i % 4) - 1.5) * 26 * p, dy = (i % 2 ? -1 : 1) * 18 * p;
  const enter = interpolate(f, [0, 14], [0, 1], { ...C, easing: OUT });
  const leak = interpolate(f, [4, 40], [-60, 160], C);
  return (
    <AbsoluteFill style={{ overflow: 'hidden', background: '#000' }}>
      <Img src={staticFile(src)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover',
        transform: `translate(${dx}px, ${dy}px) scale(${s * (1.18 - 0.18 * enter)})`, filter: `blur(${(1 - enter) * 10}px) sepia(0.28) contrast(1.12) brightness(0.82) saturate(0.85)` }} />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(5,4,6,0.85) 0%, rgba(5,4,6,0.05) 22%, rgba(5,4,6,0.0) 50%, rgba(5,4,6,0.75) ${H > 1200 ? 72 : 78}%, rgba(5,4,6,0.95) 100%)` }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 40%, transparent 50%, ${t.b}AA 100%)`, mixBlendMode: 'multiply' }} />
      <AbsoluteFill style={{ background: `linear-gradient(115deg, transparent ${leak - 30}%, ${t.c}33 ${leak}%, transparent ${leak + 30}%)`, mixBlendMode: 'screen' }} />
      <AbsoluteFill style={{ background: t.c, opacity: interpolate(f, [0, 8], [0.28, 0], C), mixBlendMode: 'screen' }} />
    </AbsoluteFill>
  );
};

const Statement: React.FC<{ f: number; text: string; dur: number }> = ({ f, text, dur }) => {
  const { width: W, height: H } = useVideoConfig();
  const lines = splitLines(text, 11);
  const size = fit(lines, W * 0.86, H > W ? 168 : 150, 0.78);
  const zoom = 1 + interpolate(f, [0, dur + 10], [0, 0.06], C);
  let k = 0;
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', paddingBottom: H * 0.12 }}>
      <div style={{ transform: `scale(${zoom})`, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <Ornament w={W * 0.6} p={interpolate(f, [2, 22], [0, 1], { ...C, easing: OUT })} />
        <div style={{ height: 26 }} />
        {lines.map((l, li) => (
          <div key={li} style={{ display: 'flex', gap: size * 0.28, justifyContent: 'center', lineHeight: 1.02 }}>
            {l.split(' ').map((w, wi) => {
              const d = 4 + 5 * k++;
              const p = interpolate(f, [d, d + 14], [0, 1], { ...C, easing: OUT });
              return <span key={wi} style={{ ...goldText, fontFamily: TITLE, fontWeight: 900, fontSize: size, letterSpacing: `${0.04 + (1 - p) * 0.25}em`,
                opacity: p, transform: `translateY(${(1 - p) * 70}px)`, filter: `${goldText.filter} blur(${(1 - p) * 8}px)` }}>{w}</span>;
            })}
          </div>
        ))}
        <div style={{ height: 26 }} />
        <Ornament w={W * 0.6} p={interpolate(f, [8, 28], [0, 1], { ...C, easing: OUT })} />
      </div>
    </AbsoluteFill>
  );
};

const Ring: React.FC<{ f: number; size: number; color: string }> = ({ f, size, color }) => (
  <svg width={size} height={size} viewBox="0 0 200 200" style={{ position: 'absolute', opacity: 0.75 }}>
    <circle cx={100} cy={100} r={96} fill="none" stroke={color} strokeWidth={0.8} strokeDasharray="2 5" transform={`rotate(${f * 0.4} 100 100)`} />
    <circle cx={100} cy={100} r={86} fill="none" stroke={color} strokeWidth={1.6} strokeDasharray={`${Math.min(540, f * 9)} 600`} transform="rotate(-90 100 100)" />
    {Array.from({ length: 12 }).map((_, i) => <circle key={i} cx={100 + 76 * Math.cos((i / 12) * 6.283 - f * 0.004)} cy={100 + 76 * Math.sin((i / 12) * 6.283 - f * 0.004)} r={1.6} fill={color} />)}
  </svg>
);

const Counter: React.FC<{ f: number; value: number; unit?: string; label?: string; year?: boolean; tone: string }> = ({ f, value, unit, label, year, tone }) => {
  const { width: W, height: H } = useVideoConfig();
  const t = TONE[tone] ?? TONE.gold;
  const p = interpolate(f, [6, year ? 30 : 44], [0, 1], { ...C, easing: OUT });
  const v = year ? Math.round(value - 60 * (1 - p)) : value * p;
  const txt = year ? String(v) : (value >= 100 ? Math.round(v).toLocaleString('en-US') : (Math.round(v * 10) / 10).toString());
  const final = year ? String(value) : (value >= 100 ? Math.round(value).toLocaleString('en-US') : String(value));
  const size = fit([final], W * 0.8, H > W ? 300 : 260, 0.72);
  const ring = Math.min(W * 0.92, size * 3.1);
  const lab = interpolate(f, [2, 18], [0, 1], { ...C, easing: OUT }), un = interpolate(f, [24, 40], [0, 1], { ...C, easing: OUT });
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', paddingBottom: H * 0.12 }}>
      <div style={{ position: 'relative', display: 'flex', alignItems: 'center', justifyContent: 'center', width: ring, height: ring }}>
        <Ring f={f} size={ring} color={t.a} />
        <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          {label ? <div style={{ fontFamily: TITLE, fontWeight: 700, fontSize: 34, letterSpacing: '0.32em', color: t.c, opacity: lab, marginBottom: 6, textAlign: 'center', maxWidth: ring * 0.8 }}>{label}</div> : null}
          <div style={{ ...goldText, fontFamily: TITLE, fontWeight: 900, fontSize: size, lineHeight: 1, transform: `scale(${0.9 + 0.1 * p})` }}>{txt}</div>
          {unit ? <div style={{ fontFamily: TITLE, fontWeight: 900, fontSize: Math.min(76, fit([unit], ring * 0.8, 76, 0.8)), letterSpacing: '0.12em', color: '#F4E7C6', opacity: un,
            transform: `translateY(${(1 - un) * 20}px)`, marginTop: 8 }}>{unit}</div> : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

const Journey: React.FC<{ f: number; from: string; to: string; label?: string; tone: string }> = ({ f, from, to, label, tone }) => {
  const { width: W, height: H } = useVideoConfig();
  const t = TONE[tone] ?? TONE.gold;
  const ax = W * 0.18, ay = H * 0.62, bx = W * 0.82, by = H * 0.3;
  const d = `M${ax},${ay} C${W * 0.15},${H * 0.42} ${W * 0.6},${H * 0.55} ${W * 0.55},${H * 0.42} S${W * 0.9},${H * 0.36} ${bx},${by}`;
  const p = interpolate(f, [8, 70], [0, 1], { ...C, easing: Easing.inOut(Easing.cubic) });
  const lab = interpolate(f, [0, 16], [0, 1], { ...C, easing: OUT });
  const pin = (x: number, y: number, name: string, on: number, up: boolean) => (
    <div style={{ position: 'absolute', left: x - 200, top: y + (up ? -120 : 26), width: 400, textAlign: 'center', opacity: on, transform: `translateY(${(1 - on) * 14}px)` }}>
      <div style={{ fontFamily: TITLE, fontWeight: 900, fontSize: fit([name], 380, 46, 0.8), letterSpacing: '0.12em', color: '#F4E7C6', textShadow: '0 3px 0 #000' }}>{name}</div>
    </div>
  );
  return (
    <AbsoluteFill>
      <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
        {Array.from({ length: 9 }).map((_, i) => <path key={i} d={`M0,${H * (0.22 + i * 0.07)} C${W * 0.3},${H * (0.18 + i * 0.07) + Math.sin(i) * 40} ${W * 0.7},${H * (0.27 + i * 0.07)} ${W},${H * (0.2 + i * 0.07)}`} fill="none" stroke={t.a} strokeOpacity={0.12} strokeWidth={1.5} />)}
        <path d={d} fill="none" stroke={t.a} strokeOpacity={0.25} strokeWidth={4} strokeDasharray="2 14" strokeLinecap="round" />
        <path d={d} fill="none" stroke="url(#jg)" strokeWidth={7} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} style={{ filter: `drop-shadow(0 0 10px ${t.a})` }} />
        <defs><linearGradient id="jg" x1="0" x2="1"><stop offset="0" stopColor="#8E6620" /><stop offset="1" stopColor="#FFF1C1" /></linearGradient></defs>
        <circle cx={ax} cy={ay} r={14} fill="#0B0906" stroke="#E9C46A" strokeWidth={4} />
        <circle cx={bx} cy={by} r={14 + 6 * Math.max(0, p - 0.95) * 20} fill={p > 0.98 ? '#E9C46A' : '#0B0906'} stroke="#E9C46A" strokeWidth={4} />
      </svg>
      <Marker f={f} p={p} d={d} />
      {pin(ax, ay, from, lab, false)}
      {pin(bx, by, to, interpolate(f, [60, 76], [0, 1], C), true)}
      {label ? <div style={{ position: 'absolute', left: 0, right: 0, top: H * 0.14, textAlign: 'center', opacity: lab }}>
        <div style={{ ...goldText, display: 'inline-block', fontFamily: TITLE, fontWeight: 900, fontSize: fit([label], W * 0.86, 76, 0.75), letterSpacing: '0.06em' }}>{label}</div></div> : null}
    </AbsoluteFill>
  );
};

// the travelling light on the path (measured with an offscreen SVG path)
const Marker: React.FC<{ f: number; p: number; d: string }> = ({ p, d }) => {
  let x = 0, y = 0;
  if (typeof document !== 'undefined') {
    const el = document.createElementNS('http://www.w3.org/2000/svg', 'path'); el.setAttribute('d', d);
    const pt = el.getPointAtLength(el.getTotalLength() * p); x = pt.x; y = pt.y;
  }
  return <div style={{ position: 'absolute', left: x - 18, top: y - 18, width: 36, height: 36, borderRadius: '50%', background: 'radial-gradient(circle, #FFF6D8 0%, #E9C46A 45%, transparent 72%)',
    boxShadow: '0 0 40px 12px rgba(233,196,106,0.55)', opacity: p > 0.01 ? 1 : 0 }} />;
};

const Reveal: React.FC<{ f: number; name: string; image?: string; label?: string; dur: number }> = ({ f, name, image, label, dur }) => {
  const { width: W, height: H } = useVideoConfig();
  const burst = interpolate(f, [0, 10, 40], [0, 1, 0.55], C);
  const pic = interpolate(f, [4, 30], [0, 1], { ...C, easing: OUT });
  const words = (name || 'THE LEGEND').split(' ');
  const size = fit(words, W * 0.88, H > W ? 150 : 130, 0.86);
  const shine = interpolate(f, [30, 70], [-40, 140], C);
  const shake = f < 14 ? Math.sin(f * 3.1) * (14 - f) * 0.9 : 0;
  const frameW = Math.min(W * 0.62, H * 0.34), frameH = frameW * 1.28;
  return (
    <AbsoluteFill style={{ transform: `translate(${shake}px, ${shake * 0.6}px) scale(${1 + interpolate(f, [0, dur + 10], [0, 0.05], C)})` }}>
      <AbsoluteFill style={{ background: `conic-gradient(from ${f * 0.6}deg at 50% 38%, ${Array.from({ length: 18 }).map((_, i) => `${i % 2 ? 'transparent' : 'rgba(240,207,120,0.22)'} ${i * 20}deg ${(i + 1) * 20}deg`).join(',')})`,
        opacity: burst, maskImage: 'radial-gradient(circle at 50% 38%, black 10%, transparent 65%)', WebkitMaskImage: 'radial-gradient(circle at 50% 38%, black 10%, transparent 65%)' } as React.CSSProperties} />
      <AbsoluteFill style={{ background: 'radial-gradient(circle at 50% 38%, rgba(255,236,180,0.55) 0%, transparent 45%)', opacity: burst }} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: H * 0.09, textAlign: 'center', fontFamily: TITLE, fontWeight: 700, fontSize: 38, letterSpacing: '0.5em', color: '#E9C46A',
        opacity: interpolate(f, [6, 20], [0, 1], C) }}>{label || 'THE LEGEND'}</div>
      {image ? (
        <div style={{ position: 'absolute', left: (W - frameW) / 2, top: H * 0.16, width: frameW, height: frameH, borderRadius: `${frameW / 2}px ${frameW / 2}px 18px 18px`,
          overflow: 'hidden', border: '6px solid #C9A24A', boxShadow: '0 0 0 3px #0B0906, 0 0 0 6px #8E6620, 0 30px 90px rgba(0,0,0,0.8), 0 0 80px rgba(233,196,106,0.35)',
          opacity: pic, transform: `scale(${0.86 + 0.14 * pic})` }}>
          <Img src={staticFile(image)} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: `sepia(0.3) contrast(1.1) blur(${(1 - pic) * 12}px) brightness(${0.6 + 0.4 * pic})` }} />
        </div>
      ) : null}
      <div style={{ position: 'absolute', left: 0, right: 0, top: image ? H * 0.16 + frameH + 40 : H * 0.34, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        {words.map((w, i) => {
          const d = 16 + i * 8, p = interpolate(f, [d, d + 16], [0, 1], { ...C, easing: OUT });
          return <div key={i} style={{ position: 'relative', fontFamily: DECO, fontWeight: 900, fontSize: size, lineHeight: 1.05, opacity: p,
            transform: `translateY(${(1 - p) * 40}px) scale(${1.25 - 0.25 * p})`, letterSpacing: `${0.02 + (1 - p) * 0.3}em` }}>
            <span style={{ ...goldText }}>{w}</span>
            <span style={{ position: 'absolute', inset: 0, background: `linear-gradient(100deg, transparent ${shine - 15}%, rgba(255,255,255,0.85) ${shine}%, transparent ${shine + 15}%)`,
              WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent' } as React.CSSProperties}>{w}</span>
          </div>;
        })}
        <div style={{ height: 18 }} />
        <Ornament w={W * 0.7} p={interpolate(f, [30, 50], [0, 1], { ...C, easing: OUT })} />
      </div>
    </AbsoluteFill>
  );
};

const Cta: React.FC<{ f: number; emblem?: string }> = ({ f, emblem }) => {
  const { width: W, height: H } = useVideoConfig();
  const p = interpolate(f, [0, 20], [0, 1], { ...C, easing: OUT });
  const e = Math.min(W * 0.5, H * 0.26);
  return (
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center', flexDirection: 'column' }}>
      {emblem ? <div style={{ width: e, height: e, borderRadius: '50%', overflow: 'hidden', border: '5px solid #C9A24A', boxShadow: '0 0 90px rgba(233,196,106,0.45)',
        transform: `scale(${0.7 + 0.3 * p}) rotate(${(1 - p) * -20}deg)`, opacity: p }}><Img src={staticFile(emblem)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} /></div> : null}
      <div style={{ height: 40 }} />
      <div style={{ fontFamily: TITLE, fontWeight: 700, fontSize: 44, letterSpacing: '0.5em', color: '#F4E7C6', opacity: interpolate(f, [10, 24], [0, 1], C) }}>FOLLOW</div>
      <div style={{ ...goldText, fontFamily: DECO, fontWeight: 900, fontSize: fit([BRAND_UP || ' '], W * 0.9, 120, 0.82), opacity: interpolate(f, [14, 30], [0, 1], C),
        transform: `translateY(${interpolate(f, [14, 30], [24, 0], C)}px)` }}>{BRAND_UP}</div>
      <div style={{ height: 18 }} />
      <Ornament w={W * 0.7} p={interpolate(f, [24, 44], [0, 1], { ...C, easing: OUT })} />
      <div style={{ marginTop: 18, fontFamily: CAP, fontStyle: 'italic', fontWeight: 800, fontSize: 40, color: '#D9C9A3', opacity: interpolate(f, [30, 46], [0, 1], C) }}>the legends history forgot</div>
    </AbsoluteFill>
  );
};

const ChapterCard: React.FC<{ f: number; n: number; title: string }> = ({ f, n, title }) => {
  const { width: W, height: H } = useVideoConfig();
  const o = interpolate(f, [0, 8, 48, 62], [0, 1, 1, 0], C);
  const p = interpolate(f, [2, 22], [0, 1], { ...C, easing: OUT });
  const lines = splitLines(title, 14);
  return (
    <AbsoluteFill style={{ opacity: o, background: 'rgba(4,3,5,0.82)', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', paddingBottom: H * 0.08 }}>
      <div style={{ fontFamily: TITLE, fontWeight: 700, fontSize: 40, letterSpacing: '0.6em', color: '#C9A24A', marginBottom: 20 }}>CHAPTER {ROMAN[n] || n}</div>
      <Ornament w={W * 0.62} p={p} />
      <div style={{ height: 20 }} />
      {lines.map((l, i) => <div key={i} style={{ ...goldText, fontFamily: TITLE, fontWeight: 900, fontSize: fit(lines, W * 0.86, 120, 0.78), lineHeight: 1.08,
        opacity: p, letterSpacing: `${0.03 + (1 - p) * 0.2}em` }}>{l}</div>)}
    </AbsoluteFill>
  );
};

// ── captions: one short phrase at a time, the spoken word in gold ──
const Captions: React.FC<{ f: number; words: SagaWord[]; sc?: SagaScene }> = ({ f, words, sc }) => {
  const { width: W, height: H } = useVideoConfig();
  if (!sc || sc.g.type === 'cta' || sc.g.type === 'reveal' || f < sc.sf - 2) return null;
  const ws = words.filter((w) => w.f >= sc.sf - 2 && w.f <= sc.ef + 2);
  if (!ws.length) return null;
  const groups: SagaWord[][] = [];
  ws.forEach((w) => { const g = groups[groups.length - 1];
    if (!g || g.length >= 6 || g.map((x) => x.w).join(' ').length > 24 || (g.length >= 3 && /[,.;:!?—]$/.test(g[g.length - 1].w))) groups.push([w]); else g.push(w); });
  let gi = 0; groups.forEach((g, i) => { if (g[0].f <= f) gi = i; });
  const g = groups[gi];
  const enter = interpolate(f, [g[0].f - 1, g[0].f + 6], [0, 1], { ...C, easing: OUT });
  const size = H > W ? 64 : 56;
  return (
    <div style={{ position: 'absolute', left: W * 0.06, right: W * 0.06, top: H > W ? H * 0.73 : H * 0.78, display: 'flex', flexWrap: 'wrap', justifyContent: 'center',
      columnGap: size * 0.3, rowGap: 4, opacity: enter, transform: `translateY(${(1 - enter) * 16}px)` }}>
      {g.map((w, i) => {
        const on = w.f <= f && (i === g.length - 1 || g[i + 1].f > f);
        const done = w.f <= f;
        return <span key={i} style={{ fontFamily: CAP, fontWeight: 800, fontSize: size, lineHeight: 1.2, whiteSpace: 'nowrap',
          color: on ? '#F2CE6E' : done ? '#FFFFFF' : 'rgba(255,255,255,0.5)', textShadow: '0 3px 0 rgba(0,0,0,0.85), 0 0 20px rgba(0,0,0,0.95)' }}>{w.w}</span>;
      })}
    </div>
  );
};

const SceneView: React.FC<{ sc: SagaScene; i: number; first: boolean }> = ({ sc, i, first }) => {
  const f = useCurrentFrame();
  const g = sc.g, tone = g.tone || 'gold';
  const fade = first ? 1 : interpolate(f, [0, 10], [0, 1], C);
  const body = g.type === 'image' && g.image ? <ImageShot f={f} dur={sc.dur} src={g.image} i={i} tone={tone} />
    : g.type === 'number' ? <><Backdrop f={f} tone={tone} seed={i} /><Counter f={f} value={g.value || 0} unit={g.unit} label={g.label} tone={tone} /></>
    : g.type === 'year' ? <><Backdrop f={f} tone={tone} seed={i} /><Counter f={f} value={g.value || 0} label={g.label} year tone={tone} /></>
    : g.type === 'journey' ? <><Backdrop f={f} tone={tone} seed={i} /><Journey f={f} from={g.from || ''} to={g.to || ''} label={g.label} tone={tone} /></>
    : g.type === 'reveal' ? <><Backdrop f={f} tone="royal" seed={i} /><Reveal f={f} name={g.name || ''} image={g.image} label={g.label} dur={sc.dur} /></>
    : g.type === 'cta' ? <><Backdrop f={f} tone="gold" seed={i} /><Cta f={f} emblem={g.emblem} /></>
    : <><Backdrop f={f} tone={tone} seed={i} /><Statement f={f} text={g.text || ''} dur={sc.dur} /></>;
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      {body}
      {g.chapter ? <ChapterCard f={f} n={g.chapter.n} title={g.chapter.title} /> : null}
    </AbsoluteFill>
  );
};

export const SagaEpisode: React.FC<{ scenes: SagaScene[]; words: SagaWord[]; total: number }> = ({ scenes, words, total }) => {
  const f = useCurrentFrame();
  const { width: W, height: H } = useVideoConfig();
  const cur = scenes.find((s) => f >= s.from && f < s.from + s.dur) ?? scenes[scenes.length - 1];
  const reveal = scenes.find((s) => s.g.type === 'reveal');
  return (
    <AbsoluteFill style={{ background: '#060508' }}>
      {scenes.map((sc, i) => (
        <Sequence key={sc.id} from={sc.from} durationInFrames={sc.dur + (i < scenes.length - 1 ? 10 : 0)} layout="none">
          <SceneView sc={sc} i={i} first={i === 0} />
        </Sequence>
      ))}
      <Grain f={f} />
      <Captions f={f} words={words} sc={cur} />
      {/* the brand mark and a thin gold progress line */}
      <div style={{ position: 'absolute', left: 0, right: 0, top: H > W ? 88 : 40, textAlign: 'center', fontFamily: TITLE, fontWeight: 700, fontSize: 26, letterSpacing: '0.55em',
        color: 'rgba(233,196,106,0.75)', opacity: cur?.g.type === 'cta' ? 0 : 1 }}>{BRAND_UP}</div>
      <div style={{ position: 'absolute', left: 0, top: 0, height: 5, width: `${(f / Math.max(1, total)) * 100}%`, background: 'linear-gradient(90deg, #8E6620, #F0CF78)' }} />
      {/* sound: a low royal drone under the story, a whoosh into pictures, a hit on chapters, a riser and a boom on the reveal */}
      <Audio src={staticFile('saga/drone.wav')} loop volume={(fr) => interpolate(fr, [0, 45, Math.max(46, total - 60), Math.max(47, total)], [0, 0.13, 0.13, 0], C)} />
      {scenes.map((sc, i) => (
        <React.Fragment key={`x${sc.id}`}>
          {i > 0 && sc.g.type === 'image' && scenes[i - 1].g.type !== 'image' ? <Sequence from={Math.max(0, sc.from - 6)} durationInFrames={30} layout="none"><Audio src={staticFile('sfx/whoosh.wav')} volume={0.14} /></Sequence> : null}
          {sc.g.chapter ? <Sequence from={sc.from} durationInFrames={40} layout="none"><Audio src={staticFile('sfx/hit.wav')} volume={0.22} /></Sequence> : null}
        </React.Fragment>
      ))}
      {reveal ? <>
        <Sequence from={Math.max(0, reveal.from - 50)} durationInFrames={60} layout="none"><Audio src={staticFile('sfx/riser.wav')} volume={0.22} /></Sequence>
        <Sequence from={reveal.from} durationInFrames={90} layout="none"><Audio src={staticFile('saga/boom.wav')} volume={0.4} /></Sequence>
      </> : null}
    </AbsoluteFill>
  );
};
