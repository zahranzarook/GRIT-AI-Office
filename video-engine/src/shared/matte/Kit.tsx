/*
 * Matte kit: ready-made, frame-animated building blocks in the Matte Tactile material (cards, rows, meters, a hardware knob,
 * charts, quotes, avatars, dividers). Everything reads the surface tone and the video accent, so it adopts the style automatically.
 * Recipes adapted from Uiverse.io (MIT): adamgiebl/good-mouse-67, elijahgummer/light-jellyfish-4, Shoh2008/cowardly-catfish-27.
 */
import React from 'react';
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { EASE, FONT, SPRING_GLASS } from '../theme';
import { useAccent } from '../Accent';
import { KineticText } from '../KineticText';
import { Counter } from '../Counter';
import { M } from './tokens';
import { TONE, letterpress, useTone } from './tone';
import { Plate, Well, Pill } from './Surfaces';
import { Glyph, IconTile } from './Icons';

const ez = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE });
const txt = (size: number, weight = 600, color?: string): React.CSSProperties => ({ fontFamily: FONT, fontSize: size, fontWeight: weight, color, lineHeight: 1.2 });

/** Big number card: icon keycap + label + counter + optional delta pill. */
export const StatCard: React.FC<{
  x: number; y: number; w: number; h: number; label: string; value: number; prefix?: string; suffix?: string; decimals?: number;
  format?: (v: number) => string; icon?: string; delta?: string; deltaUp?: boolean; enterAt?: number; countStart?: number; dur?: number; numberSize?: number;
}> = ({ x, y, w, h, label, value, prefix, suffix, decimals = 0, format, icon = 'chart', delta, deltaUp = true, enterAt = 0, countStart, dur = 24, numberSize = 120 }) => {
  const { accent } = useAccent();
  return (
    <Plate enterAt={enterAt} style={{ left: x, top: y, width: w, height: h }}>
      <div style={{ position: 'absolute', left: 32, top: 28 }}><IconTile name={icon} size={92} enterAt={enterAt + 4} accent /></div>
      <div style={{ position: 'absolute', left: 148, top: 46, ...txt(36, 600, M.sub) }}>{label}</div>
      <div style={{ position: 'absolute', left: 32, right: 32, top: h * 0.33 }}><Counter to={value} prefix={prefix} suffix={suffix} decimals={decimals} format={format} start={countStart ?? enterAt + 8} dur={dur} size={numberSize} color={accent} /></div>
      {delta && <div style={{ position: 'absolute', right: 30, bottom: 26 }}><Pill enterAt={(countStart ?? enterAt + 8) + dur} accent style={{ fontSize: 32, padding: '6px 20px' }}><Glyph name={deltaUp ? 'arrowUp' : 'arrowDown'} size={30} color={accent} />{delta}</Pill></div>}
    </Plate>
  );
};

/** Engraved list row: keycap icon, title, subtitle and a free slot on the right (switch, pill, chevron...). */
export const ListRow: React.FC<{ x: number; y: number; w: number; h?: number; icon: string; title: string; sub?: string; right?: React.ReactNode; enterAt?: number; accent?: boolean }> = ({ x, y, w, h = 150, icon, title, sub, right, enterAt = 0, accent }) => {
  const tone = useTone();
  return (
    <Well enterAt={enterAt} radius={h / 2} style={{ left: x, top: y, width: w, height: h }}>
      <div style={{ position: 'absolute', left: 22, top: (h - (h - 44)) / 2 }}><IconTile name={icon} size={h - 44} shape="round" enterAt={enterAt + 4} accent={accent} /></div>
      <div style={{ position: 'absolute', left: h + 6, top: 0, bottom: 0, right: right ? 260 : 30, display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
        <div style={{ ...txt(42, 700, TONE[tone].ink), textShadow: letterpress(tone), whiteSpace: 'nowrap' }}>{title}</div>
        {sub && <div style={{ ...txt(32, 500, TONE[tone].sub), whiteSpace: 'nowrap' }}>{sub}</div>}
      </div>
      {right && <div style={{ position: 'absolute', right: 30, top: 0, bottom: 0, display: 'flex', alignItems: 'center' }}>{right}</div>}
    </Well>
  );
};

/** Horizontal meter: engraved track, accent fill, raised end-cap with LED. value 0..1. */
export const Meter: React.FC<{ x: number; y: number; w: number; label: string; value: number; valueText?: string; enterAt?: number; dur?: number }> = ({ x, y, w, label, value, valueText, enterAt = 0, dur = 26 }) => {
  const f = useCurrentFrame(); const { accent } = useAccent(); const tone = useTone();
  const o = ez(f, enterAt, enterAt + 12); const p = ez(f, enterAt + 6, enterAt + 6 + dur) * value;
  const trackW = w, fillW = Math.max(44, (trackW - 12) * p);
  return (
    <div style={{ position: 'absolute', left: x, top: y, width: w, opacity: o, transform: `translateY(${(1 - o) * 24}px)` }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 14, ...txt(36, 600, TONE[tone].soft), textShadow: letterpress(tone) }}><span>{label}</span><span style={{ color: accent }}>{valueText ?? `${Math.round(p * 100)}%`}</span></div>
      <div style={{ position: 'relative', height: 52, borderRadius: 26, backgroundColor: tone === 'dark' ? '#121313' : M.bg, boxShadow: tone === 'dark' ? 'inset 0 3px 8px rgba(0,0,0,0.7), 0 1px 0 rgba(255,255,255,0.08)' : 'inset 5px 5px 12px #bcbcbc, inset -5px -5px 12px #ffffff' }}>
        <div style={{ position: 'absolute', left: 6, top: 6, height: 40, width: fillW, borderRadius: 20, background: `linear-gradient(180deg, ${accent}, ${accent}cc)`, boxShadow: 'inset 0 2px 3px rgba(255,255,255,0.45), inset 0 -2px 3px rgba(0,0,0,0.18)' }} />
        <div style={{ position: 'absolute', left: 6 + fillW - 40, top: 6, width: 40, height: 40, borderRadius: 20, background: tone === 'dark' ? M.plate : M.bg, boxShadow: '3px 3px 7px rgba(0,0,0,0.25), -2px -2px 5px rgba(255,255,255,0.7), inset 1px 1px 2px rgba(255,255,255,0.8)' }}>
          <div style={{ position: 'absolute', left: 15, top: 15, width: 10, height: 10, borderRadius: 5, background: accent, boxShadow: `0 0 6px 2px ${accent}` }} />
        </div>
      </div>
    </div>
  );
};

/** Rotary hardware knob with tick marks and an LED indicator. value 0..1 sweeps 270 degrees. */
export const Knob: React.FC<{ x: number; y: number; size?: number; value: number; label?: string; valueText?: string; enterAt?: number; dur?: number }> = ({ x, y, size = 320, value, label, valueText, enterAt = 0, dur = 34 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig(); const { accent } = useAccent(); const tone = useTone();
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS }); const o = ez(f, enterAt, enterAt + 10);
  const p = ez(f, enterAt + 8, enterAt + 8 + dur) * value; const ang = -135 + 270 * p;
  const R = size / 2, dark = tone === 'dark';
  const ticks = Array.from({ length: 11 }, (_, i) => -135 + (270 * i) / 10);
  const lit = (a: number) => a <= ang + 0.1;
  return (
    <div style={{ position: 'absolute', left: x, top: y, width: size, opacity: o, transform: `translateY(${(1 - s) * 30}px)` }}>
      <div style={{ position: 'relative', width: size, height: size }}>
        {ticks.map((a, i) => (
          <div key={i} style={{ position: 'absolute', left: R - 3, top: 0, width: 6, height: 20, borderRadius: 3, transformOrigin: `3px ${R}px`, transform: `rotate(${a}deg)`, background: lit(a) ? accent : (dark ? '#2a2b2d' : '#bcbcbc'), boxShadow: lit(a) ? `0 0 8px 1px ${accent}88` : 'none' }} />
        ))}
        <div style={{ position: 'absolute', left: size * 0.13, top: size * 0.13, width: size * 0.74, height: size * 0.74, borderRadius: '50%', backgroundColor: dark ? M.plate : M.bg, boxShadow: dark ? '10px 10px 24px rgba(0,0,0,0.6), -6px -6px 16px rgba(255,255,255,0.05), inset 0 1px 0 rgba(255,255,255,0.15)' : '14px 14px 30px #b0b0b6, -14px -14px 30px #ffffff, inset 1px 1px 2px rgba(255,255,255,0.9)', border: dark ? '1px solid rgba(255,255,255,0.08)' : `2px solid ${M.rim}` }}>
          <div style={{ position: 'absolute', inset: size * 0.07, borderRadius: '50%', boxShadow: dark ? 'inset 4px 4px 10px rgba(0,0,0,0.6), inset -3px -3px 8px rgba(255,255,255,0.05)' : 'inset 6px 6px 14px #bcbcbc, inset -6px -6px 14px #ffffff' }} />
          <div style={{ position: 'absolute', left: '50%', top: '50%', width: 0, height: 0, transform: `rotate(${ang}deg)` }}>
            <div style={{ position: 'absolute', left: -8, top: -size * 0.27, width: 16, height: 16, borderRadius: 8, background: accent, boxShadow: `0 0 10px 3px ${accent}` }} />
          </div>
          {valueText && <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', ...txt(size * 0.2, 700, TONE[tone].ink), textShadow: letterpress(tone) }}>{valueText}</div>}
        </div>
      </div>
      {label && <div style={{ textAlign: 'center', marginTop: 10, ...txt(36, 600, TONE[tone].sub) }}>{label}</div>}
    </div>
  );
};

/** Bar chart in an engraved well. Bars rise as raised capsules; the highlighted one takes the accent. */
export const BarChart: React.FC<{ x: number; y: number; w: number; h: number; data: { label: string; value: number }[]; max?: number; highlight?: number; enterAt?: number; format?: (v: number) => string }> = ({ x, y, w, h, data, max, highlight = -1, enterAt = 0, format }) => {
  const f = useCurrentFrame(); const { accent } = useAccent(); const M2 = max ?? Math.max(...data.map((d) => d.value));
  const n = data.length, padX = 40, slot = (w - padX * 2) / n, bw = Math.min(slot * 0.56, 150), chartH = h - 190;
  return (
    <Well enterAt={enterAt} style={{ left: x, top: y, width: w, height: h }}>
      {data.map((d, i) => {
        const p = ez(f, enterAt + 10 + i * 6, enterAt + 40 + i * 6), hh = Math.max(24, (d.value / M2) * chartH * p), hi = i === highlight;
        return (
          <React.Fragment key={i}>
            <div style={{ position: 'absolute', left: padX + slot * i + (slot - bw) / 2, bottom: 100, width: bw, height: hh, borderRadius: bw / 2, background: hi ? `linear-gradient(180deg, ${accent}, ${accent}cc)` : M.bg, border: hi ? 'none' : `2px solid ${M.rim}`, boxSizing: 'border-box',
              boxShadow: hi ? 'inset 0 2px 3px rgba(255,255,255,0.45), 6px 6px 14px rgba(0,0,0,0.18)' : '8px 8px 16px #b0b0b6, -6px -6px 14px #ffffff, inset 1px 1px 2px rgba(255,255,255,0.9)' }} />
            <div style={{ position: 'absolute', left: padX + slot * i, width: slot, bottom: 100 + hh + 14, textAlign: 'center', opacity: p, ...txt(38, 700, hi ? accent : M.ink), textShadow: letterpress('light') }}>{format ? format(d.value) : d.value}</div>
            <div style={{ position: 'absolute', left: padX + slot * i, width: slot, bottom: 40, textAlign: 'center', ...txt(32, 500, M.sub) }}>{d.label}</div>
          </React.Fragment>
        );
      })}
    </Well>
  );
};

/** Line chart in an engraved well with engraved gridlines, an accent line that draws on, and an LED end point. */
export const LineChart: React.FC<{ x: number; y: number; w: number; h: number; points: number[]; labels?: string[]; enterAt?: number; dur?: number }> = ({ x, y, w, h, points, labels, enterAt = 0, dur = 40 }) => {
  const f = useCurrentFrame(); const { accent } = useAccent(); const p = ez(f, enterAt + 10, enterAt + 10 + dur);
  const padX = 50, top = 50, bottom = labels ? 110 : 60, cw = w - padX * 2, ch = h - top - bottom;
  const lo = Math.min(...points), hi = Math.max(...points), rng = hi - lo || 1;
  const pts = points.map((v, i) => [padX + (cw * i) / (points.length - 1), top + ch - ((v - lo) / rng) * ch] as const);
  const segs = pts.slice(1).map((q, i) => Math.hypot(q[0] - pts[i][0], q[1] - pts[i][1])); const L = segs.reduce((a, b) => a + b, 0);
  const cur = L * p; let acc = 0, ex = pts[0][0], ey = pts[0][1];
  for (let i = 0; i < segs.length; i++) { if (acc + segs[i] >= cur) { const t = (cur - acc) / segs[i]; ex = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t; ey = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t; break; } acc += segs[i]; ex = pts[i + 1][0]; ey = pts[i + 1][1]; }
  return (
    <Well enterAt={enterAt} style={{ left: x, top: y, width: w, height: h }}>
      <svg width={w} height={h} style={{ position: 'absolute', inset: 0, overflow: 'visible' }}>
        {[0, 1, 2, 3].map((i) => { const gy = top + (ch * i) / 3; return (<g key={i}><line x1={padX} x2={w - padX} y1={gy} y2={gy} stroke="#bcbcbc" strokeWidth={2} /><line x1={padX} x2={w - padX} y1={gy + 2} y2={gy + 2} stroke="#fff" strokeWidth={2} /></g>); })}
        <polyline points={pts.map((q) => q.join(',')).join(' ')} fill="none" stroke="rgba(0,0,0,0.12)" strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={L} strokeDashoffset={L * (1 - p)} transform="translate(3 5)" />
        <polyline points={pts.map((q) => q.join(',')).join(' ')} fill="none" stroke={accent} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={L} strokeDashoffset={L * (1 - p)} />
        <circle cx={ex} cy={ey} r={18} fill={M.bg} stroke={M.rim} strokeWidth={2} /><circle cx={ex} cy={ey} r={8} fill={accent} style={{ filter: `drop-shadow(0 0 6px ${accent})` }} />
      </svg>
      {labels && labels.map((l, i) => <div key={i} style={{ position: 'absolute', left: padX + (cw * i) / (labels.length - 1) - 60, width: 120, bottom: 30, textAlign: 'center', ...txt(32, 500, M.sub) }}>{l}</div>)}
    </Well>
  );
};

/** Pull-quote / key statement card with an engraved quote mark. */
export const Callout: React.FC<{ x: number; y: number; w: number; h: number; lines: string[]; by?: string; size?: number; accentWords?: string[]; enterAt?: number }> = ({ x, y, w, h, lines, by, size = 50, accentWords, enterAt = 0 }) => (
  <Plate enterAt={enterAt} style={{ left: x, top: y, width: w, height: h }}>
    <div style={{ position: 'absolute', left: 40, top: 36 }}><Glyph name="quote" size={84} color="#2F7BFF" /></div>
    <div style={{ position: 'absolute', left: 44, right: 40, top: 150 }}><KineticText lines={lines} size={size} align="left" weight={700} at={enterAt + 8} accentWords={accentWords} lineHeight={1.2} /></div>
    {by && <div style={{ position: 'absolute', left: 44, bottom: 34 }}><Pill enterAt={enterAt + 26} style={{ fontSize: 32, padding: '6px 22px' }}>{by}</Pill></div>}
  </Plate>
);

/** Round avatar: raised ring with an inset photo (matte graded) or initials. */
export const Avatar: React.FC<{ x: number; y: number; size?: number; src?: string; initials?: string; enterAt?: number }> = ({ x, y, size = 160, src, initials = '?', enterAt = 0 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig(); const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS }); const o = ez(f, enterAt, enterAt + 8);
  return (
    <div style={{ position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: '50%', backgroundColor: M.bg, border: `2px solid ${M.rim}`, boxSizing: 'border-box', opacity: o, transform: `scale(${0.94 + 0.06 * s})`, boxShadow: `${size * 0.08}px ${size * 0.08}px ${size * 0.2}px #b0b0b6, -${size * 0.08}px -${size * 0.08}px ${size * 0.2}px #fff` }}>
      <div style={{ position: 'absolute', inset: size * 0.08, borderRadius: '50%', overflow: 'hidden', boxShadow: 'inset 4px 4px 10px rgba(0,0,0,0.25)', background: M.bgLo, display: 'flex', alignItems: 'center', justifyContent: 'center', ...txt(size * 0.34, 700, M.inkSoft) }}>
        {src ? <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'saturate(0.9) contrast(0.96)' }} /> : initials}
        <div style={{ position: 'absolute', inset: 0, borderRadius: '50%', boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.15), inset 3px 4px 10px rgba(0,0,0,0.22)', pointerEvents: 'none' }} />
      </div>
    </div>
  );
};

/** Engraved divider line. */
export const Divider: React.FC<{ x: number; y: number; w: number; tone?: 'light' | 'dark' }> = ({ x, y, w, tone: tp }) => {
  const ctx = useTone(); const tone = tp ?? ctx;
  return <div style={{ position: 'absolute', left: x, top: y, width: w, height: 4 }}><div style={{ height: 2, background: tone === 'dark' ? 'rgba(0,0,0,0.7)' : '#bcbcbc' }} /><div style={{ height: 2, background: tone === 'dark' ? 'rgba(255,255,255,0.10)' : '#ffffff' }} /></div>;
};
