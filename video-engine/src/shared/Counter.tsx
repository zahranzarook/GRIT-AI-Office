import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { EASE, FONT } from './theme';
import { useTone, TONE, letterpress } from './matte/tone';

// Count up over 18-30 frames in tabular figures. Letterpressed; ink follows the surface tone unless `color` is given.
export const Counter: React.FC<{
  from?: number; to: number; start?: number; dur?: number; decimals?: number; prefix?: string; suffix?: string; format?: (v: number) => string; size?: number; color?: string; style?: React.CSSProperties;
}> = ({ from = 0, to, start = 0, dur = 24, decimals = 0, prefix = '', suffix = '', format, size = 200, color, style }) => {
  const f = useCurrentFrame();
  const tone = useTone();
  const v = interpolate(f - start, [0, dur], [from, to], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE });
  const o = interpolate(f - start, [-2, 4], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <div style={{ fontFamily: FONT, fontSize: size, fontWeight: 700, letterSpacing: '-0.03em', fontVariantNumeric: 'tabular-nums', lineHeight: 1, color: color ?? TONE[tone].ink, textShadow: letterpress(tone), opacity: o, textAlign: 'center', whiteSpace: 'nowrap', ...style }}>
      {prefix}{format ? format(v) : v.toFixed(decimals)}{suffix}
    </div>
  );
};
