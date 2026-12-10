// GRIT talking head (locked style, from the grit-talking-head-style skill). Data-driven: core/talkhead.py writes
// talkhead.json (word timings, panel schedule, scenes with every item's time already resolved from the speech).
// Layout 1080x1920: person 765 wide bottom-centre over torn paper panels (top edge y=905), captions y 770-900, graphics
// zone y 170-740, lime progress line at y=150, grain 5%. Easing bezier(0.16,1,0.3,1) everywhere. No glow, no bounce.
import React from 'react';
import { AbsoluteFill, Easing, Img, OffthreadVideo, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from 'remotion';
import '@fontsource-variable/archivo/wdth.css';
import '@fontsource-variable/jetbrains-mono/wght.css';
import data from './talkhead.json';

type Word = { w: string; s: number; e: number };
type Panel = { a: number; c: string; rot: number; x: number; seed: number };
type Scene = { a: number; b: number; type: string; [k: string]: any };
type D = { duration: number; words: Word[]; panels: Panel[]; scenes: Scene[]; person: { src: string; frames?: boolean } | null; grain: string | null; brand: string };
export const TH = data as unknown as D;
export const TALKHEAD_FRAMES = Math.max(30, TH.duration || 90);

const C: Record<string, string> = { obs: '#101211', deep: '#171C18', graph: '#252A26', white: '#E9ECE7', sage: '#788078', lime: '#83A94B', olive: '#6B8F3D',
  neon: '#A6FF4D', teal: '#3E9A8C', ochre: '#D9A441', orange: '#E8742E', red: '#C4513F', bone: '#D8D0BE', line: '#3A423C' };
const col = (k?: string, d = 'white') => C[k ?? d] ?? (k && k.startsWith('#') ? k : C[d]);
const FH = "'Archivo Variable', 'Archivo', sans-serif";
const FM = "'JetBrains Mono Variable', 'JetBrains Mono', monospace";
const head = (size: number, extra = {}) => ({ fontFamily: FH, fontWeight: 800, fontStretch: '78%', textTransform: 'uppercase' as const, letterSpacing: '-0.01em', lineHeight: 0.9, fontSize: size, whiteSpace: 'nowrap' as const, ...extra });
const mono = (size: number, extra = {}) => ({ fontFamily: FM, fontWeight: 700, textTransform: 'uppercase' as const, letterSpacing: '0.12em', fontSize: size, ...extra });
const OUT = Easing.bezier(0.16, 1, 0.3, 1);

if (typeof document !== 'undefined') {  // wait for the fonts before the first frame
  const h = delayRender('talkhead fonts');
  Promise.all([(document as any).fonts.load(`800 100px 'Archivo Variable'`), (document as any).fonts.load(`700 40px 'JetBrains Mono Variable'`)])
    .catch(() => null).finally(() => continueRender(h));
}

const useT = () => useCurrentFrame() / 30;
const useA = () => { const t = useT(); return (t0: number, d = 0.45) => interpolate(t, [t0, t0 + d], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: OUT }); };
const typed = (s: string, t: number, t0: number, cps: number) => s.slice(0, Math.max(0, Math.min(s.length, Math.floor((t - t0) * cps))));
const fit = (s: string, big: number, w = 940) => Math.max(56, Math.min(big, Math.floor(w / Math.max(1, (s || '').length) / 0.6)));  // condensed caps ≈ 0.6 em wide

// ── primitives (as in Talk.reference.tsx) ──
const Pop: React.FC<any> = ({ at, d = 0.45, dist = 44, dx = 0, style, children }) => {
  const a = useA()(at, d);
  return <div style={{ position: 'absolute', opacity: a, transform: `translate(${(1 - a) * dx}px, ${(1 - a) * dist}px)`, ...style }}>{children}</div>;
};
const Tag: React.FC<any> = ({ bg = C.lime, color = C.obs, children, style, rot = 0 }) => (
  <div style={{ ...mono(24, { color, background: bg, padding: '10px 18px', borderRadius: 6, display: 'inline-block', transform: `rotate(${rot}deg)` }), ...style }}>{children}</div>);
const Tape: React.FC<any> = ({ color = C.ochre, rot = -8, style }) => <div style={{ position: 'absolute', width: 120, height: 34, background: color, opacity: 0.92, transform: `rotate(${rot}deg)`, ...style }} />;
const rnd = (seed: number) => { let s = seed; return () => (s = (s * 16807) % 2147483647) / 2147483647; };
const torn = (w: number, seed: number, amp = 9, step = 24) => { const r = rnd(seed); const pts: string[] = [];
  for (let x = 0; x <= w; x += step) pts.push(`${x}px ${Math.round(r() * amp)}px`); pts.push(`${w}px 4000px`, `0px 4000px`); return `polygon(${pts.join(',')})`; };
const grid = (a: number) => `linear-gradient(rgba(16,18,17,${a}) 1px, transparent 1px), linear-gradient(90deg, rgba(16,18,17,${a}) 1px, transparent 1px)`;
const TagAt: React.FC<{ tag?: any; y?: number }> = ({ tag, y = 190 }) => tag && tag.text ? <Pop at={tag.at} dist={20} style={{ left: 70, top: y }}><Tag bg={col(tag.bg, 'lime')} color={col(tag.color, 'obs')} rot={tag.rot || 0}>{tag.text}</Tag></Pop> : null;

// ── persistent layers ──
const Panel: React.FC<{ p: Panel; enter: number }> = ({ p, enter }) => (
  <div style={{ position: 'absolute', left: 40 + p.x, top: 905, width: 1000, height: 1300, transform: `translateY(${(1 - enter) * 300}px) rotate(${p.rot}deg)`, transformOrigin: '50% 0' }}>
    <div style={{ position: 'absolute', inset: 0, background: col(p.c), backgroundImage: grid(p.c === 'bone' ? 0.08 : 0.12), backgroundSize: '40px 40px', clipPath: torn(1000, p.seed) }} />
    <Tape color={C.ochre} rot={-12} style={{ left: 30, top: -10 }} />
    <Tape color={p.c === 'bone' ? C.lime : C.bone} rot={9} style={{ right: 40, top: -14 }} />
  </div>);
const panelAt = (t: number) => TH.panels.reduce((m, p, i) => (t >= p.a ? i : m), 0);
const Background: React.FC = () => {
  const t = useT(); if (!TH.panels.length) return <AbsoluteFill style={{ background: C.obs }} />;
  const idx = panelAt(t);
  const enter = interpolate(t, [TH.panels[idx].a, TH.panels[idx].a + 0.4], [idx === 0 ? 1 : 0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: OUT });
  return <AbsoluteFill style={{ background: C.obs }}>
    <AbsoluteFill style={{ backgroundImage: `radial-gradient(${C.graph} 2.2px, transparent 2.6px)`, backgroundSize: '54px 54px', opacity: 0.9 }} />
    {idx > 0 && <Panel p={TH.panels[idx - 1]} enter={1} />}
    <Panel p={TH.panels[idx]} enter={enter} />
  </AbsoluteFill>;
};
const Person: React.FC = () => {
  const f = useCurrentFrame(); const t = f / 30;
  if (!TH.person) return null;
  const idx = panelAt(t); const nextA = TH.panels[idx + 1]?.a ?? TH.duration / 30;
  const drift = TH.panels.length ? interpolate(t, [TH.panels[idx]?.a ?? 0, nextA], [0, 0.012], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : 0;
  const s = (idx % 2 ? 1.035 : 1.0) + drift;
  return <div style={{ position: 'absolute', left: 157, bottom: 0, width: 765, height: 1112, transformOrigin: '50% 100%', transform: `scale(${s})` }}>
    <OffthreadVideo src={staticFile(TH.person.src)} transparent muted style={{ width: '100%', height: '100%' }} />
  </div>;
};

// ── captions: 3 words max, active word lime + 10% pop, future words 55% ──
const chunks = (() => { const out: Word[][] = []; let cur: Word[] = [];
  for (const w of TH.words) { cur.push(w); if (/[,.?!]$/.test(w.w) || cur.length >= 3) { out.push(cur); cur = []; } }
  if (cur.length) out.push(cur); return out; })();
const Captions: React.FC = () => {
  const t = useT(); let ci = -1;
  for (let i = 0; i < chunks.length; i++) { const s = chunks[i][0].s - 0.03; const nxt = chunks[i + 1] ? chunks[i + 1][0].s - 0.03 : 9999;
    const e = Math.min(nxt, chunks[i][chunks[i].length - 1].e + 0.35); if (t >= s && t < e) ci = i; }
  if (ci < 0) return null;
  const ch = chunks[ci]; const chars = ch.map((w) => w.w).join(' ').length;
  const size = chars > 20 ? 78 : chars > 14 ? 90 : 100;
  const pop = interpolate(t, [ch[0].s - 0.03, ch[0].s + 0.12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: OUT });
  return <div style={{ position: 'absolute', left: 40, right: 40, top: 770, height: 130, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 22, opacity: pop, transform: `translateY(${(1 - pop) * 16}px)` }}>
    {ch.map((w, i) => { const active = t >= w.s && t < w.e; const past = t >= w.e; const k = active ? 1 + 0.1 * Math.max(0, 1 - (t - w.s) * 7) : 1;
      return <span key={i} style={{ ...head(size, { color: active ? C.lime : C.white, opacity: active || past ? 1 : 0.55, WebkitTextStroke: `11px ${C.obs}`, paintOrder: 'stroke fill', transform: `scale(${k})`, display: 'inline-block' }) }}>{w.w.replace(/[,.?!]$/, '')}</span>; })}
  </div>;
};

// ── scene vocabulary ──
const Headline: React.FC<{ s: Scene }> = ({ s }) => {
  const t = useT();
  return <>
    <TagAt tag={s.tag} />
    {(s.lines || []).map((l: any, i: number) => { const size = l.size || fit(l.text, i === 0 ? 200 : 170); const top = 250 + (s.lines.slice(0, i).reduce((h: number, x: any) => h + (x.size || fit(x.text, 200)) * 0.95, 0));
      return <Pop key={i} at={l.at} d={0.55} dist={90} style={{ left: 64, top }}><div style={head(size, { color: col(l.color, i ? 'lime' : 'white') })}>{l.text}{l.mark ? <span style={{ color: col(l.markColor, 'red') }}>{l.mark}</span> : null}</div></Pop>; })}
    {s.clock ? <Pop at={s.clock.at} dist={30} style={{ right: 80, top: 215 }}>
      <svg width="150" height="150" viewBox="0 0 150 150"><circle cx="75" cy="75" r="64" fill="none" stroke={C.white} strokeWidth="8" />
        {[0, 90, 180, 270].map((r) => <line key={r} x1="75" y1="18" x2="75" y2="30" stroke={C.sage} strokeWidth="6" transform={`rotate(${r} 75 75)`} />)}
        <line x1="75" y1="75" x2="75" y2="30" stroke={C.red} strokeWidth="8" strokeLinecap="round" transform={`rotate(${t * 540} 75 75)`} />
        <line x1="75" y1="75" x2="75" y2="48" stroke={C.white} strokeWidth="9" strokeLinecap="round" transform={`rotate(${t * 45} 75 75)`} />
        <circle cx="75" cy="75" r="8" fill={C.white} /></svg></Pop> : null}
  </>;
};
const Chat: React.FC<{ s: Scene }> = ({ s }) => {
  const t = useT(); const A = useA();
  return <>
    <Pop at={s.a + 0.05} dist={60} style={{ left: 90, top: 200, width: 900, height: 430, background: C.graph, borderRadius: 22, border: '2px solid rgba(233,236,231,0.12)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '22px 28px', borderBottom: '2px solid rgba(233,236,231,0.08)' }}>
        {[C.red, C.ochre, C.lime].map((c) => <div key={c} style={{ width: 16, height: 16, borderRadius: 8, background: c }} />)}
        <div style={mono(20, { color: C.sage, marginLeft: 14 })}>{s.header || 'AI AGENT'}</div></div>
      {s.user ? <div style={{ position: 'absolute', right: 28, top: 100, maxWidth: 560, background: C.lime, color: C.obs, borderRadius: 20, padding: '18px 24px', fontFamily: FH, fontWeight: 600, fontSize: 34 }}>{typed(s.user.text, t, s.user.at, 28) || ' '}</div> : null}
      {s.ai ? <div style={{ position: 'absolute', left: 28, top: 205, maxWidth: 680, background: C.deep, color: C.sage, borderRadius: 20, padding: '18px 24px', fontFamily: FH, fontWeight: 500, fontSize: 32, lineHeight: 1.25, opacity: A(s.ai.at - 0.1, 0.2) }}>
        {typed(s.ai.text, t, s.ai.at, 24)}<span style={{ opacity: Math.floor(t * 3) % 2 }}>|</span></div> : null}
    </Pop>
    {s.badge ? <Pop at={s.badge.at} dist={20} style={{ left: 610, top: 176 }}><Tag bg={col(s.badge.bg, 'red')} color={col(s.badge.color, 'white')} rot={4}>{s.badge.text}</Tag></Pop> : null}
    {s.missing ? <Pop at={s.missing.at} dist={50} dx={60} style={{ left: 540, top: 535, width: 450, height: 190, border: `4px dashed ${C.red}`, borderRadius: 18, background: C.graph }}>
      <div style={mono(34, { color: C.white, position: 'absolute', left: 28, top: 34 })}>{s.missing.text}</div>
      <div style={{ position: 'absolute', left: 28, top: 100, width: 290, height: 14, background: C.line, borderRadius: 7 }} />
      <div style={{ position: 'absolute', left: 28, top: 128, width: 200, height: 14, background: C.line, borderRadius: 7 }} />
      <Tag bg={C.red} color={C.white} rot={-5} style={{ position: 'absolute', right: -16, top: -22 }}>{s.missing.tag || 'MISSING'}</Tag></Pop> : null}
  </>;
};
const Strips: React.FC<{ s: Scene }> = ({ s }) => {
  const xs = [70, 150, 60, 120], rots = [-2, 1.6, -1.2, 1.2], tapes = [C.lime, C.ochre, C.teal, C.lime];
  return <>
    <TagAt tag={s.tag} />
    {s.headline ? <Pop at={s.headline.at} d={0.55} dist={90} style={{ left: 64, top: 250 }}><div style={head(fit(s.headline.text, 190), { color: C.white })}>{s.headline.text}{s.headline.mark ? <span style={{ color: C.lime }}>{s.headline.mark}</span> : null}</div></Pop> : null}
    {(s.rows || []).slice(0, 4).map((r: any, i: number) => { const w = Math.min(900, 140 + r.label.length * 36);
      return <Pop key={i} at={r.at - 0.05} dx={-120} dist={0} style={{ left: Math.min(xs[i], 1010 - w), top: 455 + i * 100, width: w, height: 84, background: i % 2 ? C.lime : C.bone }}>
        <div style={{ ...head(66, { color: C.obs, position: 'absolute', left: 24, top: 12 }), transform: `rotate(${rots[i]}deg)` }}>{r.label}</div>
        <Tape color={tapes[i]} rot={rots[i] * 4} style={{ right: -24, top: -14, width: 90, height: 28 }} /></Pop>; })}
  </>;
};
const FileCard: React.FC<{ s: Scene }> = ({ s }) => {
  const A = useA(); const fa = s.file?.at ?? s.a + 0.3;
  return <>
    <TagAt tag={s.tag} />
    {s.headline ? <Pop at={s.headline.at} d={0.55} dist={90} style={{ left: 64, top: 250 }}><div style={head(fit(s.headline.text, 168), { color: C.white })}>{s.headline.text}</div></Pop> : null}
    <Pop at={fa} dist={60} style={{ left: 70, top: 450, width: 410, height: 270, background: C.graph, borderRadius: 20 }}>
      <div style={{ height: 70, background: C.lime, borderRadius: '20px 20px 0 0', display: 'flex', alignItems: 'center', padding: '0 24px', gap: 14 }}>
        <svg width="34" height="34" viewBox="0 0 34 34"><path d="M6 4h16l8 8v18H6z" fill="none" stroke={C.obs} strokeWidth="3" strokeLinejoin="round" /><path d="M22 4v8h8" fill="none" stroke={C.obs} strokeWidth="3" /></svg>
        <div style={mono(30, { color: C.obs })}>{s.file?.name || 'FILE'}</div></div>
      {[300, 340, 250, 320].map((w, i) => <div key={i} style={{ position: 'absolute', left: 26, top: 100 + i * 36, width: w * A(fa + 0.3 + i * 0.12, 0.35), height: 14, background: i === 0 ? C.lime : C.line, borderRadius: 7 }} />)}
    </Pop>
    {s.before ? <Pop at={s.before.at} dist={30} dx={60} style={{ left: 520, top: 455, width: 490 }}>
      <div style={mono(20, { color: C.bone, opacity: 0.8 })}>{s.before.label || 'BEFORE'}</div>
      <div style={{ marginTop: 8, background: C.deep, color: C.sage, borderRadius: 18, padding: '16px 22px', fontFamily: FH, fontWeight: 500, fontSize: 28 }}>{s.before.text}</div></Pop> : null}
    {s.after ? <Pop at={s.after.at} dist={30} dx={60} style={{ left: 520, top: 595, width: 490 }}>
      <div style={mono(20, { color: C.bone, opacity: 0.8 })}>{s.after.label || 'AFTER'}</div>
      <div style={{ marginTop: 8, background: C.graph, color: C.white, borderRadius: 18, padding: '16px 22px', fontFamily: FH, fontWeight: 600, fontSize: 28, border: `3px solid ${C.lime}` }}>{s.after.text}</div></Pop> : null}
  </>;
};
const Stack: React.FC<{ s: Scene }> = ({ s }) => {
  const t = useT(); const accents = [C.lime, C.ochre, C.neon, C.teal];
  const rows = (s.rows || []).slice(0, 3);
  return <>
    <TagAt tag={s.tag} y={182} />
    {rows.map((r: any, i: number) => <Pop key={i} at={r.at - 0.1} dist={50} style={{ left: 70, top: 240 + i * 160, width: 940, height: 140, background: C.graph, borderRadius: 20, border: '2px solid rgba(233,236,231,0.12)' }}>
      <div style={mono(34, { color: accents[i], position: 'absolute', left: 28, top: 50 })}>{r.n || String(i + 1).padStart(2, '0')}</div>
      <div style={head(fit(r.title, 74, 760), { color: C.white, position: 'absolute', left: 120, top: r.sub || (i === rows.length - 1 && s.chips) ? 22 : 34 })}>{r.title}</div>
      {i === rows.length - 1 && s.chips ? <div style={{ position: 'absolute', left: 122, top: 88, display: 'flex', gap: 12 }}>
        {s.chips.map((c: any) => { const on = t >= c.at - 0.05; return <div key={c.label} style={{ ...mono(22, { padding: '8px 16px', borderRadius: 6, background: on ? C.lime : C.graph, color: on ? C.obs : C.sage }) }}>{c.label}</div>; })}</div>
        : r.sub ? <div style={mono(20, { color: C.sage, position: 'absolute', left: 122, top: 100 })}>{r.sub}</div> : null}
      <div style={{ position: 'absolute', right: 0, top: 0, width: 10, height: 140, background: accents[i], borderRadius: '0 20px 20px 0' }} /></Pop>)}
  </>;
};
const Calendar: React.FC<{ s: Scene }> = ({ s }) => {
  const A = useA(); const n = Math.max(7, Math.min(28, s.cells || 14));
  return <>
    <TagAt tag={s.tag} />
    <Pop at={s.big.at} d={0.55} dist={90} style={{ left: 60, top: 240 }}><div style={head(330, { color: C.white })}>{s.big.text}</div></Pop>
    <Pop at={s.unit.at} d={0.55} dist={90} style={{ left: 60 + 160 * String(s.big.text).length, top: 290 }}><div style={head(fit(s.unit.text, 170, 900 - 160 * String(s.big.text).length), { color: C.lime })}>{s.unit.text}</div></Pop>
    <div style={{ position: 'absolute', left: 70, top: 560, display: 'grid', gridTemplateColumns: 'repeat(7, 118px)', gap: 10 }}>
      {Array.from({ length: n }).map((_, i) => { const on = A(s.at + 0.3 + i * 0.07, 0.15);
        return <div key={i} style={{ height: 62, borderRadius: 8, background: i % 7 > 4 ? C.deep : C.graph, opacity: 0.35 + 0.65 * on, position: 'relative', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', inset: 0, background: C.lime, transform: `scaleX(${on})`, transformOrigin: '0 50%', opacity: i % 7 > 4 ? 0.5 : 1 }} /></div>; })}
    </div>
  </>;
};
const Chips: React.FC<{ s: Scene }> = ({ s }) => {
  const A = useA(); const items = (s.items || []).slice(0, 8);
  return <>
    <TagAt tag={s.tag} />
    <div style={{ position: 'absolute', left: 70, top: 270, width: 940, display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 16 }}>
      {items.map((n: any, i: number) => { const a = A(n.at ?? s.at + i * 0.13, 0.35); const pain = s.pain ? A(s.pain.at + 0.15 + i * 0.1, 0.25) : 0;
        return <div key={i} style={{ height: 100, background: C.graph, borderRadius: 16, position: 'relative', opacity: a, transform: `translateX(${(1 - a) * (i % 2 ? 60 : -60)}px)`, display: 'flex', alignItems: 'center', padding: '0 26px' }}>
          <div style={head(fit(n.label, 52, 400), { color: C.white })}>{n.label}</div>
          {s.pain ? <div style={{ position: 'absolute', right: 18, top: 18, ...mono(16, { background: C.red, color: C.white, padding: '6px 10px', borderRadius: 5, opacity: pain, transform: `scale(${0.6 + 0.4 * pain})` }) }}>{s.pain.text}</div> : null}
        </div>; })}
    </div>
  </>;
};
const Counter: React.FC<{ s: Scene }> = ({ s }) => {
  const t = useT(); const A = useA(); const cells = Math.max(25, Math.min(100, s.cells || 100));
  const n = Math.round(interpolate(t, [s.at + 0.2, s.at + 2.2], [0, s.value || 100], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: OUT }));
  return <>
    <TagAt tag={s.tag} />
    <div style={{ position: 'absolute', left: 60, top: 235, ...head(300, { color: C.lime }) }}>{s.prefix || ''}{n.toLocaleString('en-US')}<span style={{ color: C.white }}>{s.suffix || ''}</span></div>
    {s.label ? (() => { const numW = 60 + 300 * 0.6 * (String(s.value || 100).length + (s.prefix || '').length + (s.suffix || '').length) + 30; const left = Math.min(720, numW);
      const lines = s.label.text.split(' '); const longest = lines.reduce((m: number, x: string) => Math.max(m, x.length), 1);
      return <Pop at={s.label.at} dist={30} style={{ left, top: 300 }}><div style={head(fit('x'.repeat(longest), 96, 1010 - left), { color: C.white, whiteSpace: 'pre-line' })}>{lines.join('\n')}</div></Pop>; })() : null}
    <div style={{ position: 'absolute', left: 70, top: 560, display: 'grid', gridTemplateColumns: 'repeat(25, 32px)', gap: 5 }}>
      {Array.from({ length: cells }).map((_, i) => { const a = A(s.at + 0.2 + i * 0.02, 0.1); return <div key={i} style={{ height: 32, borderRadius: 5, background: i % 13 === 0 ? C.white : C.lime, opacity: 0.25 + 0.75 * a }} />; })}
    </div>
  </>;
};
const Download: React.FC<{ s: Scene }> = ({ s }) => {
  const t = useT(); const bob = Math.sin(t * 6) * 4; const L = s.lines || [];
  return <>
    <TagAt tag={s.tag} />
    {L[0] ? <Pop at={L[0].at} d={0.5} dist={90} style={{ left: 64, top: 250 }}><div style={head(fit(L[0].text, 210), { color: C.white })}>{L[0].text}</div></Pop> : null}
    {L[1] ? <Pop at={L[1].at} d={0.5} dist={90} style={{ left: 64, top: 430 }}><div style={head(fit(L[1].text, 130), { color: C.lime })}>{L[1].text}</div></Pop> : null}
    <Pop at={s.card.at} dist={40} dx={50} style={{ left: 560, top: 600, width: 440, height: 130, background: C.graph, borderRadius: 20 }}>
      <div style={mono(24, { color: C.bone, position: 'absolute', left: 26, top: 26 })}>{s.card.sub}</div>
      <div style={head(44, { color: C.white, position: 'absolute', left: 26, top: 66 })}>{s.card.title}</div>
      <svg width="56" height="56" viewBox="0 0 56 56" style={{ position: 'absolute', right: 26, top: 38 + bob }}><path d="M28 8v30M14 26l14 14 14-14M10 48h36" fill="none" stroke={C.lime} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round" /></svg>
    </Pop>
  </>;
};
const Comment: React.FC<{ s: Scene }> = ({ s }) => {
  const t = useT(); const word = typed(s.word || 'YES', t, s.at + 0.1, 8); const L = s.lines || [];
  return <>
    <TagAt tag={s.tag} />
    <Pop at={s.at} dist={60} style={{ left: 70, top: 260, width: 940, height: 130, background: C.graph, borderRadius: 65, display: 'flex', alignItems: 'center', padding: '0 28px', gap: 22 }}>
      <div style={{ width: 74, height: 74, borderRadius: 37, background: C.lime }} />
      <div style={head(78, { color: C.white, flex: 1 })}>{word}<span style={{ opacity: Math.floor(t * 3) % 2, color: C.lime }}>|</span></div>
      <div style={{ ...mono(26, { background: C.lime, color: C.obs, padding: '16px 26px', borderRadius: 40, transform: `scale(${1 + 0.12 * Math.max(0, 1 - Math.abs(t - (s.send_at || s.at + 1)) * 3)})` }) }}>{s.button || 'SEND'}</div>
    </Pop>
    {L.length ? <Pop at={L[0].at} d={0.5} dist={70} style={{ left: 64, top: 440 }}><div style={head(fit(L[0].text, 116), { color: C.lime })}>{L[0].text}{L[1] ? <><br /><span style={{ color: C.white }}>{L[1].text}</span></> : null}</div></Pop> : null}
  </>;
};
// his own pictures and clips, framed like the reference's cards
const Media: React.FC<{ s: Scene }> = ({ s }) => {
  const t = useT(); const A = useA(); const z = 1 + 0.04 * Math.min(1, Math.max(0, (t - s.at) / Math.max(1, s.b - s.at)));
  const top = s.headline ? 330 : 240; const h = 730 - top;
  return <>
    <TagAt tag={s.tag} />
    {s.headline ? <Pop at={s.headline.at} d={0.5} dist={60} style={{ left: 64, top: 236 }}><div style={head(fit(s.headline.text, 92), { color: C.white })}>{s.headline.text}</div></Pop> : null}
    <Pop at={s.at} dist={60} style={{ left: 70, top, width: 940, height: h, background: C.graph, borderRadius: 20, overflow: 'hidden', border: '2px solid rgba(233,236,231,0.12)' }}>
      <div style={{ position: 'absolute', inset: 0, transform: `scale(${z})` }}>
        {s.image ? <Img src={staticFile(s.src)} style={{ width: '100%', height: '100%', objectFit: s.fit || 'cover', objectPosition: s.focus || '50% 30%' }} />
          : <OffthreadVideo src={staticFile(s.src)} startFrom={Math.round((s.start || 0) * 30)} muted style={{ width: '100%', height: '100%', objectFit: s.fit || 'cover' }} />}
      </div>
      {s.label ? <div style={{ position: 'absolute', left: 0, bottom: 0, ...mono(22, { background: C.lime, color: C.obs, padding: '10px 18px', borderRadius: '0 12px 0 0', opacity: A(s.at + 0.35, 0.3) }) }}>{s.label}</div> : null}
    </Pop>
  </>;
};
const Closing: React.FC<{ s: Scene }> = ({ s }) => <>
  {(s.lines || []).map((l: any, i: number) => <Pop key={i} at={l.at} d={0.55} dist={90} style={{ left: 64, top: 300 + i * 170 }}><div style={head(fit(l.text, 170), { color: col(l.color, i ? 'lime' : 'white') })}>{l.text}</div></Pop>)}
  <Pop at={s.at} dist={20} style={{ left: 70, top: 700 }}><div style={mono(20, { color: C.bone })}>{s.line || TH.brand}</div></Pop>
</>;
const SCENES: Record<string, React.FC<{ s: Scene }>> = { headline: Headline, chat: Chat, strips: Strips, file: FileCard, stack: Stack, calendar: Calendar,
  chips: Chips, counter: Counter, download: Download, comment: Comment, media: Media, closing: Closing };
const SceneBox: React.FC<{ s: Scene }> = ({ s }) => {
  const t = useT(); if (t < s.a || t >= s.b) return null;
  const k = interpolate(t, [s.b - 0.2, s.b], [1, 0], { extrapolateLeft: 'clamp' });
  const R = SCENES[s.type] || Headline;
  return <AbsoluteFill style={{ opacity: k, transform: `translateY(${(1 - k) * -30}px)` }}><R s={s} /></AbsoluteFill>;
};

export const TalkHead: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ background: C.obs }}>
    <Background />
    <Person />
    {TH.scenes.map((s, i) => <SceneBox key={i} s={s} />)}
    <Captions />
    <div style={{ position: 'absolute', left: 60, top: 150, height: 4, width: (960 * f) / TALKHEAD_FRAMES, background: C.lime, opacity: 0.85 }} />
    {TH.grain ? <div style={{ position: 'absolute', inset: 0, backgroundImage: `url(${staticFile(TH.grain)})`, opacity: 0.05, mixBlendMode: 'overlay' }} /> : null}
  </AbsoluteFill>;
};
