import React from 'react';
import { Sequence, interpolate, useCurrentFrame } from 'remotion';
import { EASE, SAFE, SAFE_H, SAFE_W } from './theme';

// A scene: slow camera push 1.00 -> 1.06 (pivot = centre of the safe zone), fade-in 8f, exit 10f (fade + 3% scale down).
const Inner: React.FC<{ dur: number; enter: boolean; exit: boolean; p0: number; p1: number; children: React.ReactNode }> = ({ dur, enter, exit, p0, p1, children }) => {
  const f = useCurrentFrame();
  const push = interpolate(f, [0, dur], [p0, p1], { easing: EASE, extrapolateRight: 'clamp' });
  const inO = enter ? interpolate(f, [0, 8], [0, 1], { extrapolateRight: 'clamp' }) : 1;
  const exT = exit ? interpolate(f, [dur - 10, dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : 0;
  return (
    <div style={{ position: 'absolute', left: SAFE.left, top: SAFE.top, width: SAFE_W, height: SAFE_H, opacity: inO * (1 - exT),
      transform: `scale(${push * (1 - 0.03 * exT)})`, transformOrigin: '50% 50%' }}>
      {children}
    </div>
  );
};
export const Scene: React.FC<{ from: number; dur: number; enter?: boolean; exit?: boolean; p0?: number; p1?: number; children: React.ReactNode }> = ({ from, dur, enter = true, exit = true, p0 = 1, p1 = 1.06, children }) => (
  <Sequence from={from} durationInFrames={dur} layout="none">
    <Inner dur={dur} enter={enter} exit={exit} p0={p0} p1={p1}>{children}</Inner>
  </Sequence>
);
