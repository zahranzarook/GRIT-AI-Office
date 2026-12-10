/*
 * From Uiverse.io by adamgiebl - https://uiverse.io/adamgiebl/good-mouse-67
 * MIT License, Copyright (c) adamgiebl (Adam Giebl)
 *
 * Adapted to React/Remotion: colours, 50px radius, 18px text, 15px 40px padding, 2px border and the two
 * inset shadows are unchanged. The :hover / :focus shadow set (smaller inset + outer light/dark shadows)
 * is used as the "pressed" state, eased over the original .2s ease-in-out. Inline styles, no class names.
 */
import React from 'react';
import { Easing, interpolate, useCurrentFrame } from 'remotion';
import { FONT } from '../theme';

const easeInOut = Easing.bezier(0.42, 0, 0.58, 1);

export const UvNeuButton: React.FC<{
  label: string; scale?: number; width?: number; pressAt?: number; hold?: number; style?: React.CSSProperties;
}> = ({ label, scale = 1, width, pressAt = 9999, hold = 14, style }) => {
  const f = useCurrentFrame();
  const inn = interpolate(f, [pressAt, pressAt + 6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeInOut });
  const out = interpolate(f, [pressAt + hold, pressAt + hold + 6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: easeInOut });
  const h = inn - out; // 0 = rest, 1 = hover/focus look
  const off = 4 - 2 * h, blur = 10 - 5 * h;
  const shadow = `inset ${off}px ${off}px ${blur}px #bcbcbc, inset -${off}px -${off}px ${blur}px #ffffff, ${2 * h}px ${2 * h}px ${5 * h}px rgba(188,188,188,${h}), -${2 * h}px -${2 * h}px ${5 * h}px rgba(255,255,255,${h})`;
  const w = width ?? 190, hh = 58;
  return (
    <div style={{ width: w * scale, height: hh * scale, ...style }}>
      <div style={{ width: w, height: hh, transform: `scale(${scale})`, transformOrigin: '0 0', boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center',
        backgroundColor: '#e0e0e0', borderRadius: 50, boxShadow: shadow, color: '#4d4d4d', fontSize: 18, fontFamily: FONT, fontWeight: 500, border: '2px solid rgb(206, 206, 206)', whiteSpace: 'nowrap' }}>
        {label}
      </div>
    </div>
  );
};
