/*
 * Matte surfaces for the "matte + glass" look, derived from two Uiverse.io elements:
 *  - MatteBlack: hardware-panel recipe from https://uiverse.io/elijahgummer/light-jellyfish-4
 *    MIT License, Copyright (c) elijahgummer (Elijah W Gummer)
 *  - SoftPlate: soft-touch neumorphic recipe from https://uiverse.io/adamgiebl/good-mouse-67
 *    MIT License, Copyright (c) adamgiebl (Adam Giebl)
 * Both add a very faint grain so the finish reads as matte rather than flat colour.
 */
import React from 'react';
import { interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { SPRING_GLASS } from '../theme';
import { ToneContext } from '../matte/tone';

const useEnter = (enterAt: number) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const o = interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return { s, o };
};
const grain = (op: number): React.CSSProperties => ({ position: 'absolute', inset: 0, borderRadius: 'inherit', backgroundImage: `url(${staticFile('grain.png')})`, backgroundSize: '512px 512px', opacity: op, mixBlendMode: 'overlay', pointerEvents: 'none' });

export const MatteBlack: React.FC<{ children?: React.ReactNode; style?: React.CSSProperties; enterAt?: number; radius?: number }> = ({ children, style, enterAt = 0, radius = 32 }) => {
  const { s, o } = useEnter(enterAt);
  return (
    <div style={{ position: 'absolute', borderRadius: radius, overflow: 'hidden', background: 'linear-gradient(180deg, #1d1e1f 0%, #121313 100%)',
      boxShadow: 'inset 0 1px 0 0 rgba(255,255,255,0.12), inset 0 0 0 1px rgba(255,255,255,0.04), 0 1px 0 0 rgba(255,255,255,0.1), 0 30px 80px rgba(0,0,0,0.35)',
      opacity: o, transform: `translateY(${(1 - s) * 44}px) scale(${0.96 + 0.04 * s})`, ...style }}>
      <ToneContext.Provider value="dark">{children}</ToneContext.Provider>
      <div style={grain(0.08)} />
    </div>
  );
};

export const SoftPlate: React.FC<{ children?: React.ReactNode; style?: React.CSSProperties; enterAt?: number; radius?: number }> = ({ children, style, enterAt = 0, radius = 40 }) => {
  const { s, o } = useEnter(enterAt);
  return (
    <div style={{ position: 'absolute', borderRadius: radius, overflow: 'hidden', backgroundColor: '#e0e0e0', border: '2px solid rgb(206, 206, 206)', boxSizing: 'border-box',
      boxShadow: 'inset 8px 8px 20px #bcbcbc, inset -8px -8px 20px #ffffff, 0 30px 80px rgba(0,0,0,0.35)', color: '#4d4d4d',
      opacity: o, transform: `translateY(${(1 - s) * 44}px) scale(${0.96 + 0.04 * s})`, ...style }}>
      <ToneContext.Provider value="light">{children}</ToneContext.Provider>
      <div style={grain(0.05)} />
    </div>
  );
};
