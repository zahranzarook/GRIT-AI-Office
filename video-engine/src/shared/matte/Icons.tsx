/*
 * Matte icon system. Glyphs are 24x24 line icons (round caps) drawn ENGRAVED: a dark stroke with a light edge below it
 * (reversed on matte black), so they look pressed into the surface like the Uiverse controls. IconTile is a keycap: a raised
 * neumorphic tile that presses in (the neumorphic button's pressed state) when `pressAt` is reached.
 * Surface recipes adapted from Uiverse.io (MIT): adamgiebl/good-mouse-67 (soft body, paired shadows), elijahgummer/light-jellyfish-4 (matte black, LED).
 */
import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { SPRING_GLASS } from '../theme';
import { useAccent } from '../Accent';
import { M } from './tokens';
import { useTone } from './tone';

export const ICON_PATHS: Record<string, string> = {
  check: 'M5 12.5l4.5 4.5L19 7.5',
  close: 'M6 6l12 12M18 6L6 18',
  plus: 'M12 5v14M5 12h14',
  minus: 'M5 12h14',
  arrowRight: 'M5 12h14M13 6l6 6-6 6',
  arrowLeft: 'M19 12H5M11 6l-6 6 6 6',
  arrowUp: 'M12 19V5M6 11l6-6 6 6',
  arrowDown: 'M12 5v14M6 13l6 6 6-6',
  chevronRight: 'M9 6l6 6-6 6',
  play: 'M8 5v14l11-7z',
  pause: 'M8 5v14M16 5v14',
  search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4',
  link: 'M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1',
  copy: 'M9 9h10a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V10a1 1 0 0 1 1-1zM5 15V5a1 1 0 0 1 1-1h10',
  code: 'M8 8l-5 4 5 4M16 8l5 4-5 4M14 5l-4 14',
  terminal: 'M5 4h14a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2zM7 10l3 2.5L7 15M12 15h5',
  lock: 'M7 11h10a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-6a2 2 0 0 1 2-2zM8 11V8a4 4 0 0 1 8 0v3',
  unlock: 'M7 11h10a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-6a2 2 0 0 1 2-2zM8 11V8a4 4 0 0 1 7.5-2',
  star: 'M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9L12 16.9 6.8 19.7l1-5.9L3.5 9.7l5.9-.8z',
  heart: 'M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.4A4 4 0 0 1 19 10c0 5.6-7 10-7 10z',
  bolt: 'M13 3L5 13h6l-1 8 8-10h-6z',
  globe: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18',
  chat: 'M5 5h14a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2h-6l-4 3.5V17H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2z',
  user: 'M12 4a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM4 20c1-4 4-6 8-6s7 2 8 6',
  mail: 'M5 5h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM3 7l9 6 9-6',
  bell: 'M6 16v-5a6 6 0 0 1 12 0v5l2 2H4zM10 21h4',
  sliders: 'M4 7h9M17 7h3M4 17h3M11 17h9M15 5a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM9 15a2 2 0 1 0 0 4 2 2 0 0 0 0-4z',
  home: 'M4 11l8-7 8 7M6 10v9h12v-9',
  download: 'M12 4v11M7 11l5 5 5-5M5 20h14',
  upload: 'M12 16V5M7 9l5-5 5 5M5 20h14',
  image: 'M5 5h14a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM9 8.5a1.5 1.5 0 1 0 0 3 1.5 1.5 0 0 0 0-3zM4 18l5-5 4 4 3-3 4 4',
  video: 'M5 6h9a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2zM16 10l5-3v10l-5-3',
  mic: 'M12 3a3 3 0 0 0-3 3v5a3 3 0 0 0 6 0V6a3 3 0 0 0-3-3zM5 11a7 7 0 0 0 14 0M12 18v3',
  speaker: 'M4 10v4h4l5 4V6l-5 4zM16 9a4 4 0 0 1 0 6M18.5 6.5a8 8 0 0 1 0 11',
  chart: 'M5 20V10M12 20V4M19 20v-7',
  trendUp: 'M3 17l6-6 4 4 8-8M15 7h6v6',
  dollar: 'M12 3v18M16 7.5C15 6 13.5 5.5 12 5.5c-2.5 0-4 1.2-4 3 0 4.5 8 2.5 8 7 0 1.8-1.7 3-4 3-1.6 0-3.2-.6-4.2-2',
  calendar: 'M6 5h12a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2zM4 10h16M8 3v4M16 3v4',
  clock: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3 2',
  shield: 'M12 3l7 3v5c0 5-3 8.5-7 10-4-1.5-7-5-7-10V6z',
  warning: 'M12 4l9 16H3zM12 10v4M12 17.4v.2',
  info: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 11v6M12 7.4v.2',
  sparkles: 'M12 4l1.8 4.7L18.5 10l-4.7 1.8L12 16.5l-1.8-4.7L5.5 10l4.7-1.3zM18 16l.8 2 2 .8-2 .8-.8 2-.8-2-2-.8 2-.8z',
  chip: 'M9 7h6a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H9a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2zM10 4v3M14 4v3M10 17v3M14 17v3M4 10h3M4 14h3M17 10h3M17 14h3',
  folder: 'M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z',
  file: 'M7 3h7l5 5v11a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM14 3v5h5',
  eye: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z',
  pin: 'M12 21s-6-5.5-6-11a6 6 0 0 1 12 0c0 5.5-6 11-6 11zM12 7.5a2.5 2.5 0 1 0 0 5 2.5 2.5 0 0 0 0-5z',
  bag: 'M6 8h12l-1 12H7zM9 8V6a3 3 0 0 1 6 0v2',
  bank: 'M3 10l9-6 9 6M5 10v8M9 10v8M15 10v8M19 10v8M3 20h18',
  phone: 'M8 3h8a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H8a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM11 18h2',
  pulse: 'M3 12h4l2-6 4 12 2-6h6',
  quote: 'M7 7h4v5a4 4 0 0 1-4 4M15 7h4v5a4 4 0 0 1-4 4',
  menu: 'M4 7h16M4 12h16M4 17h16',
  flag: 'M6 21V4M6 5h11l-2 4 2 4H6',
};
const FILLED = new Set(['play']);
export type IconName = keyof typeof ICON_PATHS;

/** Engraved line glyph. `size` is the box in px. */
export const Glyph: React.FC<{ name: string; size?: number; color?: string; tone?: 'light' | 'dark'; stroke?: number }> = ({ name, size = 64, color, tone: toneProp, stroke = 2 }) => {
  const ctx = useTone(); const tone = toneProp ?? ctx;
  const d = ICON_PATHS[name] ?? ICON_PATHS.info;
  const ink = color ?? (tone === 'dark' ? '#F5F7FA' : '#3a3f47');
  const hi = tone === 'dark' ? 'rgba(0,0,0,0.65)' : 'rgba(255,255,255,0.95)';     // edge light (below-right on light, above-left on dark)
  const lo = tone === 'dark' ? 'rgba(255,255,255,0.10)' : 'rgba(0,0,0,0.20)';
  const filled = FILLED.has(name);
  const layer = (c: string, dx: number, dy: number, f?: boolean) => (
    <path d={d} transform={`translate(${dx} ${dy})`} fill={f ? c : 'none'} stroke={f ? 'none' : c} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" />
  );
  const o = 0.55;
  const dir = tone === 'dark' ? -1 : 1;
  return (
    <svg width={size} height={size} viewBox="0 0 24 24" style={{ overflow: 'visible', display: 'block' }}>
      {layer(hi, o * dir, o * dir, filled)}
      {layer(lo, -o * dir * 0.5, -o * dir * 0.5, filled)}
      {layer(ink, 0, 0, filled)}
    </svg>
  );
};

/** Keycap tile: raised neumorphic tile with an engraved glyph. Presses in at `pressAt` and releases after `hold` frames. */
export const IconTile: React.FC<{
  name: string; size?: number; shape?: 'round' | 'square'; tone?: 'light' | 'dark'; accent?: boolean | string;
  enterAt?: number; pressAt?: number; hold?: number; held?: boolean; style?: React.CSSProperties;
}> = ({ name, size = 140, shape = 'square', tone: toneProp, accent, enterAt = 0, pressAt = 9999, hold = 14, held = false, style }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const ctx = useTone(); const tone = toneProp ?? ctx;
  const { accent: A } = useAccent();
  const acc = typeof accent === 'string' ? accent : A;
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const o = interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const ease = Easing.bezier(0.42, 0, 0.58, 1);
  const inn = interpolate(f, [pressAt, pressAt + 6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
  const out = held ? 0 : interpolate(f, [pressAt + hold, pressAt + hold + 6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
  const p = inn - out;                                  // 0 raised, 1 pressed
  const off = size * 0.085, blur = size * 0.22, dark = tone === 'dark';
  const raised = dark
    ? `${off}px ${off}px ${blur}px rgba(0,0,0,${0.55 * (1 - p)}), -${off}px -${off}px ${blur}px rgba(255,255,255,${0.05 * (1 - p)}), inset 0 1px 0 rgba(255,255,255,0.14)`
    : `${off}px ${off}px ${blur}px rgba(176,176,182,${1 - p}), -${off}px -${off}px ${blur}px rgba(255,255,255,${1 - p}), inset 1px 1px 2px rgba(255,255,255,${0.9 * (1 - p)})`;
  const pressed = dark
    ? `inset ${off * 0.7}px ${off * 0.7}px ${blur * 0.6}px rgba(0,0,0,${0.8 * p}), inset -${off * 0.5}px -${off * 0.5}px ${blur * 0.5}px rgba(255,255,255,${0.05 * p})`
    : `inset ${off * 0.7}px ${off * 0.7}px ${blur * 0.6}px rgba(188,188,188,${p}), inset -${off * 0.7}px -${off * 0.7}px ${blur * 0.6}px rgba(255,255,255,${p})`;
  const radius = shape === 'round' ? size / 2 : size * 0.28;
  const led = accent ? `0 0 ${size * 0.05}px ${size * 0.02}px ${acc}, 0 0 ${size * 0.025}px ${size * 0.01}px ${acc}` : undefined;
  return (
    <div style={{ position: 'relative', width: size, height: size, borderRadius: radius, boxSizing: 'border-box', backgroundColor: dark ? M.plate : M.bg,
      border: dark ? '1px solid rgba(255,255,255,0.08)' : `2px solid ${M.rim}`, boxShadow: `${raised}, ${pressed}`, opacity: o, transform: `translateY(${(1 - s) * 24}px) scale(${(0.94 + 0.06 * s) * (1 - 0.03 * p)})`,
      display: 'flex', alignItems: 'center', justifyContent: 'center', ...style }}>
      <Glyph name={name} size={size * 0.46} color={accent ? acc : undefined} tone={tone} stroke={2.1} />
      {accent && <div style={{ position: 'absolute', right: size * 0.12, top: size * 0.12, width: size * 0.07, height: size * 0.07, borderRadius: '50%', background: acc, boxShadow: led }} />}
    </div>
  );
};
