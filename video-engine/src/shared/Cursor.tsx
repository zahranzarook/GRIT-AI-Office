import React from 'react';
import { interpolate, useCurrentFrame } from 'remotion';
import { EASE } from './theme';

export type Wp = { x: number; y: number; f: number };
// macOS-style pointer on eased curved paths. Click = scale 0.9 + soft ripple on the click frame.
export const Cursor: React.FC<{ path: Wp[]; clicks?: number[] }> = ({ path, clicks = [] }) => {
  const f = useCurrentFrame();
  let x = path[0].x, y = path[0].y;
  for (let i = 0; i < path.length - 1; i++) {
    const a = path[i], b = path[i + 1];
    if (f >= a.f && f <= b.f) {
      const t = interpolate(f, [a.f, b.f], [0, 1], { easing: EASE });
      const dx = b.x - a.x, dy = b.y - a.y, len = Math.hypot(dx, dy) || 1;
      const arc = Math.sin(Math.PI * t) * Math.min(60, len * 0.18);
      x = a.x + dx * t + (-dy / len) * arc; y = a.y + dy * t + (dx / len) * arc;
    } else if (f > b.f) { x = b.x; y = b.y; }
  }
  const c = clicks.find((k) => f >= k - 2 && f <= k + 14);
  const press = c !== undefined ? interpolate(f, [c - 2, c, c + 6], [1, 0.9, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : 1;
  const rp = c !== undefined ? interpolate(f, [c, c + 14], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }) : -1;
  const first = path[0].f, appear = interpolate(f, [first - 8, first], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <div style={{ position: 'absolute', left: x, top: y, width: 0, height: 0, opacity: appear, zIndex: 50 }}>
      {rp >= 0 && rp <= 1 && <div style={{ position: 'absolute', left: -40, top: -40, width: 80, height: 80, borderRadius: '50%', border: '3px solid rgba(255,255,255,0.7)', opacity: 1 - rp, transform: `scale(${0.3 + rp * 1.1})` }} />}
      <svg width="46" height="58" viewBox="0 0 30 38" style={{ transform: `scale(${press})`, transformOrigin: '4px 3px', filter: 'drop-shadow(0 6px 10px rgba(0,0,0,0.45))' }}>
        <path d="M4 2 L4 29 L10.5 23 L15 33.5 L20 31.3 L15.6 21 L24 21 Z" fill="#fff" stroke="#0A0F1E" strokeWidth="2" strokeLinejoin="round" />
      </svg>
    </div>
  );
};
