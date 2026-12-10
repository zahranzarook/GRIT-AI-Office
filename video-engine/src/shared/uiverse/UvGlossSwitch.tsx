/*
 * From Uiverse.io by Shoh2008 - https://uiverse.io/Shoh2008/cowardly-catfish-27
 * MIT License, Copyright (c) Shoh2008 (c0der)
 *
 * Adapted to React/Remotion: the original CSS (gradients, shadows, 25px pill, 75x25 track, 50px thumb)
 * is kept as-is; the checkbox :checked state and the .25s transition are driven by the frame clock.
 * Styles are inline, so no class names can collide with the rest of the project.
 * Optional offColor / onColor recolour the strip to fit a video's palette (defaults = the original red / blue).
 */
import React from 'react';
import { Easing, interpolate, useCurrentFrame } from 'remotion';

const ease = Easing.bezier(0.25, 0.1, 0.25, 1); // CSS "ease"

export const UvGlossSwitch: React.FC<{
  scale?: number; toggleAt?: number; offAt?: number; dur?: number; style?: React.CSSProperties; offColor?: string; onColor?: string;
}> = ({ scale = 1, toggleAt = 9999, offAt, dur = 8, style, offColor = '#f66', onColor = '#6cf' }) => {
  const f = useCurrentFrame();
  const up = interpolate(f, [toggleAt, toggleAt + dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
  const down = offAt === undefined ? 0 : interpolate(f, [offAt, offAt + dur], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
  const p = up - down; // 0 = unchecked, 1 = checked
  return (
    <div style={{ width: 75 * scale, height: 25 * scale, ...style }}>
      <div style={{ width: 75, height: 25, transform: `scale(${scale})`, transformOrigin: '0 0', boxSizing: 'border-box',
        backgroundImage: `linear-gradient(hsla(0,0%,0%,.1), hsla(0,0%,100%,.1)), linear-gradient(to right, ${offColor} 50%, ${onColor} 50%)`,
        backgroundSize: '100% 100%, 200% 100%',
        backgroundPosition: `0 0, ${15 + 20 * p}px 0`,
        borderRadius: 25,
        boxShadow: 'inset 0 1px 4px hsla(0,0%,0%,.5), inset 0 0 10px hsla(0,0%,0%,.5), 0 0 0 1px hsla(0,0%,0%,.1), 0 -1px 2px 2px hsla(0,0%,0%,.25), 0 2px 2px 2px hsla(0,0%,100%,.75)',
        paddingLeft: 25 * p, paddingRight: 25 * (1 - p) }}>
        <div style={{ display: 'block', height: 25, width: 50, borderRadius: 25, backgroundColor: '#eee',
          backgroundImage: 'linear-gradient(hsla(0,0%,100%,.1), hsla(0,0%,0%,.1))',
          boxShadow: 'inset 0 1px 1px 1px hsla(0,0%,100%,1), inset 0 -1px 1px 1px hsla(0,0%,0%,.25), 0 1px 3px 1px hsla(0,0%,0%,.5), 0 0 2px hsla(0,0%,0%,.25)' }} />
      </div>
    </div>
  );
};
