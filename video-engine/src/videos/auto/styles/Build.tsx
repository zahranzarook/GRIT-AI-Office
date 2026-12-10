// "Claude | Codex | Antigravity | Grok Build" — the builder community's look: dark matte developer environment, technical
// grid, real-software visuals (terminals, editors, app windows, tables, workflow and MCP diagrams), muted green accent with
// teal / blue / purple for variety, Inter + JetBrains Mono. Occasional off-white "paper" sections for rhythm. Kinetic
// captions on top with the key word framed like a selection, and a progress tracker showing where the explanation is.
import React from 'react';
import { BRAND, BRAND_UP } from './brand';
import { AbsoluteFill, Img, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig, Easing } from 'remotion';

// ── tokens ──
const DARK = { bg: '#0F1D15', bg2: '#08110C', surface: '#202523', surface2: '#181C1A', line: 'rgba(229,232,229,0.09)', grid: 'rgba(170,220,185,0.055)',
  ink: '#E5E8E5', soft: '#BFC7C0', sub: '#7E877F', shadow: '0 30px 70px rgba(0,0,0,0.55), 0 8px 20px rgba(0,0,0,0.35)' };
const LIGHT = { bg: '#ECEEEB', bg2: '#E3E6E2', surface: '#FFFFFF', surface2: '#F4F6F3', line: 'rgba(22,25,23,0.10)', grid: 'rgba(22,25,23,0.055)',
  ink: '#161917', soft: '#3C433E', sub: '#6E776F', shadow: '0 24px 60px rgba(30,40,32,0.16), 0 6px 16px rgba(30,40,32,0.10)' };
export const B = { green: '#78977F', sage: '#A2B5A4', teal: '#526E67', blue: '#65758C', purple: '#766A83', hi: '#9CC4A5' };
const ACC = [B.green, B.teal, B.blue, B.purple];
export const SANS = '"Inter", -apple-system, "SF Pro Display", "Helvetica Neue", sans-serif';
export const MONO = '"JetBrains Mono", "SF Mono", Menlo, monospace';
export type Tone = 'dark' | 'light';
const P = (t?: Tone) => (t === 'light' ? LIGHT : DARK);

const fontHandle = typeof document !== 'undefined' ? delayRender('build fonts') : null;
if (typeof document !== 'undefined') {
  const faces = [400, 500, 600, 700, 800].map((w) => new FontFace('Inter', `url(${staticFile(`build/fonts/inter-latin-${w}-normal.woff2`)})`, { weight: String(w) }))
    .concat([500, 700].map((w) => new FontFace('JetBrains Mono', `url(${staticFile(`grit/fonts/jetbrains-mono-latin-${w}-normal.woff2`)})`, { weight: String(w) })));
  Promise.all(faces.map((f) => f.load().then((x) => (document as any).fonts.add(x)))).catch(() => null)
    .finally(() => fontHandle !== null && continueRender(fontHandle));
}

const C = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const spr = (f: number, fps: number, at = 0, damping = 16, stiffness = 170) => spring({ frame: f - at, fps, config: { damping, stiffness, mass: 0.7 } });
const fade = (f: number, at = 0, len = 7) => interpolate(f, [at, at + Math.max(1, len)], [0, 1], C);
const ease = Easing.bezier(0.22, 1, 0.36, 1);

export type BItem = { icon?: string; label?: string; value?: string; word?: string };
export type BSide = { icon?: string; label?: string; points?: string[]; word?: string };
export type BuildScene = {
  layout: 'hook' | 'news' | 'window' | 'terminal' | 'code' | 'chat' | 'flow' | 'table' | 'versus' | 'stat' | 'logos' | 'steps' | 'cta' | 'rig' | 'app' | 'globe' | 'swarm' | 'journey';
  tone?: Tone; t?: number; label?: string; lines?: string[]; accent?: string[]; title?: string; source?: string; date?: string;
  items?: BItem[]; cols?: string[]; hl?: number; file?: string; app?: string; icon?: string;
  left?: BSide; right?: BSide; win?: 'left' | 'right'; value?: number; prefix?: string; suffix?: string; unit?: string;
  custom?: { text?: string; button?: string };  // the owner's own ending line (Rules tab)
};

// ── background: matte developer surface with a fine technical grid; cross-fades to paper for light sections ──
export const BuildBackground: React.FC<{ light: number }> = ({ light }) => {
  const f = useCurrentFrame();
  const drift = (f * 0.25) % 72;
  const grid = (c: string) => ({ backgroundImage: `linear-gradient(${c} 1px, transparent 1px), linear-gradient(90deg, ${c} 1px, transparent 1px)`,
    backgroundSize: '72px 72px', backgroundPosition: `${drift}px ${drift}px` });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 38%, #17291E 0%, ${DARK.bg} 55%, ${DARK.bg2} 100%)` }} />
      <AbsoluteFill style={{ ...grid(DARK.grid), maskImage: 'radial-gradient(ellipse 80% 70% at 50% 45%, black 35%, transparent 90%)', WebkitMaskImage: 'radial-gradient(ellipse 80% 70% at 50% 45%, black 35%, transparent 90%)' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 60% 40% at 50% 52%, rgba(120,151,127,0.10), transparent 70%)' }} />
      <AbsoluteFill style={{ opacity: light }}>
        <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% 40%, #F4F5F3 0%, ${LIGHT.bg} 60%, ${LIGHT.bg2} 100%)` }} />
        <AbsoluteFill style={{ ...grid(LIGHT.grid), maskImage: 'radial-gradient(ellipse 80% 70% at 50% 45%, black 35%, transparent 90%)', WebkitMaskImage: 'radial-gradient(ellipse 80% 70% at 50% 45%, black 35%, transparent 90%)' }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: 0.05, backgroundImage: 'radial-gradient(rgba(255,255,255,0.5) 1px, transparent 1px)', backgroundSize: '3px 3px', mixBlendMode: 'overlay' }} />
    </AbsoluteFill>
  );
};

// ── kinetic captions (top): spoken phrase in 1-2 lines; said words light, the current word bold; key words framed ──
export const BuildCaptions: React.FC<{ words: { w: string; f: number }[]; hideFrom?: number; keys: Set<string>; light: number }> = ({ words, hideFrom = 1e9, keys, light }) => {
  const f = useCurrentFrame();
  if (f >= hideFrom || !words.length) return null;
  const groups: { w: string; f: number }[][] = [];
  let cur: { w: string; f: number }[] = [];
  words.forEach((w) => { cur.push(w); if (cur.length >= 4 || /[.!?,:]$/.test(w.w)) { groups.push(cur); cur = []; } });
  if (cur.length) groups.push(cur);
  const gi = groups.findIndex((g, i) => f >= g[0].f - 3 && (i === groups.length - 1 || f < groups[i + 1][0].f - 3));
  if (gi < 0) return null;
  const g = groups[gi];
  const ink = light > 0.5 ? LIGHT.ink : DARK.ink, sub = light > 0.5 ? '#8A928B' : '#6F786F';
  const norm = (w: string) => w.toLowerCase().replace(/[^a-z0-9.+#-]/g, '');
  const keyIdx = g.findIndex((w) => keys.has(norm(w.w)));
  return (
    <div style={{ position: 'absolute', left: 70, top: 380, width: 940, display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: '6px 18px',
      textRendering: 'geometricPrecision', WebkitFontSmoothing: 'antialiased', fontFamily: SANS, fontSize: 64, lineHeight: 1.12, letterSpacing: '-0.025em', textAlign: 'center' }}>
      {g.map((w, i) => {
        const t = interpolate(f, [w.f - 4, w.f + 2], [0, 1], C);
        const said = f >= w.f - 2;
        const on = said && (i === g.length - 1 || f < g[i + 1].f - 2);
        const boxed = i === keyIdx && said;
        const bt = interpolate(f, [w.f - 2, w.f + 5], [0, 1], { ...C, easing: ease });
        return (
          <span key={gi + '-' + i} style={{ position: 'relative', display: 'inline-block', color: said ? ink : sub, fontWeight: on || boxed ? 700 : 400,
            opacity: 0.35 + 0.65 * t, transform: `translateY(${(1 - t) * 10}px)`, padding: boxed ? '0 10px' : 0 }}>
            {boxed ? <span style={{ position: 'absolute', inset: '-2px 0 -4px 0', border: `3px solid ${B.green}`, borderRadius: 6,
              background: light > 0.5 ? 'rgba(120,151,127,0.12)' : 'rgba(120,151,127,0.16)', clipPath: `inset(0 ${(1 - bt) * 100}% 0 0)` }}>
              {[[-7, -7], [null, -7], [-7, null], [null, null]].map(([l, t2], k) => (
                <i key={k} style={{ position: 'absolute', width: 11, height: 11, borderRadius: 3, background: B.green, left: l ?? undefined, right: l === null ? -7 : undefined,
                  top: t2 ?? undefined, bottom: t2 === null ? -7 : undefined, opacity: bt }} />))}
            </span> : null}
            <span style={{ position: 'relative' }}>{w.w}</span>
          </span>
        );
      })}
    </div>
  );
};

// ── progress tracker: where the explanation is (steps light up as the video moves on) ──
export const BuildTracker: React.FC<{ track: string[]; step: number; light: number; count?: string }> = ({ track, step, light, count }) => {
  const f = useCurrentFrame();
  if (!track.length) return null;
  const ink = light > 0.5 ? LIGHT.sub : DARK.sub, line = light > 0.5 ? 'rgba(22,25,23,0.14)' : 'rgba(229,232,229,0.12)';
  const w = 860, gap = w / Math.max(1, track.length - 1);
  const prog = Math.max(0, Math.min(1, (step + 0.5) / Math.max(1, track.length - 1)));
  return (
    <div style={{ position: 'absolute', left: 110, top: 600, width: w, height: 70, opacity: fade(f, 0, 12) }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 13, height: 3, background: line, borderRadius: 2 }} />
      <div style={{ position: 'absolute', left: 0, top: 13, height: 3, width: `${Math.min(100, prog * 100)}%`, background: B.green, borderRadius: 2, boxShadow: `0 0 12px rgba(120,151,127,0.5)` }} />
      {track.map((t, i) => {
        const done = i < step, on = i === step;
        return (
          <div key={i} style={{ position: 'absolute', left: i * gap, top: 0, transform: 'translateX(-50%)', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 10 }}>
            <div style={{ width: on ? 26 : 18, height: on ? 26 : 18, marginTop: on ? 2 : 6, borderRadius: '50%', background: done || on ? B.green : light > 0.5 ? '#D9DDD8' : '#2A302C',
              border: `3px solid ${on ? B.hi : 'transparent'}`, boxShadow: on ? '0 0 0 8px rgba(120,151,127,0.18)' : 'none' }} />
            <div style={{ fontFamily: MONO, fontSize: 17, fontWeight: 700, letterSpacing: '0.08em', color: on ? (light > 0.5 ? LIGHT.ink : DARK.ink) : ink, whiteSpace: 'nowrap', textTransform: 'uppercase' }}>{t}</div>
          </div>
        );
      })}
      {count ? <div style={{ position: 'absolute', right: -60, top: -34, fontFamily: MONO, fontSize: 20, fontWeight: 700, color: light > 0.5 ? LIGHT.soft : DARK.soft }}>{count}</div> : null}
    </div>
  );
};

// ── shared pieces ──
const Glyph: React.FC<{ icon?: string; size: number; color: string }> = ({ icon, size, color }) =>
  icon ? <div style={{ width: size, height: size, background: color, WebkitMaskImage: `url(${staticFile(icon)})`, maskImage: `url(${staticFile(icon)})`,
    WebkitMaskSize: 'contain', maskSize: 'contain', WebkitMaskRepeat: 'no-repeat', maskRepeat: 'no-repeat', WebkitMaskPosition: 'center', maskPosition: 'center' }} /> : null;

const enterStyle = (f: number, fps: number, at = 0, from = 60): React.CSSProperties => {
  const s = spr(f, fps, at);
  return { opacity: fade(f, at, 6), transform: `translateY(${(1 - s) * from}px) scale(${0.94 + 0.06 * s})` };
};

const Win: React.FC<{ tone?: Tone; title: string; at?: number; children: React.ReactNode; top?: number; height?: number; mono?: boolean; dark?: boolean }> = ({ tone, title, at = 0, children, top = 360, height, dark }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = P(tone);
  const bg = dark ? '#0E1110' : p.surface, bar = dark ? '#181C1A' : p.surface2, ink = dark ? DARK.sub : p.sub;
  return (
    <div style={{ position: 'absolute', left: 18, top, width: 820, height, borderRadius: 22, overflow: 'hidden', background: bg,
      border: `1.5px solid ${dark ? 'rgba(229,232,229,0.10)' : p.line}`, boxShadow: p.shadow, ...enterStyle(f, fps, at) }}>
      <div style={{ height: 56, background: bar, display: 'flex', alignItems: 'center', gap: 10, padding: '0 22px', borderBottom: `1px solid ${dark ? 'rgba(229,232,229,0.07)' : p.line}` }}>
        {['#6E5A5A', '#7A7058', '#5E6F60'].map((c) => <i key={c} style={{ width: 14, height: 14, borderRadius: '50%', background: c, display: 'block' }} />)}
        <span style={{ marginLeft: 14, fontFamily: MONO, fontSize: 21, color: ink, letterSpacing: '0.02em' }}>{title}</span>
      </div>
      {children}
    </div>
  );
};

const Cursor: React.FC<{ x0: number; y0: number; x1: number; y1: number; at: number; clickAt: number }> = ({ x0, y0, x1, y1, at, clickAt }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [at, Math.max(at + 1, clickAt - 2)], [0, 1], { ...C, easing: ease });
  const press = interpolate(f, [clickAt, clickAt + 3, clickAt + 7], [1, 0.82, 1], C);
  const ring = interpolate(f, [clickAt, clickAt + 14], [0, 1], C);
  const x = x0 + (x1 - x0) * t, y = y0 + (y1 - y0) * t;
  if (f < at) return null;
  return (
    <>
      {f >= clickAt ? <div style={{ position: 'absolute', left: x1 - 40, top: y1 - 40, width: 80, height: 80, borderRadius: '50%', border: `3px solid ${B.green}`,
        opacity: 1 - ring, transform: `scale(${0.3 + ring})` }} /> : null}
      <svg width="44" height="52" viewBox="0 0 22 26" style={{ position: 'absolute', left: x - 6, top: y - 4, transform: `scale(${press})`, filter: 'drop-shadow(0 4px 8px rgba(0,0,0,0.45))' }}>
        <path d="M2 2 L2 20 L7 15.5 L10.5 23 L13.5 21.6 L10 14.4 L17 14.2 Z" fill="#F4F6F3" stroke="#101211" strokeWidth="1.6" strokeLinejoin="round" />
      </svg>
    </>
  );
};

const typed = (text: string, f: number, at: number, cps = 2.2) => text.slice(0, Math.max(0, Math.floor((f - at) * cps)));
const beatOr = (beats: (number | undefined)[], i: number, fallback: number) => (beats[i] ?? fallback);

const Chip: React.FC<{ text: string; tone?: Tone; color?: string; at?: number }> = ({ text, tone, color = B.green, at = 0 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return <span style={{ display: 'inline-flex', alignItems: 'center', gap: 10, padding: '9px 18px', borderRadius: 999, fontFamily: MONO, fontSize: 21, fontWeight: 700,
    letterSpacing: '0.1em', textTransform: 'uppercase', color: tone === 'light' ? '#2E4A36' : B.sage, background: tone === 'light' ? 'rgba(120,151,127,0.16)' : 'rgba(120,151,127,0.14)',
    border: `1.5px solid ${color}55`, ...enterStyle(f, fps, at, 20) }}><i style={{ width: 9, height: 9, borderRadius: '50%', background: color, display: 'block' }} />{text}</span>;
};

const Big: React.FC<{ lines: string[]; accent?: string[]; tone?: Tone; at?: number; size?: number }> = ({ lines, accent = [], tone, at = 0, size }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = P(tone);
  const n = Math.max(...lines.map((l) => l.length), 1);
  const s = size ?? (n <= 10 ? 118 : n <= 14 ? 100 : n <= 18 ? 84 : 70);
  const acc = accent.map((a) => a.toLowerCase());
  return <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: s, lineHeight: 1.04, letterSpacing: '-0.045em', color: p.ink }}>
    {lines.map((l, i) => {
      const e = spr(f, fps, at + i * 4);
      return <div key={i} style={{ opacity: fade(f, at + i * 4, 6), transform: `translateY(${(1 - e) * 50}px)` }}>
        {l.split(' ').map((w, j) => <span key={j} style={{ color: acc.includes(w.toLowerCase().replace(/[^a-z0-9.+#-]/g, '')) ? B.hi : undefined }}>{w} </span>)}
      </div>;
    })}
  </div>;
};

// ── layouts (zone 856 × 1320; captions + tracker sit above y ≈ 320) ──
const Hook: React.FC<{ sc: BuildScene }> = ({ sc }) => {
  const f = useCurrentFrame();
  const p = P(sc.tone);
  return (
    <div style={{ position: 'absolute', left: 30, top: 420, width: 800 }}>
      {sc.label ? <div style={{ marginBottom: 34 }}><Chip text={sc.label} tone={sc.tone} /></div> : null}
      <Big lines={sc.lines?.length ? sc.lines : ['Here\'s what\'s new']} accent={sc.accent} tone={sc.tone} at={3} />
      {sc.icon ? <div style={{ marginTop: 50, display: 'flex', gap: 22, alignItems: 'center', opacity: fade(f, 12, 8) }}>
        <div style={{ width: 110, height: 110, borderRadius: 28, background: p.surface, border: `1.5px solid ${p.line}`, boxShadow: p.shadow, display: 'grid', placeItems: 'center' }}>
          <Glyph icon={sc.icon} size={62} color={sc.tone === 'light' ? '#2A322C' : DARK.ink} /></div>
        <div style={{ height: 3, width: interpolate(f, [12, 40], [0, 360], { ...C, easing: ease }), background: `linear-gradient(90deg, ${B.green}, transparent)` }} />
      </div> : null}
    </div>
  );
};

const News: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = P(sc.tone);
  const pts = (sc.items ?? []).slice(0, 3);
  return (
    <div style={{ position: 'absolute', left: 18, top: 380, width: 820, borderRadius: 26, background: p.surface, border: `1.5px solid ${p.line}`, boxShadow: p.shadow, padding: '40px 44px', ...enterStyle(f, fps, 0) }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 18, marginBottom: 26 }}>
        {sc.icon ? <div style={{ width: 64, height: 64, borderRadius: 16, background: p.surface2, display: 'grid', placeItems: 'center', border: `1px solid ${p.line}` }}>
          <Glyph icon={sc.icon} size={38} color={p.ink} /></div> : null}
        <div style={{ fontFamily: MONO, fontSize: 22, color: p.sub, letterSpacing: '0.04em' }}>{sc.source || 'Official announcement'}{sc.date ? '  ·  ' + sc.date : ''}</div>
      </div>
      <div style={{ fontFamily: SANS, fontWeight: 750 as any, fontSize: 58, lineHeight: 1.08, letterSpacing: '-0.035em', color: p.ink, marginBottom: 30 }}>{sc.title || (sc.lines ?? []).join(' ')}</div>
      {pts.map((x, i) => {
        const at = beatOr(beats, i, 14 + i * 12);
        return <div key={i} style={{ display: 'flex', gap: 18, alignItems: 'center', padding: '16px 0', borderTop: `1px solid ${p.line}`, opacity: fade(f, at, 6), transform: `translateX(${(1 - spr(f, fps, at)) * 40}px)` }}>
          <i style={{ width: 12, height: 12, borderRadius: 3, background: ACC[i % 4], display: 'block', flex: 'none' }} />
          <span style={{ fontFamily: SANS, fontSize: 36, color: p.soft, fontWeight: 500 }}>{x.label}</span>
        </div>;
      })}
    </div>
  );
};

const Window: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame();
  const p = P(sc.tone);
  const all = sc.items ?? [];
  const bi = all.findIndex((x) => x.value === '@button');
  const fields = all.filter((x) => x.value !== '@button').slice(0, 4);
  const button = bi >= 0 ? all[bi] : null;
  const top = 380, rowH = 112, bodyTop = top + 56 + 40;
  const btnY = bodyTop + fields.length * rowH + 20;
  const clickAt = button ? beatOr(beats, bi, 40) : 9999;
  return (
    <>
      <Win tone={sc.tone} title={sc.app || sc.title || 'app'} top={top} height={56 + 40 + fields.length * rowH + (button ? 130 : 30)}>
        <div style={{ padding: '40px 44px 0' }}>
          {fields.map((x, i) => {
            const at = beatOr(beats, all.indexOf(x), 10 + i * 10);
            return <div key={i} style={{ height: rowH, opacity: fade(f, at - 4, 6) }}>
              <div style={{ fontFamily: SANS, fontSize: 22, fontWeight: 600, color: p.sub, marginBottom: 10, letterSpacing: '0.02em' }}>{x.label}</div>
              <div style={{ height: 58, borderRadius: 12, border: `1.5px solid ${f >= at && f < at + 30 ? B.green : p.line}`, background: p.surface2, display: 'flex', alignItems: 'center', padding: '0 20px',
                fontFamily: MONO, fontSize: 26, color: p.ink }}>{typed(x.value || '', f, at)}<span style={{ opacity: f >= at && f < at + 30 && Math.floor(f / 8) % 2 ? 1 : 0, color: B.green }}>|</span></div>
            </div>;
          })}
          {button ? <div style={{ height: 76, borderRadius: 14, background: f >= clickAt ? B.hi : B.green, display: 'grid', placeItems: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 30, color: '#0E120F',
            transform: `scale(${interpolate(f, [clickAt, clickAt + 3, clickAt + 8], [1, 0.96, 1], C)})`, boxShadow: f >= clickAt ? '0 0 30px rgba(120,151,127,0.6)' : 'none' }}>{button.label || 'Run'}</div> : null}
        </div>
      </Win>
      {button ? <Cursor x0={700} y0={1240} x1={430} y1={btnY + 40} at={Math.max(4, clickAt - 22)} clickAt={clickAt} /> : null}
    </>
  );
};

const Terminal: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame();
  const lines = (sc.items ?? []).slice(0, 7);
  return (
    <Win tone="dark" dark title={sc.title || 'terminal — zsh'} top={380} height={56 + 60 + lines.length * 74}>
      <div style={{ padding: '30px 34px', fontFamily: MONO, fontSize: 30, lineHeight: 1.0 }}>
        {lines.map((x, i) => {
          const at = beatOr(beats, i, 6 + i * 12);
          const out = x.value === 'out';
          if (f < at - 2) return <div key={i} style={{ height: 74 }} />;
          return <div key={i} style={{ height: 74, display: 'flex', alignItems: 'center', gap: 16, color: out ? '#9AA79C' : DARK.ink, opacity: fade(f, at - 2, 4) }}>
            {out ? <span style={{ color: B.green }}>✓</span> : <span style={{ color: B.green, fontWeight: 700 }}>❯</span>}
            <span>{out ? x.label : typed(x.label || '', f, at, 2.6)}</span>
            {!out && f < at + 26 && Math.floor(f / 7) % 2 ? <i style={{ width: 16, height: 32, background: B.green, display: 'block' }} /> : null}
          </div>;
        })}
      </div>
    </Win>
  );
};

const Code: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame();
  const lines = (sc.items ?? []).slice(0, 9);
  const hl = sc.hl ?? -1;
  const color = (t: string) => t.replace(/("[^"]*"|'[^']*')/g, '\u0001$1\u0002');
  return (
    <Win tone="dark" dark title={sc.file || 'main.py'} top={360} height={56 + 50 + lines.length * 62}>
      <div style={{ padding: '24px 0', fontFamily: MONO, fontSize: 26 }}>
        {lines.map((x, i) => {
          const at = beatOr(beats, i, 4 + i * 6);
          const on = i === hl && f >= at;
          return <div key={i} style={{ height: 62, display: 'flex', alignItems: 'center', background: on ? 'rgba(120,151,127,0.16)' : 'transparent',
            borderLeft: `4px solid ${on ? B.green : 'transparent'}`, opacity: fade(f, at - 3, 5) }}>
            <span style={{ width: 70, textAlign: 'right', paddingRight: 24, color: '#4C554E' }}>{i + 1}</span>
            <span style={{ color: '#D6DCD7', whiteSpace: 'pre' }}>{color(typed(x.label || '', f, at, 3)).split(/[\u0001\u0002]/).map((seg, j) =>
              <span key={j} style={{ color: j % 2 ? B.sage : /^\s*(#|\/\/)/.test(seg) ? '#5F6B62' : undefined }}>{seg}</span>)}</span>
          </div>;
        })}
      </div>
    </Win>
  );
};

const Chat: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = P(sc.tone);
  const msgs = (sc.items ?? []).slice(0, 4);
  return (
    <Win tone={sc.tone} title={sc.app || 'agent'} top={360} height={820}>
      <div style={{ padding: '34px 36px', display: 'flex', flexDirection: 'column', gap: 24 }}>
        {msgs.map((m, i) => {
          const at = beatOr(beats, i, 6 + i * 18);
          const you = (m.label || '').toLowerCase().startsWith('you') || (m.label || '').toLowerCase() === 'user';
          if (f < at - 3) return null;
          return <div key={i} style={{ alignSelf: you ? 'flex-end' : 'flex-start', maxWidth: 640, ...enterStyle(f, fps, at - 3, 30) }}>
            <div style={{ fontFamily: MONO, fontSize: 18, color: p.sub, marginBottom: 8, textAlign: you ? 'right' : 'left', letterSpacing: '0.06em', textTransform: 'uppercase' }}>{m.label || (you ? 'You' : 'Agent')}</div>
            <div style={{ padding: '22px 28px', borderRadius: 22, fontFamily: you ? SANS : MONO, fontSize: you ? 32 : 27, lineHeight: 1.35,
              background: you ? B.green : p.surface2, color: you ? '#0E120F' : p.ink, border: you ? 'none' : `1.5px solid ${p.line}` }}>{you ? m.value : typed(m.value || '', f, at, 3.2)}</div>
          </div>;
        })}
      </div>
    </Win>
  );
};

const Node: React.FC<{ x: BItem; tone?: Tone; at: number; color: string; w?: number }> = ({ x, tone, at, color, w = 300 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = P(tone);
  return <div style={{ width: w, padding: '24px 26px', borderRadius: 22, background: p.surface, border: `1.5px solid ${f >= at + 6 && f < at + 30 ? color : p.line}`, boxShadow: p.shadow,
    display: 'flex', alignItems: 'center', gap: 20, ...enterStyle(f, fps, at, 40) }}>
    <div style={{ width: 70, height: 70, borderRadius: 18, background: `${color}22`, display: 'grid', placeItems: 'center', flex: 'none' }}>
      <Glyph icon={x.icon} size={40} color={tone === 'light' ? '#24302A' : DARK.ink} /></div>
    <div style={{ fontFamily: SANS, fontWeight: 650 as any, fontSize: 30, color: p.ink, lineHeight: 1.15 }}>{x.label}</div>
  </div>;
};

const Flow: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame();
  const items = (sc.items ?? []).slice(0, 4);
  const top = 380, gap = 230;
  return (
    <div style={{ position: 'absolute', left: 0, top, width: 856, height: items.length * gap }}>
      {items.map((x, i) => {
        const at = beatOr(beats, i, 6 + i * 14);
        const left = i % 2 ? 470 : 86;
        const nextAt = beatOr(beats, i + 1, 6 + (i + 1) * 14);
        const t = interpolate(f, [nextAt - 12, nextAt], [0, 1], C);
        const pk = ((f - nextAt) % 30) / 30;
        return <React.Fragment key={i}>
          <div style={{ position: 'absolute', left, top: i * gap }}><Node x={x} tone={sc.tone} at={at} color={ACC[i % 4]} /></div>
          {i < items.length - 1 ? <svg width="856" height={gap} style={{ position: 'absolute', left: 0, top: i * gap + 60, overflow: 'visible' }}>
            <path d={i % 2 ? `M620 60 C620 150, 240 90, 236 ${gap - 20}` : `M236 60 C236 150, 620 90, 620 ${gap - 20}`} fill="none" stroke={sc.tone === 'light' ? 'rgba(22,25,23,0.25)' : 'rgba(229,232,229,0.22)'} strokeWidth="3"
              strokeDasharray="8 10" pathLength={1} style={{ strokeDasharray: `${t} 1` }} />
            {f >= nextAt ? <circle r="9" fill={B.green} style={{ offsetPath: `path('${i % 2 ? `M620 60 C620 150, 240 90, 236 ${gap - 20}` : `M236 60 C236 150, 620 90, 620 ${gap - 20}`}')`, offsetDistance: `${pk * 100}%` } as any} /> : null}
          </svg> : null}
        </React.Fragment>;
      })}
    </div>
  );
};

const Table: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame();
  const p = P(sc.tone);
  const cols = (sc.cols ?? []).slice(0, 3);
  const rows = (sc.items ?? []).slice(0, 6);
  return (
    <Win tone={sc.tone} title={sc.title || 'table'} top={380} height={56 + 70 + rows.length * 84 + 20}>
      <div style={{ display: 'grid', gridTemplateColumns: `repeat(${Math.max(1, cols.length)}, 1fr)`, padding: '0 30px', height: 70, alignItems: 'center',
        fontFamily: MONO, fontSize: 21, fontWeight: 700, color: p.sub, letterSpacing: '0.06em', textTransform: 'uppercase', borderBottom: `1px solid ${p.line}` }}>
        {cols.map((c, i) => <span key={i}>{c}</span>)}
      </div>
      {rows.map((r, i) => {
        const at = beatOr(beats, i, 8 + i * 8);
        const on = i === sc.hl && f >= at;
        const cells = (r.label || '').split('|').map((x) => x.trim());
        return <div key={i} style={{ display: 'grid', gridTemplateColumns: `repeat(${Math.max(1, cols.length)}, 1fr)`, padding: '0 30px', height: 84, alignItems: 'center',
          fontFamily: MONO, fontSize: 25, color: p.ink, borderBottom: `1px solid ${p.line}`, background: on ? 'rgba(120,151,127,0.16)' : 'transparent',
          opacity: fade(f, at - 3, 5), transform: `translateX(${(1 - interpolate(f, [at - 3, at + 4], [0, 1], { ...C, easing: ease })) * 30}px)` }}>
          {cells.slice(0, Math.max(1, cols.length)).map((c, j) => <span key={j} style={{ color: j === 0 ? p.ink : p.soft, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap', paddingRight: 10 }}>{c}</span>)}
        </div>;
      })}
    </Win>
  );
};

const Versus: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = P(sc.tone);
  const sides = [sc.left ?? {}, sc.right ?? {}];
  return (
    <div style={{ position: 'absolute', left: 18, top: 380, width: 820, display: 'flex', gap: 24 }}>
      {sides.map((s, i) => {
        const at = beatOr(beats, i, 6 + i * 16);
        return <div key={i} style={{ flex: 1, borderRadius: 26, padding: '32px 30px', background: p.surface, border: `1.5px solid ${p.line}`, boxShadow: p.shadow, minHeight: 640, ...enterStyle(f, fps, at, 50) }}>
          <div style={{ width: 92, height: 92, borderRadius: 22, background: `${ACC[i * 2]}24`, display: 'grid', placeItems: 'center', marginBottom: 22 }}>
            <Glyph icon={s.icon} size={54} color={sc.tone === 'light' ? '#24302A' : DARK.ink} /></div>
          <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 40, letterSpacing: '-0.03em', color: p.ink, marginBottom: 22 }}>{s.label}</div>
          {(s.points ?? []).slice(0, 4).map((pt, j) => <div key={j} style={{ display: 'flex', gap: 12, padding: '14px 0', borderTop: `1px solid ${p.line}`,
            fontFamily: SANS, fontSize: 27, lineHeight: 1.25, color: p.soft, opacity: fade(f, at + 8 + j * 6, 6) }}>
            <span style={{ color: ACC[i * 2], fontWeight: 800 }}>›</span>{pt}</div>)}
        </div>;
      })}
    </div>
  );
};

const Stat: React.FC<{ sc: BuildScene; k: number }> = ({ sc, k }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = P(sc.tone);
  const v = sc.value ?? 0;
  const t = interpolate(f, [4, Math.max(20, k)], [0, 1], { ...C, easing: ease });
  const dec = Math.abs(v) < 10 && v % 1 !== 0 ? 1 : 0;
  const shown = (v * t).toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
  return (
    <div style={{ position: 'absolute', left: 18, top: 430, width: 820, borderRadius: 28, background: p.surface, border: `1.5px solid ${p.line}`, boxShadow: p.shadow, padding: '56px 50px', ...enterStyle(f, fps, 0) }}>
      <div style={{ fontFamily: MONO, fontWeight: 700, fontSize: 168, letterSpacing: '-0.05em', color: p.ink, lineHeight: 1 }}>
        <span style={{ color: B.hi }}>{sc.prefix}</span>{shown}<span style={{ color: B.hi }}>{sc.suffix}</span></div>
      <div style={{ fontFamily: SANS, fontSize: 40, fontWeight: 600, color: p.soft, marginTop: 24 }}>{sc.unit}</div>
      <div style={{ marginTop: 40, height: 14, borderRadius: 7, background: p.surface2, overflow: 'hidden' }}>
        <div style={{ height: '100%', width: `${t * 100}%`, background: `linear-gradient(90deg, ${B.teal}, ${B.green})`, borderRadius: 7 }} /></div>
    </div>
  );
};

const Logos: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const items = (sc.items ?? []).slice(0, 4);
  const n = items.length;
  return (
    <div style={{ position: 'absolute', left: 18, top: 400, width: 820, display: 'grid', gridTemplateColumns: n <= 1 ? '1fr' : '1fr 1fr', gap: 24 }}>
      {items.map((x, i) => <LogoCard key={i} x={x} tone={sc.tone} at={beatOr(beats, i, 6 + i * 10)} big={n <= 1} color={ACC[i % 4]} />)}
    </div>
  );
};
const LogoCard: React.FC<{ x: BItem; tone?: Tone; at: number; big: boolean; color: string }> = ({ x, tone, at, big, color }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = P(tone);
  return <div style={{ height: big ? 520 : 330, borderRadius: 28, background: p.surface, border: `1.5px solid ${p.line}`, boxShadow: p.shadow,
    display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 26, ...enterStyle(f, fps, at, 50) }}>
    <div style={{ width: big ? 220 : 130, height: big ? 220 : 130, borderRadius: big ? 54 : 34, background: `${color}1f`, display: 'grid', placeItems: 'center' }}>
      <Glyph icon={x.icon} size={big ? 130 : 76} color={tone === 'light' ? '#1E2621' : DARK.ink} /></div>
    <div style={{ fontFamily: SANS, fontWeight: 700, fontSize: big ? 52 : 34, color: p.ink, letterSpacing: '-0.02em', textAlign: 'center', padding: '0 16px' }}>{x.label}</div>
  </div>;
};

const Steps: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = P(sc.tone);
  const items = (sc.items ?? []).slice(0, 5);
  return (
    <div style={{ position: 'absolute', left: 18, top: 390, width: 820, display: 'flex', flexDirection: 'column', gap: 18 }}>
      {items.map((x, i) => {
        const at = beatOr(beats, i, 6 + i * 12);
        const done = f >= at + 10;
        return <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 24, padding: '26px 30px', borderRadius: 22, background: p.surface,
          border: `1.5px solid ${done ? `${B.green}88` : p.line}`, boxShadow: p.shadow, ...enterStyle(f, fps, at, 40) }}>
          <div style={{ width: 58, height: 58, borderRadius: 16, flex: 'none', display: 'grid', placeItems: 'center', fontFamily: MONO, fontWeight: 700, fontSize: 26,
            background: done ? B.green : p.surface2, color: done ? '#0E120F' : p.sub }}>{done ? '✓' : i + 1}</div>
          <div style={{ fontFamily: SANS, fontSize: 34, fontWeight: 600, color: p.ink, lineHeight: 1.2 }}>{x.label}</div>
        </div>;
      })}
    </div>
  );
};

const Cta: React.FC<{ sc: BuildScene; dur: number }> = ({ sc, dur }) => {
  const custom = sc.custom?.text ? sc.custom : null;
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const names = ['Claude', 'Codex', 'Antigravity', 'Grok Build'];
  return (
    <div style={{ position: 'absolute', left: 0, top: 260, width: 856, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '10px 22px', width: 780 }}>
        {names.map((n, i) => <span key={n} style={{ fontFamily: SANS, fontWeight: 800, fontSize: 74, letterSpacing: '-0.04em', color: DARK.ink, ...enterStyle(f, fps, 2 + i * 4, 40) }}>
          {n}{i < 3 ? <span style={{ color: B.green, marginLeft: 18 }}>|</span> : null}</span>)}
      </div>
      <div style={{ marginTop: 70, padding: '26px 40px', borderRadius: 18, background: '#0E1110', border: '1.5px solid rgba(229,232,229,0.12)', boxShadow: DARK.shadow,
        fontFamily: MONO, fontSize: 34, color: B.sage, ...enterStyle(f, fps, 18, 30) }}>
        <span style={{ color: B.green }}>❯ </span>{typed(((BRAND || 'ship').toLowerCase().replace(/[^a-z0-9]+/g, '-') + ' --next').slice(0, 26), f, 22, 1.6)}<span style={{ opacity: Math.floor(f / 8) % 2 ? 1 : 0 }}>▍</span></div>
      <div style={{ marginTop: 70, fontFamily: custom ? SANS : MONO, fontWeight: 700, fontSize: custom ? 40 : 30, letterSpacing: custom ? '-0.01em' : '0.18em', color: custom ? DARK.ink : DARK.sub, width: 760, textAlign: 'center', lineHeight: 1.3, opacity: fade(f, 30, 10) }}>{custom ? custom.text : (BRAND ? "FOLLOW " + BRAND_UP : "FOLLOW FOR MORE")}</div>
      <div style={{ marginTop: 50, padding: '22px 54px', borderRadius: 999, background: B.green, color: '#0E120F', fontFamily: SANS, fontWeight: 800, fontSize: 38,
        transform: `scale(${interpolate(f, [Math.min(40, dur - 12), Math.min(44, dur - 8), Math.min(50, dur - 2)], [1, 0.94, 1], C)})`, display: 'flex', alignItems: 'center', gap: 16, ...enterStyle(f, fps, 26, 30) }}>
        <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="#0E120F" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
          <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" /><circle cx="9" cy="7" r="4" /><path d="M22 21v-2a4 4 0 0 0-3-3.87" /><path d="M16 3.13a4 4 0 0 1 0 7.75" /></svg>
        {custom ? (custom.button || 'Find out more') : 'Join the group'}</div>
    </div>
  );
};


// ════════════ rich explainer scenes (the reference level: several connected objects, wired, always moving) ════════════
// Zone is 856 wide; each scene starts at y 380 and is about 800-900 tall. Elements build up one after another on their
// words (beats); things keep moving afterwards (pulses on wires, packets, blinking LEDs, counters) so no frame is static.
const glow = (c: string, a = 0.55) => `0 0 18px ${c}${Math.round(a * 255).toString(16).padStart(2, '0')}`;
const pulseAt = (f: number, period = 36, offset = 0) => ((f + offset) % period) / period;
const LED: React.FC<{ on: boolean; color?: string; f: number; k?: number }> = ({ on, color = B.hi, f, k = 0 }) =>
  <i style={{ width: 12, height: 12, borderRadius: '50%', display: 'block', background: on ? color : '#2B322E',
    boxShadow: on ? glow(color, 0.8) : 'none', opacity: on ? 0.65 + 0.35 * Math.abs(Math.sin((f + k * 7) / 9)) : 1 }} />;

// hardware rig: a server board with a central chip and modules wired to it (architecture / "what's inside")
const Rig: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const mods = (sc.items ?? []).slice(0, 6);
  const top = 380, W = 840, H = 760;
  const chip = { x: 290, y: 250, w: 260, h: 250 };
  const slots = [{ x: 22, y: 150 }, { x: 22, y: 330 }, { x: 22, y: 510 }, { x: 578, y: 150 }, { x: 578, y: 330 }, { x: 578, y: 510 }];
  const order = [0, 3, 1, 4, 2, 5];
  return (
    <div style={{ position: 'absolute', left: 8, top, width: W, height: H, ...enterStyle(f, fps, 0, 70) }}>
      <div style={{ position: 'absolute', inset: 0, borderRadius: 26, background: 'linear-gradient(180deg, #1A221D 0%, #111713 100%)',
        border: '2px solid rgba(170,220,185,0.14)', boxShadow: '0 40px 90px rgba(0,0,0,0.6), inset 0 1px 0 rgba(255,255,255,0.06)' }} />
      {/* fan row */}
      <div style={{ position: 'absolute', left: 30, top: 26, right: 30, height: 84, display: 'flex', gap: 14 }}>
        {Array.from({ length: 7 }).map((_, i) => <div key={i} style={{ flex: 1, borderRadius: 14, background: '#0C110E', border: '1.5px solid rgba(170,220,185,0.08)', display: 'grid', placeItems: 'center' }}>
          <svg width="56" height="56" viewBox="-28 -28 56 56" style={{ transform: `rotate(${f * 14 + i * 20}deg)` }}>
            {[0, 72, 144, 216, 288].map((a) => <path key={a} d="M0 0 C 6 -8, 18 -12, 22 -4 C 14 -2, 6 0, 0 0" fill="#33403A" transform={`rotate(${a})`} />)}
            <circle r="5" fill="#46554D" /></svg></div>)}
      </div>
      {/* traces */}
      <svg width={W} height={H} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        {mods.map((_, j) => {
          const i = order[j]; const s = slots[i]; const at = beatOr(beats, j, 8 + j * 10);
          const left = i < 3; const x0 = left ? s.x + 240 : s.x; const y0 = s.y + 55;
          const x1 = left ? chip.x : chip.x + chip.w; const y1 = chip.y + 40 + (i % 3) * 85;
          const mid = (x0 + x1) / 2;
          const d = `M${x0} ${y0} L${mid} ${y0} L${mid} ${y1} L${x1} ${y1}`;
          const t = interpolate(f, [at + 2, at + 14], [0, 1], { ...C, easing: ease });
          const p = pulseAt(f - at, 30, j * 5);
          return <g key={j}>
            <path d={d} fill="none" stroke="rgba(120,151,127,0.22)" strokeWidth="6" pathLength={1} strokeDasharray={`${t} 1`} />
            <path d={d} fill="none" stroke={B.hi} strokeWidth="2.5" pathLength={1} strokeDasharray={`${t} 1`} style={{ filter: `drop-shadow(0 0 6px ${B.hi})` }} />
            {t >= 1 ? <circle r="6" fill="#DFF5E4" style={{ offsetPath: `path('${d}')`, offsetDistance: `${(left ? p : 1 - p) * 100}%`, filter: `drop-shadow(0 0 8px ${B.hi})` } as any} /> : null}
          </g>;
        })}
      </svg>
      {/* chip */}
      <div style={{ position: 'absolute', left: chip.x, top: chip.y, width: chip.w, height: chip.h, borderRadius: 22, background: 'linear-gradient(160deg, #26332B, #18201B)',
        border: `2px solid ${B.green}`, boxShadow: `0 0 0 6px rgba(120,151,127,0.10), ${glow(B.green, 0.35 + 0.2 * Math.sin(f / 10))}`, display: 'flex', flexDirection: 'column',
        alignItems: 'center', justifyContent: 'center', gap: 12, ...enterStyle(f, fps, 3, 30) }}>
        {[0, 1, 2, 3, 4, 5].map((k) => <i key={k} style={{ position: 'absolute', top: -12, left: 30 + k * 38, width: 14, height: 12, background: '#3F4E45', borderRadius: 2 }} />)}
        {[0, 1, 2, 3, 4, 5].map((k) => <i key={'b' + k} style={{ position: 'absolute', bottom: -12, left: 30 + k * 38, width: 14, height: 12, background: '#3F4E45', borderRadius: 2 }} />)}
        <div style={{ width: 96, height: 96, borderRadius: 24, background: 'rgba(120,151,127,0.18)', display: 'grid', placeItems: 'center' }}><Glyph icon={sc.icon} size={58} color={DARK.ink} /></div>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 36, color: DARK.ink, letterSpacing: '-0.02em', textAlign: 'center', padding: '0 14px', lineHeight: 1.05 }}>{sc.title || sc.label || 'Core'}</div>
        {sc.unit ? <div style={{ fontFamily: MONO, fontSize: 20, color: B.sage }}>{sc.unit}</div> : null}
      </div>
      {/* modules */}
      {mods.map((x, j) => {
        const i = order[j]; const s = slots[i]; const at = beatOr(beats, j, 8 + j * 10);
        const lit = f >= at + 10;
        return <div key={j} style={{ position: 'absolute', left: s.x, top: s.y, width: 240, height: 110, borderRadius: 16, background: '#141B17',
          border: `2px solid ${lit ? ACC[j % 4] : 'rgba(170,220,185,0.12)'}`, boxShadow: lit ? glow(ACC[j % 4], 0.3) : 'none', padding: '14px 16px',
          display: 'flex', gap: 12, alignItems: 'center', ...enterStyle(f, fps, at, 30) }}>
          <div style={{ width: 54, height: 54, borderRadius: 14, background: `${ACC[j % 4]}30`, display: 'grid', placeItems: 'center', flex: 'none' }}><Glyph icon={x.icon} size={32} color={DARK.ink} /></div>
          <div style={{ minWidth: 0, flex: 1 }}>
            <div style={{ fontFamily: SANS, fontWeight: 750 as any, fontSize: 25, color: DARK.ink, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{x.label}</div>
            {x.value ? <div style={{ fontFamily: MONO, fontSize: 18, color: B.sage, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{x.value}</div> : null}
          </div>
          <div style={{ position: 'absolute', right: 12, bottom: 10 }}><LED on={lit} f={f} k={j} /></div>
        </div>;
      })}
      {/* footer */}
      <div style={{ position: 'absolute', left: 30, right: 30, bottom: 26, height: 56, borderRadius: 12, background: '#0C110E', display: 'flex', alignItems: 'center', gap: 16, padding: '0 20px',
        fontFamily: MONO, fontSize: 20, color: B.sage, opacity: fade(f, 10, 10) }}>
        <LED on f={f} /> <span>{(sc.label || 'online').toLowerCase()}</span>
        <span style={{ marginLeft: 'auto', color: DARK.sub }}>{`${mods.filter((_, j) => f >= beatOr(beats, j, 8 + j * 10) + 10).length}/${mods.length} connected`}</span>
      </div>
    </div>
  );
};

// phone app + its data: the phone on the right, the server/database card on the left, a cable between them
const Phone: React.FC<{ x: number; y: number; w?: number; h?: number; title?: string; children: React.ReactNode; at?: number }> = ({ x, y, w = 380, h = 780, title, children, at = 0 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return <div style={{ position: 'absolute', left: x, top: y, width: w, height: h, borderRadius: 58, background: '#0A0C0B', padding: 12,
    boxShadow: '0 40px 90px rgba(0,0,0,0.6), inset 0 0 0 2px #2C332F', ...enterStyle(f, fps, at, 80) }}>
    <div style={{ width: '100%', height: '100%', borderRadius: 46, background: '#F4F6F3', overflow: 'hidden', position: 'relative' }}>
      <div style={{ height: 58, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 30px', fontFamily: SANS, fontWeight: 700, fontSize: 20, color: '#111' }}>
        <span>9:41</span><i style={{ width: 110, height: 30, borderRadius: 16, background: '#0A0C0B', display: 'block' }} /><span>●●●</span></div>
      <div style={{ padding: '6px 24px 16px', borderBottom: '1px solid #E3E6E2', fontFamily: SANS, fontWeight: 800, fontSize: 28, color: '#161917' }}>{title || 'App'}</div>
      {children}
    </div>
  </div>;
};
const AppScene: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const msgs = (sc.items ?? []).slice(0, 5);
  const top = 380;
  const lastAt = msgs.reduce((m, _, i) => (f >= beatOr(beats, i, 8 + i * 12) ? i : m), -1);
  const cable = `M418 ${top + 330} C 450 ${top + 330}, 440 ${top + 250}, 470 ${top + 250}`;
  return (
    <>
      {/* server / data card */}
      <div style={{ position: 'absolute', left: 0, top: top + 60, width: 420, borderRadius: 22, background: '#141B17', border: '2px solid rgba(170,220,185,0.14)',
        boxShadow: '0 30px 70px rgba(0,0,0,0.55)', overflow: 'hidden', ...enterStyle(f, fps, 0, 60) }}>
        <div style={{ height: 70, display: 'flex', alignItems: 'center', gap: 14, padding: '0 20px', background: '#1A231E', borderBottom: '1px solid rgba(170,220,185,0.1)' }}>
          <div style={{ width: 42, height: 42, borderRadius: 10, background: 'rgba(120,151,127,0.25)', display: 'grid', placeItems: 'center' }}><Glyph icon={sc.icon} size={26} color={DARK.ink} /></div>
          <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 23, color: DARK.ink }}>{sc.title || 'server'}</span>
          <span style={{ marginLeft: 'auto' }}><LED on f={f} /></span>
        </div>
        <div style={{ padding: '10px 0' }}>
          {msgs.map((m, i) => {
            const at = beatOr(beats, i, 8 + i * 12);
            const isNew = i === lastAt && f < at + 40;
            return <div key={i} style={{ display: 'flex', gap: 14, alignItems: 'center', padding: '12px 20px', fontFamily: MONO, fontSize: 19, color: DARK.soft,
              background: isNew ? 'rgba(120,151,127,0.18)' : 'transparent', borderLeft: `4px solid ${isNew ? B.hi : 'transparent'}`, opacity: fade(f, at, 5) }}>
              <span style={{ color: B.green, width: 46 }}>{1040 + i}</span>
              <span style={{ whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis', flex: 1 }}>{(m.value || m.label || '').slice(0, 26)}</span>
            </div>;
          })}
        </div>
        <div style={{ margin: '0 16px 16px', height: 48, borderRadius: 10, background: '#0C110E', display: 'flex', alignItems: 'center', padding: '0 16px', gap: 10,
          fontFamily: MONO, fontSize: 18, color: B.sage }}>
          <span style={{ color: '#6E5A5A' }}>●</span><span style={{ color: '#7A7058' }}>●</span><span style={{ color: '#5E6F60' }}>●</span>
          <span style={{ marginLeft: 8 }}>{sc.label || 'live'}</span><span style={{ marginLeft: 'auto', color: B.hi }}>{Math.max(0, lastAt + 1)} new</span>
        </div>
      </div>
      {/* cable with a packet on every new message */}
      <svg width="856" height="1300" style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        <path d={cable} fill="none" stroke="rgba(170,220,185,0.25)" strokeWidth="5" />
        {msgs.map((_, i) => {
          const at = beatOr(beats, i, 8 + i * 12); const t = interpolate(f, [at - 8, at], [0, 1], C);
          return t > 0 && t < 1 ? <circle key={i} r="8" fill={B.hi} style={{ offsetPath: `path('${cable}')`, offsetDistance: `${(i % 2 ? t : 1 - t) * 100}%`, filter: `drop-shadow(0 0 8px ${B.hi})` } as any} /> : null;
        })}
      </svg>
      <Phone x={470} y={top} title={sc.app || 'Chat'} at={4}>
        <div style={{ padding: '18px 16px', display: 'flex', flexDirection: 'column', gap: 14 }}>
          {msgs.map((m, i) => {
            const at = beatOr(beats, i, 8 + i * 12);
            const me = i % 2 === 1;
            if (f < at - 2) return null;
            return <div key={i} style={{ alignSelf: me ? 'flex-end' : 'flex-start', maxWidth: 270, ...enterStyle(f, fps, at - 2, 24) }}>
              {!me && m.label ? <div style={{ fontFamily: SANS, fontSize: 15, fontWeight: 700, color: '#6E776F', margin: '0 0 4px 8px' }}>{m.label}</div> : null}
              <div style={{ padding: '12px 16px', borderRadius: 20, fontFamily: SANS, fontSize: 21, lineHeight: 1.3, fontWeight: 500,
                background: me ? B.hi : '#E4E8E3', color: '#101511' }}>{m.value || m.label}</div>
            </div>;
          })}
        </div>
      </Phone>
    </>
  );
};

// globe: places on a rotating planet joined by arcs, with a metric card (distance, latency, reach)
const GlobeScene: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const pts = (sc.items ?? []).slice(0, 4);
  const cx = 428, cy = 380 + 330, R = 300;
  const spots = [{ a: -0.55, b: -0.25 }, { a: 0.45, b: -0.42 }, { a: 0.2, b: 0.38 }, { a: -0.35, b: 0.42 }];
  const P2 = (s: { a: number; b: number }) => ({ x: cx + s.a * R, y: cy + s.b * R });
  const dots: { u: number; v: number }[] = [];
  const hash = (n: number) => { const x = Math.sin(n * 12.9898) * 43758.5453; return x - Math.floor(x); };
  for (let i = 0; i < 1400; i++) { const u = hash(i) * 2 - 1, v = hash(i + 7777) * 2 - 1; if (Math.sin(u * 5.5 + 1) * Math.cos(v * 4.2) + 0.6 * Math.sin(u * 2.3 - v * 3.1) > 0.35) dots.push({ u, v }); }
  const rot = f * 0.004;
  return (
    <div style={{ position: 'absolute', left: 0, top: 0, width: 856, height: 1400, ...enterStyle(f, fps, 0, 60) }}>
      <svg width="856" height="1400" style={{ position: 'absolute', overflow: 'visible' }}>
        <defs>
          <radialGradient id="gl" cx="38%" cy="32%" r="75%"><stop offset="0%" stopColor="#2C4536" /><stop offset="60%" stopColor="#15221A" /><stop offset="100%" stopColor="#0A100C" /></radialGradient>
          <clipPath id="gc"><circle cx={cx} cy={cy} r={R} /></clipPath>
        </defs>
        <circle cx={cx} cy={cy} r={R + 26} fill="none" stroke="rgba(120,151,127,0.18)" strokeWidth="30" style={{ filter: 'blur(14px)' }} />
        <circle cx={cx} cy={cy} r={R} fill="url(#gl)" stroke="rgba(170,220,185,0.35)" strokeWidth="2" />
        <g clipPath="url(#gc)">
          {[-0.66, -0.33, 0, 0.33, 0.66].map((v) => <ellipse key={v} cx={cx} cy={cy + v * R} rx={R * Math.sqrt(1 - v * v)} ry={R * 0.08 * Math.sqrt(1 - v * v)} fill="none" stroke="rgba(170,220,185,0.10)" />)}
          {[0, 1, 2, 3, 4, 5].map((k) => { const ph = ((k / 6 + rot) % 1) * Math.PI; return <ellipse key={k} cx={cx} cy={cy} rx={Math.abs(Math.cos(ph)) * R} ry={R} fill="none" stroke="rgba(170,220,185,0.08)" />; })}
          {dots.map((d, i) => { let u = d.u + rot * 2; u = ((u + 1) % 2 + 2) % 2 - 1; const z = Math.sqrt(Math.max(0, 1 - u * u - d.v * d.v * 0.9));
            return z > 0 ? <circle key={i} cx={cx + u * R} cy={cy + d.v * R * 0.95} r={4} fill={B.hi} opacity={0.25 + 0.6 * z} /> : null; })}
        </g>
        {pts.map((_, i) => {
          if (i === 0) return null;
          const a = P2(spots[i - 1]), b = P2(spots[i]); const at = beatOr(beats, i, 10 + i * 14);
          const mx = (a.x + b.x) / 2, my = Math.min(a.y, b.y) - 140;
          const d = `M${a.x} ${a.y} Q ${mx} ${my} ${b.x} ${b.y}`;
          const t = interpolate(f, [at - 6, at + 8], [0, 1], { ...C, easing: ease });
          return <g key={i}><path d={d} fill="none" stroke={B.hi} strokeWidth="3.5" pathLength={1} strokeDasharray={`${t} 1`} style={{ filter: `drop-shadow(0 0 6px ${B.hi})` }} />
            {t >= 1 ? <circle r="7" fill="#EFFFF2" style={{ offsetPath: `path('${d}')`, offsetDistance: `${pulseAt(f, 40, i * 9) * 100}%` } as any} /> : null}</g>;
        })}
      </svg>
      {pts.map((x, i) => {
        const p = P2(spots[i]); const at = beatOr(beats, i, 10 + i * 14);
        const right = p.x < cx;
        return <React.Fragment key={i}>
          <div style={{ position: 'absolute', left: p.x - 14, top: p.y - 14, width: 28, height: 28, borderRadius: '50%', background: B.hi, border: '4px solid #0F1D15',
            boxShadow: `0 0 0 ${8 + 10 * pulseAt(f, 30, i * 7)}px rgba(156,196,165,${0.35 * (1 - pulseAt(f, 30, i * 7))})`, opacity: fade(f, at, 5) }} />
          <div style={{ position: 'absolute', top: p.y - 44, left: right ? p.x - 330 : p.x + 30, width: 300, display: 'flex', justifyContent: right ? 'flex-end' : 'flex-start' }}>
            <div style={{ padding: '12px 18px', borderRadius: 14, background: '#F4F6F3', boxShadow: '0 14px 34px rgba(0,0,0,0.5)', display: 'flex', gap: 12, alignItems: 'center', ...enterStyle(f, fps, at, 24) }}>
              {x.icon ? <Glyph icon={x.icon} size={30} color="#1E2621" /> : null}
              <div><div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 25, color: '#121613', whiteSpace: 'nowrap' }}>{x.label}</div>
                {x.value ? <div style={{ fontFamily: MONO, fontSize: 17, color: '#2E7A55', whiteSpace: 'nowrap' }}>{x.value}</div> : null}</div>
            </div>
          </div>
        </React.Fragment>;
      })}
      {(sc.unit || sc.title) ? <div style={{ position: 'absolute', left: 128, top: cy + R + 50, width: 600, borderRadius: 18, background: '#141B17', border: '2px solid rgba(170,220,185,0.14)',
        padding: '20px 26px', boxShadow: '0 30px 70px rgba(0,0,0,0.55)', ...enterStyle(f, fps, beatOr(beats, pts.length - 1, 30) + 6, 30) }}>
        <div style={{ fontFamily: MONO, fontSize: 18, letterSpacing: '0.12em', color: DARK.sub, textTransform: 'uppercase', marginBottom: 10 }}>{sc.title || 'route'}</div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
          <div style={{ flex: 1, height: 12, borderRadius: 6, background: '#0C110E', overflow: 'hidden' }}>
            <div style={{ height: '100%', width: `${interpolate(f, [beatOr(beats, pts.length - 1, 30) + 6, beatOr(beats, pts.length - 1, 30) + 30], [0, 100], C)}%`, background: `linear-gradient(90deg, ${B.teal}, ${B.hi})` }} /></div>
          <span style={{ fontFamily: MONO, fontWeight: 700, fontSize: 32, color: DARK.ink }}>{sc.value ? `${sc.prefix ?? ''}${Math.round((sc.value) * interpolate(f, [beatOr(beats, pts.length - 1, 30) + 6, beatOr(beats, pts.length - 1, 30) + 30], [0, 1], C)).toLocaleString('en-US')}${sc.suffix ?? ''}` : ''} {sc.unit}</span>
        </div>
      </div> : null}
    </div>
  );
};

// swarm: scale — hundreds of cells lighting up under a big counter (users, devices, requests)
const Swarm: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const tags = (sc.items ?? []).slice(0, 3);
  const cols = 20, rows = 14, cell = 36;
  const v = sc.value || 1000;
  const fill = interpolate(f, [8, 8 + 60], [0, 1], { ...C, easing: Easing.bezier(0.3, 0, 0.2, 1) });
  return (
    <div style={{ position: 'absolute', left: 8, top: 380, width: 840, borderRadius: 26, background: '#121915', border: '2px solid rgba(170,220,185,0.14)',
      boxShadow: '0 40px 90px rgba(0,0,0,0.6)', padding: '28px 30px', ...enterStyle(f, fps, 0, 70) }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
        <div style={{ width: 62, height: 62, borderRadius: 16, background: 'rgba(120,151,127,0.22)', display: 'grid', placeItems: 'center' }}><Glyph icon={sc.icon} size={38} color={DARK.ink} /></div>
        <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 40, color: DARK.ink, letterSpacing: '-0.02em' }}>{sc.title || 'Scale'}</div>
        <div style={{ marginLeft: 'auto', fontFamily: MONO, fontWeight: 700, fontSize: 64, color: DARK.ink }}>{sc.prefix}{Math.round(v * fill).toLocaleString('en-US')}{sc.suffix}</div>
      </div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 16, margin: '14px 0 22px' }}>
        <span style={{ fontFamily: MONO, fontSize: 20, color: B.sage, width: 220 }}>{sc.unit || 'live'}</span>
        <div style={{ flex: 1, height: 12, borderRadius: 6, background: '#0C110E', overflow: 'hidden' }}><div style={{ height: '100%', width: `${fill * 100}%`, background: `linear-gradient(90deg, ${B.teal}, ${B.hi})` }} /></div>
      </div>
      <div style={{ position: 'relative', display: 'grid', gridTemplateColumns: `repeat(${cols}, ${cell}px)`, gap: 3, justifyContent: 'center' }}>
        {Array.from({ length: cols * rows }).map((_, i) => {
          const r = Math.floor(i / cols), c = i % cols;
          const order = ((c * 0.7 + r * 1.3 + ((i * 37) % 11) * 0.6) / (cols * 0.7 + rows * 1.3 + 6));
          const on = order < fill;
          const tw = on ? 0.55 + 0.45 * Math.abs(Math.sin((f + i * 13) / 11)) : 1;
          return <i key={i} style={{ height: cell, borderRadius: 7, display: 'block', background: on ? ['#78977F', '#9CC4A5', '#5E8A6B', '#A2B5A4'][i % 4] : '#1A221D', opacity: on ? tw : 1,
            border: on ? '1px solid rgba(220,255,230,0.25)' : '1px solid rgba(170,220,185,0.05)' }} />;
        })}
        {tags.map((x, i) => {
          const at = beatOr(beats, i, 14 + i * 14);
          return <div key={i} style={{ position: 'absolute', left: [40, 420, 200][i], top: [70, 180, 330][i], padding: '12px 20px', borderRadius: 14, background: '#F4F6F3',
            boxShadow: '0 16px 40px rgba(0,0,0,0.6)', fontFamily: SANS, fontWeight: 750 as any, fontSize: 24, color: '#121613', display: 'flex', gap: 10, alignItems: 'center', ...enterStyle(f, fps, at, 30) }}>
            {x.icon ? <Glyph icon={x.icon} size={26} color="#1E2621" /> : <i style={{ width: 10, height: 10, borderRadius: '50%', background: B.green, display: 'block' }} />}{x.label}</div>;
        })}
      </div>
    </div>
  );
};

// journey: a request travelling through 3-4 stations, each lighting up, with a live log underneath
const Journey: React.FC<{ sc: BuildScene; beats: (number | undefined)[] }> = ({ sc, beats }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const st = (sc.items ?? []).slice(0, 4);
  const n = st.length || 1;
  const top = 380, rowH = 150, x0 = 60;
  return (
    <div style={{ position: 'absolute', left: 8, top, width: 840 }}>
      <svg width="840" height={n * rowH} style={{ position: 'absolute', left: 0, top: 0, overflow: 'visible' }}>
        {st.map((_, i) => {
          if (i === n - 1) return null;
          const at = beatOr(beats, i + 1, 10 + (i + 1) * 14);
          const y0 = i * rowH + 60, y1 = (i + 1) * rowH + 30;
          const t = interpolate(f, [at - 10, at], [0, 1], C);
          return <g key={i}>
            <line x1={x0 + 40} y1={y0 + 30} x2={x0 + 40} y2={y1} stroke="rgba(170,220,185,0.18)" strokeWidth="10" strokeLinecap="round" />
            <line x1={x0 + 40} y1={y0 + 30} x2={x0 + 40} y2={y0 + 30 + (y1 - y0 - 30) * t} stroke={B.hi} strokeWidth="4" strokeLinecap="round" style={{ filter: `drop-shadow(0 0 6px ${B.hi})` }} />
            {t > 0 && t < 1 ? <circle cx={x0 + 40} cy={y0 + 30 + (y1 - y0 - 30) * t} r="10" fill="#EFFFF2" /> : null}
          </g>;
        })}
      </svg>
      {st.map((x, i) => {
        const at = beatOr(beats, i, 10 + i * 14);
        const on = f >= at;
        return <div key={i} style={{ position: 'absolute', left: 0, top: i * rowH, width: 840, height: 120, display: 'flex', alignItems: 'center', gap: 22, ...enterStyle(f, fps, at - 4, 40) }}>
          <div style={{ width: 200, height: 112, flex: 'none', borderRadius: 22, background: on ? 'linear-gradient(160deg, #26332B, #18201B)' : '#141B17',
            border: `2px solid ${on ? ACC[i % 4] : 'rgba(170,220,185,0.12)'}`, boxShadow: on ? glow(ACC[i % 4], 0.35) : 'none', display: 'grid', placeItems: 'center' }}>
            <Glyph icon={x.icon} size={56} color={DARK.ink} /></div>
          <div style={{ flex: 1, minWidth: 0 }}>
            <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 38, color: DARK.ink, letterSpacing: '-0.02em', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>{x.label}</div>
            {x.value ? <div style={{ fontFamily: MONO, fontSize: 22, color: B.sage, marginTop: 6 }}>{typed(x.value, f, at + 4, 2.4)}</div> : null}
          </div>
          <div style={{ fontFamily: MONO, fontSize: 20, color: on ? B.hi : DARK.sub }}>{on ? `${12 + i * 37} ms` : '···'}</div>
        </div>;
      })}
      <div style={{ position: 'absolute', left: 0, top: n * rowH + 20, width: 840, borderRadius: 18, background: '#0C110E', border: '1.5px solid rgba(170,220,185,0.12)', padding: '18px 24px',
        fontFamily: MONO, fontSize: 21, lineHeight: 1.6, color: DARK.soft, opacity: fade(f, 8, 8) }}>
        {st.map((x, i) => {
          const at = beatOr(beats, i, 10 + i * 14);
          return f >= at ? <div key={i}><span style={{ color: B.green }}>{`[${String(i + 1).padStart(2, '0')}]`}</span> {typed(`${(x.label || '').toLowerCase()} → ok`, f, at, 3)}</div> : null;
        })}
      </div>
    </div>
  );
};

// approximate height of every layout in the 856-wide zone, so the scene can be centred under the captions
export const layoutHeight = (sc: BuildScene) => {
  const n = (sc.items ?? []).length;
  switch (sc.layout) {
    case 'rig': return 760; case 'app': return 790; case 'globe': return 880; case 'swarm': return 820; case 'journey': return Math.max(1, Math.min(4, n)) * 150 + 40 + Math.min(4, n) * 34 + 40;
    case 'news': return 560; case 'window': return 56 + 40 + Math.min(4, n) * 112 + 130; case 'terminal': return 116 + Math.min(7, n) * 74; case 'code': return 106 + Math.min(9, n) * 62;
    case 'chat': return 820; case 'flow': return Math.min(4, n) * 230; case 'table': return 146 + Math.min(6, n) * 84; case 'versus': return 640; case 'stat': return 520;
    case 'logos': return n <= 1 ? 520 : Math.ceil(Math.min(4, n) / 2) * 354; case 'steps': return Math.min(5, n) * 128; default: return 500;
  }
};

export const BuildBody: React.FC<{ sc: BuildScene; dur: number; k: number; beats?: (number | undefined)[] }> = ({ sc, dur, k, beats = [] }) => {
  if (sc.layout === 'cta') return <div style={{ position: 'absolute', inset: 0, transform: 'translateX(48px)' }}><Cta sc={sc} dur={dur} /></div>;
  // mockups sit a little lower and larger so they fill the middle of the frame (like the reference)
  // no presenter underneath: the scene is centred in the space below the captions and tracker (screen y ~700-1800)
  const S = 1.1, h = layoutHeight(sc);
  const T = Math.max(90, Math.min(400, 730 - (h * S) / 2));
  return <div style={{ position: 'absolute', inset: 0, transform: `translate(34px, ${T}px) scale(${S})`, transformOrigin: '428px 380px' }}>{bodyOf(sc, dur, k, beats)}</div>;
};
const bodyOf = (sc: BuildScene, dur: number, k: number, beats: (number | undefined)[]) => {
  switch (sc.layout) {
    case 'news': return <News sc={sc} beats={beats} />;
    case 'window': return <Window sc={sc} beats={beats} />;
    case 'terminal': return <Terminal sc={sc} beats={beats} />;
    case 'code': return <Code sc={sc} beats={beats} />;
    case 'chat': return <Chat sc={sc} beats={beats} />;
    case 'flow': return <Flow sc={sc} beats={beats} />;
    case 'table': return <Table sc={sc} beats={beats} />;
    case 'versus': return <Versus sc={sc} beats={beats} />;
    case 'stat': return <Stat sc={sc} k={k} />;
    case 'logos': return <Logos sc={sc} beats={beats} />;
    case 'steps': return <Steps sc={sc} beats={beats} />;
    case 'rig': return <Rig sc={sc} beats={beats} />;
    case 'app': return <AppScene sc={sc} beats={beats} />;
    case 'globe': return <GlobeScene sc={sc} beats={beats} />;
    case 'swarm': return <Swarm sc={sc} beats={beats} />;
    case 'journey': return <Journey sc={sc} beats={beats} />;
    case 'cta': return <Cta sc={sc} dur={dur} />;
    case 'hook': default: return <Hook sc={sc} />;
  }
};
