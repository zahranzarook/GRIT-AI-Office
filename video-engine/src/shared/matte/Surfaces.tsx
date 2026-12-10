/*
 * Matte Tactile surfaces. Recipes adapted from Uiverse.io (MIT):
 *  - https://uiverse.io/adamgiebl/good-mouse-67 by adamgiebl (Adam Giebl): soft #e0e0e0 body, paired inset shadows, 2px rim
 *  - https://uiverse.io/elijahgummer/light-jellyfish-4 by elijahgummer (Elijah W Gummer): matte black plate, 1px light edge, LED dot
 */
import React from 'react';
import { interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT, SPRING_GLASS } from '../theme';
import { useAccent } from '../Accent';
import { M, RAISED, WELL, PILL_WELL } from './tokens';
import { MatteBlack } from '../uiverse/Matte';
import { ToneContext, useTone, letterpress } from './tone';

const useEnter = (enterAt: number) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const o = interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return { s, o };
};
const grain = (op: number): React.CSSProperties => ({ position: 'absolute', inset: 0, borderRadius: 'inherit', backgroundImage: `url(${staticFile('grain.png')})`, backgroundSize: '512px 512px', opacity: op, mixBlendMode: 'multiply', pointerEvents: 'none' });

type P = { children?: React.ReactNode; style?: React.CSSProperties; enterAt?: number; radius?: number };
const base = (s: number, o: number, radius: number, shadow: string): React.CSSProperties => ({
  position: 'absolute', borderRadius: radius, overflow: 'hidden', backgroundColor: M.bg, border: `2px solid ${M.rim}`, boxSizing: 'border-box', boxShadow: shadow, color: M.inkSoft,
  opacity: o, transform: `translateY(${(1 - s) * 44}px) scale(${0.96 + 0.04 * s})`,
});

// Raised plate: stands off the canvas (paired outer shadows).
export const Plate: React.FC<P> = ({ children, style, enterAt = 0, radius = 40 }) => {
  const { s, o } = useEnter(enterAt);
  return <div style={{ ...base(s, o, radius, RAISED), ...style }}><ToneContext.Provider value="light">{children}</ToneContext.Provider><div style={grain(0.05)} /></div>;
};
// Well: pressed into the canvas (paired inset shadows, the neumorphic button's recipe).
export const Well: React.FC<P> = ({ children, style, enterAt = 0, radius = 40 }) => {
  const { s, o } = useEnter(enterAt);
  return <div style={{ ...base(s, o, radius, WELL), ...style }}><ToneContext.Provider value="light">{children}</ToneContext.Provider><div style={grain(0.05)} /></div>;
};

// Pill (chip / label / badge): small neumorphic well. accent => accent text + glowing LED dot. tone="dark" for use on black plates.
export const Pill: React.FC<{ children: React.ReactNode; enterAt?: number; accent?: boolean; tone?: 'light' | 'dark'; style?: React.CSSProperties }> = ({ children, enterAt = 0, accent, tone: toneProp, style }) => {
  const ctx = useTone(); const tone = toneProp ?? ctx;
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { accent: A } = useAccent();
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const o = interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const dark = tone === 'dark';
  return (
    <div style={{ display: 'inline-flex', alignItems: 'center', gap: 12, padding: '12px 28px', borderRadius: 50, fontFamily: FONT, fontSize: 34, fontWeight: 600, whiteSpace: 'nowrap', lineHeight: 1.2,
      backgroundColor: dark ? M.plate : M.bg, border: dark ? '1px solid rgba(255,255,255,0.10)' : `2px solid ${M.rim}`,
      boxShadow: dark ? 'inset 0 1px 0 0 rgba(255,255,255,0.20), 0 0 0 1px rgba(255,255,255,0.07), 0 1px 0 1px rgba(255,255,255,0.05), inset 0 2px 6px rgba(0,0,0,0.5)' : PILL_WELL,
      color: accent ? A : dark ? M.onDark : M.inkSoft, textShadow: letterpress(tone), opacity: o, transform: `translateY(${(1 - s) * 24}px) scale(${0.94 + 0.06 * s})`, ...style }}>
      {accent && <span style={{ width: 14, height: 14, borderRadius: 7, background: A, boxShadow: `0 0 6px 2px ${A}, 0 0 3px 1px ${A}`, display: 'inline-block' }} />}
      {children}
    </div>
  );
};

// Matte black software window (title bar + "Illustration" label). Use for any mocked app/terminal/chat.
export const MatteWindow: React.FC<{ title: string; x: number; y: number; w: number; h: number; enterAt?: number; children?: React.ReactNode }> = ({ title, x, y, w, h, enterAt = 0, children }) => (
  <MatteBlack enterAt={enterAt} style={{ left: x, top: y, width: w, height: h }}>
    <div style={{ height: 84, display: 'flex', alignItems: 'center', gap: 14, padding: '0 30px', borderBottom: '1px solid rgba(255,255,255,0.08)', fontFamily: FONT }}>
      {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <div key={c} style={{ width: 20, height: 20, borderRadius: 10, background: c, opacity: 0.85 }} />)}
      <div style={{ marginLeft: 18, color: M.onDarkSub, fontSize: 32, fontWeight: 500 }}>{title}</div>
    </div>
    <div style={{ position: 'absolute', top: 84, left: 0, right: 0, bottom: 0, fontFamily: FONT }}>{children}</div>
    <div style={{ position: 'absolute', right: 24, bottom: 22 }}><Pill tone="dark" style={{ fontSize: 32, padding: '6px 20px', color: M.onDarkSub, fontWeight: 500 }}>Illustration</Pill></div>
  </MatteBlack>
);
