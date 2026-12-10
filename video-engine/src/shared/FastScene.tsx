import React from 'react';
import { Sequence, interpolate, useCurrentFrame } from 'remotion';
import { EASE, SAFE, SAFE_H, SAFE_W } from './theme';
// Fast-cut scene: quick transitions (6 frames, iris 9) + camera push 1.00 -> 1.05.
// inFx:  'rise' (default: fade + 24 px rise) | 'slideLeft' (comes in from the right) | 'slideRight' | 'slideUp' (from below)
//        | 'zoomIn' (settles from 1.10 -> 1.00) | 'iris' (circular reveal from the centre, 9 frames) | 'none'
// outFx: 'fade' (default: fade + 3 % scale down) | 'slideLeft' (leaves to the left) | 'slideRight' | 'slideUp' | 'zoomOut' (shrinks to .92) | 'none'
// Pair a slide out with the same slide in on the next scene (e.g. outFx slideLeft -> inFx slideLeft) so the two scenes travel together.
export type InFx = 'rise' | 'slideLeft' | 'slideRight' | 'slideUp' | 'zoomIn' | 'iris' | 'none';
export type OutFx = 'fade' | 'slideLeft' | 'slideRight' | 'slideUp' | 'zoomOut' | 'none';
const Inner: React.FC<{ dur: number; inFx: InFx; outFx: OutFx; p0: number; p1: number; full?: boolean; children: React.ReactNode }> = ({ dur, inFx, outFx, p0, p1, full, children }) => {
  const f = useCurrentFrame();
  const push = interpolate(f, [0, dur], [p0, p1], { easing: EASE, extrapolateRight: 'clamp' });
  const inLen = inFx === 'iris' ? 9 : 6;
  const a = inFx === 'none' ? 1 : interpolate(f, [0, inLen], [0, 1], { extrapolateRight: 'clamp', easing: EASE });   // 0 -> 1 entering
  const b = outFx === 'none' ? 0 : interpolate(f, [dur - 6, dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE }); // 0 -> 1 leaving
  let tx = 0, ty = 0, sc = push, op = 1, clip: string | undefined;
  // entrance
  if (inFx === 'rise') { op *= a; ty += (1 - a) * 24; }
  if (inFx === 'slideLeft') tx += (1 - a) * 1080;
  if (inFx === 'slideRight') tx -= (1 - a) * 1080;
  if (inFx === 'slideUp') { ty += (1 - a) * 700; op *= 0.4 + 0.6 * a; }
  if (inFx === 'zoomIn') { sc *= 1 + 0.1 * (1 - a); op *= a; }
  if (inFx === 'iris' && a < 1) clip = `circle(${a * 85}% at 50% 45%)`;
  // exit
  if (outFx === 'fade') { op *= 1 - b; sc *= 1 - 0.03 * b; }
  if (outFx === 'slideLeft') tx -= b * 1080;
  if (outFx === 'slideRight') tx += b * 1080;
  if (outFx === 'slideUp') { ty -= b * 700; op *= 1 - 0.6 * b; }
  if (outFx === 'zoomOut') { sc *= 1 - 0.08 * b; op *= 1 - b; }
  return (
    <div style={{ position: 'absolute', left: full ? 0 : SAFE.left, top: full ? 0 : SAFE.top, width: full ? 1080 : SAFE_W, height: full ? 1920 : SAFE_H, opacity: op, clipPath: clip,
      transform: `translate(${tx}px, ${ty}px) scale(${sc})`, transformOrigin: '50% 50%' }}>
      {children}
    </div>
  );
};
export const FastScene: React.FC<{ from: number; dur: number; enter?: boolean; exit?: boolean; inFx?: InFx; outFx?: OutFx; p0?: number; p1?: number; full?: boolean; children: React.ReactNode }> = ({ from, dur, enter = true, exit = true, inFx = 'rise', outFx = 'fade', p0 = 1, p1 = 1.05, full = false, children }) => (
  <Sequence from={from} durationInFrames={dur} layout="none">
    <Inner dur={dur} inFx={enter ? inFx : 'none'} outFx={exit ? outFx : 'none'} p0={p0} p1={p1} full={full}>{children}</Inner>
  </Sequence>
);
