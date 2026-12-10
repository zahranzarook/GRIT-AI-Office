/*
 * From Uiverse.io by Pradeepsaranbishnoi - https://uiverse.io/Pradeepsaranbishnoi/hungry-bat-66
 * MIT License, Copyright (c) Pradeepsaranbishnoi (Pradeep Saran)
 *
 * Adapted to React/Remotion and re-finished in the Matte Tactile material. Kept from the original:
 * the 230 px rotary selector, six positions 60deg apart starting at -90deg (OFF, 1-5), three engraved
 * lines across the face, the stacked concentric knob (140 / 120 / 100 px), the indicator dot riding
 * on the knob, the soft light sector that follows the pointer, and the .5 s transition between
 * positions. Changed: the dark radial face becomes a pressed-in light well, the purple glow becomes a
 * faint accent-tinted sector (no glow), labels are letterpressed ink with the active one in the accent.
 * The radio-button state is driven by the frame clock (steps), so labels can be any short strings.
 */
import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { useAccent } from '../Accent';
import { M } from '../matte/tokens';
import { FONT, SPRING_GLASS } from '../theme';

const ease = Easing.bezier(0.25, 0.1, 0.25, 1); // CSS "ease" (.5s all)
const ANG = [-90, -30, 30, 90, 150, 210];

export const MatteDial: React.FC<{
  scale?: number; labels?: string[]; steps?: { at: number; to: number }[]; start?: number; enterAt?: number; style?: React.CSSProperties;
}> = ({ scale = 2.4, labels = ['OFF', '1', '2', '3', '4', '5'], steps = [], start = 0, enterAt = 0, style }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const { accent } = useAccent();
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const o = interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  // current angle: walk through the steps, 15 frames each
  let ang = ANG[start], idx = start;
  for (const st of steps) {
    if (f < st.at) break;
    const k = interpolate(f, [st.at, st.at + 15], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
    ang = ang + (ANG[st.to] - ang) * k; if (k > 0.5) idx = st.to;
  }
  const n = Math.min(labels.length, 6);
  return (
    <div style={{ width: 230 * scale, height: 230 * scale, opacity: o, transform: `translateY(${(1 - s) * 40}px) scale(${0.94 + 0.06 * s})`, ...style }}>
      <div style={{ position: 'relative', width: 230, height: 230, transform: `scale(${scale})`, transformOrigin: '0 0', borderRadius: '50%', userSelect: 'none',
        boxShadow: '6px 6px 16px #b0b0b6, -6px -6px 16px #ffffff', background: M.bg }}>
        {/* face: pressed-in well */}
        <div style={{ position: 'absolute', left: 5, top: 5, width: 220, height: 220, borderRadius: '50%', overflow: 'hidden', background: '#dcdddf',
          boxShadow: 'inset 4px 4px 10px #b6b7bc, inset -4px -4px 10px #ffffff' }}>
          {/* engraved lines */}
          {[0, 60, -60].map((a) => <div key={a} style={{ position: 'absolute', left: 0, top: 109, width: 220, height: 2, transform: `rotate(${a}deg)`, borderTop: '1px solid #bfc0c4', borderBottom: '1px solid #ffffff' }} />)}
          {/* light sector (accent tint, follows the pointer) */}
          <div style={{ position: 'absolute', left: 110, top: 60, width: 110, height: 100, transformOrigin: '0% 50%', transform: `rotate(${ang}deg)` }}>
            <div style={{ position: 'absolute', left: 15, top: 0, width: 100, height: 100, borderRadius: '50%', background: `radial-gradient(circle, ${accent}38 0%, ${accent}14 45%, ${accent}00 72%)` }} />
          </div>
          {/* labels */}
          {Array.from({ length: n }).map((_, i) => {
            const a = ANG[i] * Math.PI / 180, r = 90;
            const active = i === idx;
            return <div key={i} style={{ position: 'absolute', left: 110 + Math.cos(a) * r - 24, top: 110 + Math.sin(a) * r - 12, width: 48, height: 24, display: 'flex', alignItems: 'center', justifyContent: 'center',
              fontFamily: FONT, fontWeight: 700, fontSize: labels[i].length > 2 ? 13 : 15, color: active ? accent : M.sub, textShadow: '0 1px 0 rgba(255,255,255,0.9)', whiteSpace: 'nowrap' }}>{labels[i]}</div>;
          })}
        </div>
        {/* knob: three stacked discs (dene / denem / deneme) */}
        <div style={{ position: 'absolute', left: 45, top: 45, width: 140, height: 140, borderRadius: '50%', background: 'linear-gradient(#ececee, #d3d4d8)', boxShadow: 'inset 0 2px 2px rgba(255,255,255,.7), 4px 6px 14px rgba(150,150,158,.75), -3px -3px 8px #ffffff' }} />
        <div style={{ position: 'absolute', left: 55, top: 55, width: 120, height: 120, borderRadius: '50%', background: 'linear-gradient(#d3d4d8, #eceef0)' }} />
        <div style={{ position: 'absolute', left: 65, top: 65, width: 100, height: 100, borderRadius: '50%', background: 'linear-gradient(#f3f4f6, #c9cbd0)', boxShadow: 'inset 0 2px 3px rgba(255,255,255,.8), 0 6px 14px rgba(120,120,128,.55)' }} />
        {/* indicator dot on the knob */}
        <div style={{ position: 'absolute', left: 115, top: 109, width: 115, height: 12, transformOrigin: '0% 50%', transform: `rotate(${ang}deg)` }}>
          <div style={{ position: 'absolute', left: 30, top: 0, width: 12, height: 12, borderRadius: '50%', background: accent, boxShadow: 'inset 0 1px 2px rgba(0,0,0,0.35), 0 1px 0 rgba(255,255,255,0.8)' }} />
        </div>
      </div>
    </div>
  );
};
