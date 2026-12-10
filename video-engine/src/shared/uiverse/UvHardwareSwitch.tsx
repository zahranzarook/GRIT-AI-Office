/*
 * From Uiverse.io by elijahgummer - https://uiverse.io/elijahgummer/light-jellyfish-4
 * MIT License, Copyright (c) elijahgummer (Elijah W Gummer)
 *
 * Adapted to React/Remotion: dimensions (210x50, 3px padding, 6px radius), inset shadows, the LED dot
 * (red -> green) and the three-line grip are unchanged. The :checked slide (left: 0 -> 50%) and the
 * .5s ease-in-out transition are driven by the frame clock. Inline styles, so nothing can collide.
 * Optional: finish="matte" re-finishes it in the light matte material (same geometry and motion);
 * ledOff / ledOn recolour the LED (defaults = the original red -> green).
 */
import React from 'react';
import { Easing, interpolate, interpolateColors, useCurrentFrame } from 'remotion';

const easeInOut = Easing.bezier(0.42, 0, 0.58, 1); // CSS "ease-in-out"

export const UvHardwareSwitch: React.FC<{
  scale?: number; toggleAt?: number; offAt?: number; dur?: number; style?: React.CSSProperties;
  finish?: 'black' | 'matte'; ledOff?: string; ledOn?: string;
}> = ({ scale = 1, toggleAt = 9999, offAt, dur = 15, style, finish = 'black', ledOff = 'rgb(165, 15, 15)', ledOn = 'rgb(15, 165, 70)' }) => {
  const f = useCurrentFrame();
  const up = interpolate(f, [toggleAt, toggleAt + dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeInOut });
  const down = offAt === undefined ? 0 : interpolate(f, [offAt, offAt + dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeInOut });
  const p = up - down; // 0 = off (red LED), 1 = on (green LED)
  const led = interpolateColors(p, [0, 1], [ledOff, ledOn]);
  const m = finish === 'matte';
  const groove = m ? '#c3c5ca' : '#0d0d0d';
  const line: React.CSSProperties = { position: 'absolute', width: '100%', height: '100%', borderRadius: 2, background: groove, boxShadow: '0 1px 0 0 rgba(255,255,255,0.3)' };
  return (
    <div style={{ width: 210 * scale, height: 50 * scale, ...style }}>
      <div style={{ position: 'relative', width: 210, height: 50, transform: `scale(${scale})`, transformOrigin: '0 0', boxSizing: 'border-box', padding: 3,
        background: m ? '#d6d7da' : '#0d0d0d', borderRadius: 6, boxShadow: m ? 'inset 2px 2px 5px #b4b5ba, inset -2px -2px 5px #ffffff' : 'inset 0 1px 1px 1px rgba(0, 0, 0, 0.5), 0 1px 0 0 rgba(255, 255, 255, 0.1)' }}>
        <div style={{ position: 'relative', display: 'block', left: `${50 * p}%`, width: '50%', height: '100%', background: m ? '#e4e4e6' : '#1b1c1c', borderRadius: 3, boxShadow: m ? '2px 2px 5px #b0b0b6, -1px -1px 3px #ffffff, inset 0 1px 0 0 rgba(255,255,255,0.9)' : 'inset 0 1px 0 0 rgba(255, 255, 255, 0.1)' }}>
          {/* LED */}
          <div style={{ position: 'absolute', left: 10, top: '50%', marginTop: -2.5, width: 5, height: 5, background: '#fff', borderRadius: '50%',
            boxShadow: `0 0 5px 2px ${led}, 0 0 3px 1px ${led}` }} />
          {/* grip */}
          <div style={{ position: 'absolute', top: '50%', left: '50%', width: 3, height: 24, marginTop: -12, marginLeft: -1.5, borderRadius: 2, background: groove, boxShadow: '0 1px 0 0 rgba(255, 255, 255, 0.3)' }}>
            <div style={{ ...line, left: -7 }} />
            <div style={{ ...line, left: 7 }} />
          </div>
        </div>
      </div>
    </div>
  );
};
