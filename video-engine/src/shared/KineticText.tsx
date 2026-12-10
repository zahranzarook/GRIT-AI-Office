import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT, SPRING_NOBOUNCE } from './theme';
import { useAccent } from './Accent';
import { useTone, TONE, letterpress } from './matte/tone';

// Words enter with spring(damping 200) over 15 frames, staggered 4 frames. Accent words take the accent colour and scale up to 1.12.
// Text is letterpressed (pressed into the matte surface) and its ink follows the surface tone (dark ink on light, light ink on black plates).
export const KineticText: React.FC<{
  lines: string[]; at?: number; size?: number; weight?: number; color?: string; accentWords?: string[]; align?: 'left' | 'center';
  tracking?: number; stagger?: number; style?: React.CSSProperties; lineHeight?: number;
}> = ({ lines, at = 0, size = 76, weight = 700, color, accentWords = [], align = 'center', tracking = -0.02, stagger = 4, style, lineHeight = 1.08 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { accent } = useAccent();
  const tone = useTone();
  const ink = color ?? TONE[tone].ink;
  let idx = 0;
  return (
    <div style={{ fontFamily: FONT, fontSize: size, fontWeight: weight, letterSpacing: `${tracking}em`, lineHeight, textAlign: align, color: ink, textShadow: letterpress(tone), ...style }}>
      {lines.map((line, li) => (
        <div key={li} style={{ display: 'flex', justifyContent: align === 'center' ? 'center' : 'flex-start', flexWrap: 'nowrap', whiteSpace: 'nowrap' }}>
          {line.split(' ').map((w, wi) => {
            const k = idx++;
            const st = at + k * stagger;
            const p = spring({ frame: f - st, fps, config: SPRING_NOBOUNCE, durationInFrames: 15 });
            const isA = accentWords.some((a) => w.replace(/[.,!?]/g, '').toLowerCase() === a.toLowerCase());
            const sc = isA ? 1 + 0.12 * interpolate(f - st, [10, 26], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : 1;
            return (
              <span key={wi} style={{ display: 'inline-block', marginRight: isA ? `${0.30 + w.length * 0.03}em` : '0.28em', marginLeft: isA ? `${0.04 + w.length * 0.02}em` : 0, opacity: p, transform: `translateY(${(1 - p) * 30}px) scale(${sc})`, color: isA ? accent : ink, transformOrigin: '50% 80%' }}>{w}</span>
            );
          })}
        </div>
      ))}
    </div>
  );
};
