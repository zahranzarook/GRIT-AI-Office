import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { EASE } from '../theme';
import { M } from './tokens';

/**
 * Plate wipe: a raised matte plate sweeps across the whole frame (cover, then reveal). The scene underneath should switch at the
 * midpoint, i.e. start the next scene at `at + dur/2` and give both neighbouring scenes `exit={false}` / `enter={false}`.
 * dir 'left' sweeps right-to-left, 'right' left-to-right, 'up' bottom-to-top.
 */
export const PlateWipe: React.FC<{ at: number; dur?: number; dir?: 'left' | 'right' | 'up' }> = ({ at, dur = 18, dir = 'left' }) => {
  const f = useCurrentFrame();
  if (f < at - 1 || f > at + dur + 1) return null;
  const p = interpolate(f, [at, at + dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE });
  // enter: plate travels from off-screen to covering (p 0..0.5), then leaves on the far side (p 0.5..1)
  const travel = p < 0.5 ? (1 - p * 2) : -((p - 0.5) * 2);          // 1 -> 0 -> -1
  const sign = dir === 'right' ? -1 : 1;                              // 'left' starts on the right edge
  const transform = dir === 'up' ? `translateY(${travel * 112}%)` : `translateX(${sign * travel * 112}%)`;
  return (
    <div style={{ position: 'absolute', inset: 0, transform, backgroundColor: M.bg, backgroundImage: 'linear-gradient(150deg, #eceef0, #d3d4d8)',
      boxShadow: dir === 'up' ? '0 -30px 80px rgba(0,0,0,0.25), 0 30px 80px rgba(0,0,0,0.25)' : '-30px 0 80px rgba(0,0,0,0.25), 30px 0 80px rgba(0,0,0,0.25)', zIndex: 100 }} />
  );
};
