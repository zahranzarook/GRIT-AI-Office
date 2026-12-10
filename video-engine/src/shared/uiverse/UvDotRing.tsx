/*
 * From Uiverse.io by Nawsome - https://uiverse.io/Nawsome/breezy-ape-20
 * MIT License, Copyright (c) Nawsome
 *
 * Adapted to React/Remotion and re-finished in the Matte Tactile material. Kept from the original:
 * a tilted ring (rotateX 30deg, rotateZ 45deg) of 12 dots at radius 5em on a 14em disc, each dot a
 * well with a cap that pushes out (translate -71%) on a stem and settles back, 2 s cycle, dots
 * offset by 1/12 of the cycle (a travelling wave), and a centred label. Changed: dark CSS-variable colours ->
 * matte grey wells and caps, the cap turns the video's accent at the top of its push, and the ring
 * is a pressed-in well. The CSS animation is driven by the frame clock.
 */
import React from 'react';
import { Easing, interpolate, interpolateColors, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { useAccent } from '../Accent';
import { M } from '../matte/tokens';
import { FONT, SPRING_GLASS } from '../theme';

const easeIn = Easing.bezier(0.42, 0, 1, 1);
const easeOut = Easing.bezier(0, 0, 0.58, 1);

/** 0 -> 1 -> 0 push over the first half of the cycle (ease-in up to 25 %, ease-out back by 50 %), then rest. */
const pushAt = (phase: number) => {
  if (phase < 0.25) return easeIn(phase / 0.25);
  if (phase < 0.5) return 1 - easeOut((phase - 0.25) / 0.25);
  return 0;
};

export const MatteDotRing: React.FC<{
  size?: number; label?: string; enterAt?: number; startAt?: number; stopAt?: number; cycle?: number; dots?: number; style?: React.CSSProperties;
}> = ({ size = 440, label, enterAt = 0, startAt = 6, stopAt = 99999, cycle = 60, dots = 12, style }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const { accent } = useAccent();
  const em = size / 14;
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const o = interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const running = f >= startAt && f < stopAt;
  const t = Math.min(f, stopAt) - startAt;
  return (
    <div style={{ width: size, height: size, opacity: o, transform: `translateY(${(1 - s) * 40}px) scale(${0.94 + 0.06 * s})`, ...style }}>
      <div style={{ position: 'relative', width: size, height: size, borderRadius: '50%', transform: 'rotateX(30deg) rotateZ(45deg)',
        background: M.bg, boxShadow: `inset ${em * 0.9}px ${em * 0.9}px ${em * 1.6}px #bcbcbc, inset -${em * 0.9}px -${em * 0.9}px ${em * 1.6}px #ffffff` }}>
        {Array.from({ length: dots }).map((_, i) => {
          const phase = running || f >= stopAt ? (((t / cycle) + i / dots) % 1 + 1) % 1 : 0.9;
          const p = f >= startAt ? pushAt(phase) : 0;
          const ang = -i * (360 / dots);
          const d = 1.5 * em;
          return (
            <div key={i} style={{ position: 'absolute', left: size / 2 - d / 2, top: size / 2 - d / 2, width: d, height: d,
              transform: `rotate(${ang}deg) translateX(${5 * em}px) rotate(${-ang}deg)`, zIndex: i < 6 ? 6 - i : i - 5 }}>
              {/* well (the hole) */}
              <div style={{ position: 'absolute', inset: 0, borderRadius: '50%', background: '#d2d3d6', boxShadow: `inset ${em * 0.12}px ${em * 0.12}px ${em * 0.25}px #a9aab0, inset -${em * 0.08}px -${em * 0.08}px ${em * 0.2}px #ffffff` }} />
              {/* stem */}
              <div style={{ position: 'absolute', left: d / 2 - d * 0.32, top: d / 2, width: d * 0.64, height: Math.hypot(d * 0.71, d * 0.71) * p, borderRadius: d * 0.32,
                transformOrigin: '50% 0', transform: 'rotate(135deg)', background: interpolateColors(p, [0, 1], ['#c9cacd', accent]),
                boxShadow: `inset ${em * 0.08}px 0 ${em * 0.12}px rgba(255,255,255,0.45), inset -${em * 0.08}px 0 ${em * 0.12}px rgba(0,0,0,0.25)` }} />
              {/* cap */}
              <div style={{ position: 'absolute', inset: 0, borderRadius: '50%', transform: `translate(${-71 * p}%, ${-71 * p}%)`,
                background: interpolateColors(p, [0, 0.55, 1], [M.bg, '#e9ecf2', accent]),
                boxShadow: `${em * (0.1 + 0.25 * p)}px ${em * (0.1 + 0.25 * p)}px ${em * (0.2 + 0.4 * p)}px rgba(150,150,158,${0.6 + 0.3 * p}), -${em * 0.06}px -${em * 0.06}px ${em * 0.15}px #ffffff, inset 0 0 0 ${em * 0.04}px ${interpolateColors(p, [0, 1], ['rgba(0,0,0,0)', accent])}` }} />
            </div>
          );
        })}
        {label && (
          <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: 'rotateZ(-45deg)' }}>
            <div style={{ fontFamily: FONT, fontSize: Math.max(32, em * 0.75), fontWeight: 700, letterSpacing: '0.1em', textTransform: 'uppercase', color: M.inkSoft,
              textShadow: '0 1px 0 rgba(255,255,255,0.95), 0 -1px 0 rgba(0,0,0,0.13)', maxWidth: em * 6, textAlign: 'center', lineHeight: 1.1 }}>{label}</div>
          </div>
        )}
      </div>
    </div>
  );
};
