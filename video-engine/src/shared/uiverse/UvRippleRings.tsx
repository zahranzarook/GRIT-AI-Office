/*
 * From Uiverse.io by Smit-Prajapati - https://uiverse.io/Smit-Prajapati/tricky-turtle-16
 * MIT License, Copyright (c) Smit-Prajapati (Smit Prajapati)
 *
 * Adapted to React/Remotion and re-finished in the Matte Tactile material. Kept from the original:
 * five concentric discs (inset 40 / 30 / 20 / 10 / 0 %), each swelling 1 -> 1.3 -> 1 over a 2 s
 * ease-in-out cycle, started 0.2 s apart from the centre outwards, the drop shadow deepening at the
 * top of the swell, a top rim that fades on the outer discs, and a centre mark that shifts colour
 * with the pulse. Changed: translucent grey + backdrop blur (glass) -> solid matte discs with paired
 * shadows; the centre logo is any engraved icon (or short text) and pulses ink -> accent.
 */
import React from 'react';
import { Easing, interpolate, interpolateColors, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { useAccent } from '../Accent';
import { M } from '../matte/tokens';
import { FONT, SPRING_GLASS } from '../theme';
import { Glyph } from '../matte/Icons';

const easeInOut = Easing.bezier(0.42, 0, 0.58, 1);
const swell = (phase: number) => (phase < 0.5 ? easeInOut(phase / 0.5) : 1 - easeInOut((phase - 0.5) / 0.5));

export const MatteRippleRings: React.FC<{
  size?: number; icon?: string; text?: string; enterAt?: number; startAt?: number; stopAt?: number; cycle?: number; amount?: number; style?: React.CSSProperties;
}> = ({ size = 520, icon = 'bell', text, enterAt = 0, startAt = 8, stopAt = 99999, cycle = 60, amount = 0.3, style }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const { accent } = useAccent();
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const o = interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const ph = (delay: number) => {
    if (f < startAt + delay) return 0;
    const t = Math.min(f, stopAt) - startAt - delay;
    return f >= stopAt ? 0 : swell(((t / cycle) % 1 + 1) % 1);
  };
  const insets = [40, 30, 20, 10, 0];
  const rims = [1, 0.8, 0.6, 0.4, 0.2];
  const centre = ph(0);
  const ink = interpolateColors(centre, [0, 1], [M.sub, accent]);
  return (
    <div style={{ position: 'relative', width: size, height: size, opacity: o, transform: `translateY(${(1 - s) * 40}px) scale(${0.94 + 0.06 * s})`, ...style }}>
      {insets.map((ins, k) => {
        const u = ph(k * 6);
        const d = size * (1 - ins / 50);
        return (
          <div key={k} style={{ position: 'absolute', left: (size - d) / 2, top: (size - d) / 2, width: d, height: d, borderRadius: '50%', zIndex: 99 - k,
            transform: `scale(${1 + amount * u})`, background: `linear-gradient(0deg, #d7d8dc 0%, #e8e9ec 100%)`,
            borderTop: `2px solid rgba(255,255,255,${rims[k]})`, boxSizing: 'border-box',
            boxShadow: `0 ${10 + 20 * u}px ${12 + 14 * u}px rgba(120,120,130,${0.28 + 0.1 * u}), -6px -6px 14px rgba(255,255,255,0.7)` }} />
        );
      })}
      <div style={{ position: 'absolute', inset: 0, zIndex: 120, display: 'flex', alignItems: 'center', justifyContent: 'center', pointerEvents: 'none' }}>
        {text
          ? <div style={{ fontFamily: FONT, fontSize: Math.max(36, size * 0.1), fontWeight: 800, color: ink, letterSpacing: '-0.02em', textShadow: '0 1px 0 rgba(255,255,255,0.9)' }}>{text}</div>
          : <Glyph name={icon} size={size * 0.16} color={ink} tone="light" />}
      </div>
    </div>
  );
};
