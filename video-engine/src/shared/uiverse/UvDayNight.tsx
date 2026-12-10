/*
 * From Uiverse.io by Galahhad - https://uiverse.io/Galahhad/strong-squid-82
 * MIT License, Copyright (c) https://youtu.be/S6T6hrc8cQo, Galahhad (Galahad)
 *
 * Adapted to React/Remotion and turned into a story-driven TWO-STATE SWITCH ARCHITECTURE in the
 * Matte Tactile material. Kept from the original: the 5.625em x 2.5em pill at 30 px, the 3.375em halo
 * circle with its two soft rings sliding across, a second face that slides over the first
 * (the moon covering the sun), one decoration layer that sinks out of the track while another drops in
 * (clouds out, stars in), the track colour change, and the original .5 s / .3 s cubic-bezier curves.
 *
 * What changes per story: everything visual. State A and state B each define
 *   face  : what sits on the knob (an engraved icon, short text, or any small React node)
 *   track : the track colour in that state
 *   layer : decorations living in the track for that state (A sinks out, B drops in)
 * so the same mechanism can show segregated -> integrated, closed -> open, old -> new, offline -> live,
 * winter -> summer, day -> night ... Build the faces/layers from matte parts (Glyph, letterpressed
 * text, embossed blobs, small keycaps) and the video's one accent. `MatteDayNight` is just one preset.
 * The checkbox state is driven by the frame clock (toggleAt = A -> B, offAt = back to A).
 */
import React from 'react';
import { Easing, interpolateColors, useCurrentFrame } from 'remotion';
import { Glyph } from '../matte/Icons';
import { FONT } from '../theme';

const tr = Easing.bezier(0, -0.02, 0.4, 1.25);   // --transition .5s
const trC = Easing.bezier(0, -0.02, 0.35, 1.17); // --circle-transition .3s
const E = 30;                                     // 1em = 30 px (--toggle-size)
/** Track size in px before `scale` (design your layers inside this box). */
export const SWITCH_TRACK = { w: 5.625 * E, h: 2.5 * E };
const STARS = 'M135.831 3.00688C135.055 3.85027 134.111 4.29946 133 4.35447C134.111 4.40947 135.055 4.85867 135.831 5.71123C136.607 6.55462 136.996 7.56303 136.996 8.72727C136.996 7.95722 137.172 7.25134 137.525 6.59129C137.886 5.93124 138.372 5.39954 138.98 5.00535C139.598 4.60199 140.268 4.39114 141 4.35447C139.88 4.2903 138.936 3.85027 138.16 3.00688C137.384 2.16348 136.996 1.16425 136.996 0C136.996 1.16425 136.607 2.16348 135.831 3.00688ZM31 23.3545C32.1114 23.2995 33.0551 22.8503 33.8313 22.0069C34.6075 21.1635 34.9956 20.1642 34.9956 19C34.9956 20.1642 35.3837 21.1635 36.1599 22.0069C36.9361 22.8503 37.8798 23.2903 39 23.3545C38.2679 23.3911 37.5976 23.602 36.9802 24.0053C36.3716 24.3995 35.8864 24.9312 35.5248 25.5913C35.172 26.2513 34.9956 26.9572 34.9956 27.7273C34.9956 26.563 34.6075 25.5546 33.8313 24.7112C33.0551 23.8587 32.1114 23.4095 31 23.3545ZM0 36.3545C1.11136 36.2995 2.05513 35.8503 2.83131 35.0069C3.6075 34.1635 3.99559 33.1642 3.99559 32C3.99559 33.1642 4.38368 34.1635 5.15987 35.0069C5.93605 35.8503 6.87982 36.2903 8 36.3545C7.26792 36.3911 6.59757 36.602 5.98015 37.0053C5.37155 37.3995 4.88644 37.9312 4.52481 38.5913C4.172 39.2513 3.99559 39.9572 3.99559 40.7273C3.99559 39.563 3.6075 38.5546 2.83131 37.7112C2.05513 36.8587 1.11136 36.4095 0 36.3545ZM56.8313 24.0069C56.0551 24.8503 55.1114 25.2995 54 25.3545C55.1114 25.4095 56.0551 25.8587 56.8313 26.7112C57.6075 27.5546 57.9956 28.563 57.9956 29.7273C57.9956 28.9572 58.172 28.2513 58.5248 27.5913C58.8864 26.9312 59.3716 26.3995 59.9802 26.0053C60.5976 25.602 61.2679 25.3911 62 25.3545C60.8798 25.2903 59.9361 24.8503 59.1599 24.0069C58.3837 23.1635 57.9956 22.1642 57.9956 21C57.9956 22.1642 57.6075 23.1635 56.8313 24.0069ZM81 25.3545C82.1114 25.2995 83.0551 24.8503 83.8313 24.0069C84.6075 23.1635 84.9956 22.1642 84.9956 21C84.9956 22.1642 85.3837 23.1635 86.1599 24.0069C86.9361 24.8503 87.8798 25.2903 89 25.3545C88.2679 25.3911 87.5976 25.602 86.9802 26.0053C86.3716 26.3995 85.8864 26.9312 85.5248 27.5913C85.172 28.2513 84.9956 28.9572 84.9956 29.7273C84.9956 28.563 84.6075 27.5546 83.8313 26.7112C83.0551 25.8587 82.1114 25.4095 81 25.3545ZM136 36.3545C137.111 36.2995 138.055 35.8503 138.831 35.0069C139.607 34.1635 139.996 33.1642 139.996 32C139.996 33.1642 140.384 34.1635 141.16 35.0069C141.936 35.8503 142.88 36.2903 144 36.3545C143.268 36.3911 142.598 36.602 141.98 37.0053C141.372 37.3995 140.886 37.9312 140.525 38.5913C140.172 39.2513 139.996 39.9572 139.996 40.7273C139.996 39.563 139.607 38.5546 138.831 37.7112C138.055 36.8587 137.111 36.4095 136 36.3545ZM101.831 49.0069C101.055 49.8503 100.111 50.2995 99 50.3545C100.111 50.4095 101.055 50.8587 101.831 51.7112C102.607 52.5546 102.996 53.563 102.996 54.7273C102.996 53.9572 103.172 53.2513 103.525 52.5913C103.886 51.9312 104.372 51.3995 104.98 51.0053C105.598 50.602 106.268 50.3911 107 50.3545C105.88 50.2903 104.936 49.8503 104.16 49.0069C103.384 48.1635 102.996 47.1642 102.996 46C102.996 47.1642 102.607 48.1635 101.831 49.0069Z';

export type SwitchState = {
  /** knob face: a React node, or an engraved icon / short text on a coloured disc */
  face?: React.ReactNode | { icon?: string; text?: string; color?: string; ink?: string };
  /** track colour in this state */
  track?: string;
  /** decorations inside the track (px inside SWITCH_TRACK). A's layer sinks out, B's layer drops in. */
  layer?: React.ReactNode;
};

const Face: React.FC<{ face: SwitchState['face']; size: number }> = ({ face, size }) => {
  if (face === undefined || face === null) return null;
  if (React.isValidElement(face) || typeof face !== 'object') return <>{face}</>;
  const f = face as { icon?: string; text?: string; color?: string; ink?: string };
  return (
    <div style={{ width: '100%', height: '100%', borderRadius: '50%', background: f.color ?? '#e6e7ea', display: 'flex', alignItems: 'center', justifyContent: 'center',
      boxShadow: '1.9px 1.9px 1.9px 0 rgba(254,255,239,0.61) inset, 0 -1.9px 1.9px 0 rgba(0,0,0,0.25) inset' }}>
      {f.icon && <Glyph name={f.icon} size={size * 0.58} color={f.ink ?? '#ffffff'} tone="dark" />}
      {!f.icon && f.text && <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: size * (f.text.length > 2 ? 0.3 : 0.42), color: f.ink ?? '#ffffff', letterSpacing: '-0.02em' }}>{f.text}</div>}
    </div>
  );
};

/** The generic two-state switch (Galahhad architecture). */
export const MatteStateSwitch: React.FC<{
  a: SwitchState; b: SwitchState; scale?: number; toggleAt?: number; offAt?: number; style?: React.CSSProperties;
}> = ({ a, b, scale = 3, toggleAt = 9999, offAt, style }) => {
  const f = useCurrentFrame();
  const step = (at: number | undefined, dur: number, e: (t: number) => number) => at === undefined ? 0 : e(Math.min(1, Math.max(0, (f - at) / dur)));
  const p = step(toggleAt, 15, tr) - step(offAt, 15, tr);       // 0 = A, 1 = B (may overshoot slightly, like the original)
  const pc = step(toggleAt, 9, trC) - step(offAt, 9, trC);
  const W = SWITCH_TRACK.w, H = SWITCH_TRACK.h, CD = 3.375 * E, SD = 2.125 * E, off = -(CD - H) / 2;
  const q = Math.min(1, Math.max(0, p));
  const track = interpolateColors(q, [0, 1], [a.track ?? '#dfe2e6', b.track ?? '#1b1c1c']);
  return (
    <div style={{ width: W * scale, height: H * scale, ...style }}>
      <div style={{ position: 'relative', width: W, height: H, transform: `scale(${scale})`, transformOrigin: '0 0', borderRadius: 6.25 * E, overflow: 'hidden', background: track,
        boxShadow: '0 -1.9px 1.9px rgba(0,0,0,0.25), 0 1.9px 3.75px rgba(255,255,255,0.94)' }}>
        {/* state A decorations sink out */}
        {a.layer && <div style={{ position: 'absolute', inset: 0, transform: `translateY(${110 * p}%)`, opacity: 1 - 0.4 * q }}>{a.layer}</div>}
        {/* state B decorations drop in */}
        {b.layer && <div style={{ position: 'absolute', inset: 0, transform: `translateY(${-110 * (1 - p)}%)`, opacity: q }}>{b.layer}</div>}
        {/* halo + faces: B slides over A */}
        <div style={{ position: 'absolute', width: CD, height: CD, top: off, left: off + (W - 2 * off - CD) * pc, borderRadius: 6.25 * E, display: 'flex', background: 'rgba(255,255,255,0.1)',
          boxShadow: `inset 0 0 0 ${CD}px rgba(255,255,255,0.1), 0 0 0 ${0.625 * E}px rgba(255,255,255,${0.1 + 0.08 * (1 - q)}), 0 0 0 ${1.25 * E}px rgba(255,255,255,${0.1 + 0.06 * (1 - q)})` }}>
          <div style={{ position: 'relative', zIndex: 2, width: SD, height: SD, margin: 'auto', borderRadius: 6.25 * E, overflow: 'hidden',
            filter: 'drop-shadow(1.9px 3.75px 3.75px rgba(0,0,0,0.25)) drop-shadow(0 1.9px 3.75px rgba(0,0,0,0.25))' }}>
            <div style={{ position: 'absolute', inset: 0 }}><Face face={a.face} size={SD} /></div>
            <div style={{ position: 'absolute', inset: 0, borderRadius: 'inherit', transform: `translateX(${100 * (1 - p)}%)` }}><Face face={b.face} size={SD} /></div>
          </div>
        </div>
        <div style={{ position: 'absolute', inset: 0, borderRadius: 6.25 * E, zIndex: 1, boxShadow: '0 1.5px 5.6px rgba(0,0,0,0.25) inset, 0 1.5px 5.6px rgba(0,0,0,0.25) inset', pointerEvents: 'none' }} />
      </div>
    </div>
  );
};

// ---------- reusable layer parts (px inside SWITCH_TRACK; the knob covers the left third in A and the right third in B) ----------
/** Embossed matte clouds along the bottom (the original cloud recipe, matte colours). */
export const SwitchClouds: React.FC<{ color?: string; back?: string }> = ({ color = '#f6f7f9', back = '#c9ced6' }) => (
  <div style={{ position: 'absolute', width: 1.25 * E, height: 1.25 * E, left: 0.312 * E, bottom: -0.625 * E, borderRadius: 6.25 * E, background: color,
    boxShadow: [[0.937, 0.312, color], [-0.312, -0.312, back], [1.437, 0.375, color], [0.5, -0.125, back], [2.187, 0, color], [1.25, -0.062, back], [2.937, 0.312, color], [2, -0.312, back], [3.625, -0.062, color], [2.625, 0, back], [4.5, -0.312, color], [3.375, -0.437, back]]
      .map(([x, y, c]) => `${(x as number) * E}px ${(y as number) * E}px ${c}`).concat([`${4.625 * E}px ${-1.75 * E}px 0 ${0.437 * E}px ${color}`, `${4 * E}px ${-0.625 * E}px ${back}`, `${4.125 * E}px ${-2.125 * E}px 0 ${0.437 * E}px ${back}`]).join(', ') }} />
);
/** The original star field (left side of the track). */
export const SwitchStars: React.FC<{ color?: string }> = ({ color = '#ffffff' }) => (
  <div style={{ position: 'absolute', left: 0.312 * E, top: '50%', transform: 'translateY(-50%)', width: 2.75 * E, color }}>
    <svg viewBox="0 0 144 55" width={2.75 * E} fill="none"><path fillRule="evenodd" clipRule="evenodd" d={STARS} fill="currentColor" /></svg>
  </div>
);
/** Small engraved icons placed in the free part of the track. side='right' for state A (knob on the left), 'left' for state B. */
export const SwitchIcons: React.FC<{ icons: string[]; side: 'left' | 'right'; color?: string; tone?: 'light' | 'dark' }> = ({ icons, side, color, tone = 'light' }) => (
  <div style={{ position: 'absolute', top: 0, bottom: 0, [side === 'right' ? 'right' : 'left']: 0.45 * E, display: 'flex', alignItems: 'center', gap: 0.18 * E }}>
    {icons.map((n, i) => <Glyph key={i} name={n} size={0.62 * E} color={color} tone={tone} stroke={2.4} />)}
  </div>
);
/** A short letterpressed word in the free part of the track. */
export const SwitchLabel: React.FC<{ text: string; side: 'left' | 'right'; color?: string }> = ({ text, side, color = '#4d4d4d' }) => (
  <div style={{ position: 'absolute', top: 0, bottom: 0, [side === 'right' ? 'right' : 'left']: 0.42 * E, display: 'flex', alignItems: 'center', fontFamily: FONT, fontWeight: 800,
    fontSize: 0.5 * E, letterSpacing: '0.06em', color, textShadow: '0 1px 0 rgba(255,255,255,0.35)' }}>{text}</div>
);

/** Preset: the original day/night story (sun + clouds -> moon + stars). */
const MOON = (
  <div style={{ width: '100%', height: '100%', borderRadius: '50%', background: '#C4C9D1', position: 'relative', boxShadow: '1.9px 1.9px 1.9px 0 rgba(254,255,239,0.61) inset, 0 -1.9px 1.9px 0 #969696 inset' }}>
    {[[0.75, 0.312, 0.75], [0.937, 1.375, 0.375], [0.312, 0.812, 0.25]].map(([t, l, d], i) => (
      <div key={i} style={{ position: 'absolute', top: t * E, left: l * E, width: d * E, height: d * E, borderRadius: 6.25 * E, background: '#959DB1', boxShadow: '0 0.9px 1.9px rgba(0,0,0,0.25) inset' }} />
    ))}
  </div>
);
export const MatteDayNight: React.FC<{ scale?: number; toggleAt?: number; offAt?: number; sunColor?: string; style?: React.CSSProperties }> = ({ scale = 2, toggleAt, offAt, sunColor = '#E2AE3C', style }) => (
  <MatteStateSwitch scale={scale} toggleAt={toggleAt} offAt={offAt} style={style}
    a={{ face: { color: sunColor }, track: '#dfe2e6', layer: <SwitchClouds /> }}
    b={{ face: MOON, track: '#1b1c1c', layer: <SwitchStars /> }} />
);
