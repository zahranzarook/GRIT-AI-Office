/*
 * From Uiverse.io by Praashoo7 - https://uiverse.io/Praashoo7/old-dingo-81
 * MIT License, Copyright (c) Praashoo7 (Prashant)
 *
 * Adapted to React/Remotion and re-finished in the Matte Tactile material. Kept from the original idea:
 * a front card (icon, big value, small caption top-right) with a second card tucked behind it that
 * grows downward (.4 s ease-in-out) to reveal a row of stats (icon + label + value, two rows) and a
 * full-width status strip along the bottom edge; the front card changes tint when it opens.
 * Changed: whitesmoke/yellow/limegreen -> a raised matte plate over a pressed-in well, engraved icons,
 * the open tint becomes an accent LED, the status strip uses the accent. Hover is driven by the frame
 * clock (openAt / closeAt), and all content is passed in, so it works for any topic.
 */
import React from 'react';
import { Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { useAccent } from '../Accent';
import { M } from '../matte/tokens';
import { FONT, SPRING_GLASS } from '../theme';
import { Glyph, IconTile } from '../matte/Icons';

const ease = Easing.bezier(0.42, 0, 0.58, 1); // .4s ease-in-out
const lp = '0 1px 0 rgba(255,255,255,0.95), 0 -1px 0 rgba(0,0,0,0.12)';

export type ExpandStat = { icon: string; label: string; value: string };

export const MatteExpandCard: React.FC<{
  x: number; y: number; w?: number; icon: string; value: string; caption?: string; sub?: string;
  stats?: ExpandStat[]; status?: string; enterAt?: number; openAt?: number; closeAt?: number;
}> = ({ x, y, w = 760, icon, value, caption, sub, stats = [], status, enterAt = 0, openAt = 9999, closeAt = 99999 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const { accent } = useAccent();
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const o = interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const p = interpolate(f, [openAt, openAt + 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease })
    - interpolate(f, [closeAt, closeAt + 12], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
  const headH = 260, rowH = 130, rows = Math.ceil(stats.length / 2), stripH = status ? 84 : 0;
  const openH = headH + 30 + rows * rowH + stripH;
  const backH = headH - 20 + (openH - headH + 20) * p;
  return (
    <div style={{ position: 'absolute', left: x, top: y, width: w, height: openH, opacity: o, transform: `translateY(${(1 - s) * 44}px) scale(${0.96 + 0.04 * s})` }}>
      {/* back card: a well that grows down from behind the front card */}
      <div style={{ position: 'absolute', left: 20, top: 20, width: w - 40, height: backH, borderRadius: 44, borderBottomLeftRadius: 44 - 20 * p, borderBottomRightRadius: 44 - 20 * p,
        overflow: 'hidden', background: M.bg, border: `2px solid ${M.rim}`, boxSizing: 'border-box', boxShadow: 'inset 8px 8px 20px #bcbcbc, inset -8px -8px 20px #ffffff' }}>
        {stats.map((st, i) => {
          const r = Math.floor(i / 2), c = i % 2;
          const at = openAt + 8 + i * 4;
          const k = interpolate(f, [at, at + 10], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease }) * (p > 0.05 ? 1 : 0);
          return (
            <div key={i} style={{ position: 'absolute', left: 30 + c * ((w - 100) / 2), top: headH + 10 + r * rowH, width: (w - 140) / 2, height: rowH - 20, display: 'flex', alignItems: 'center', gap: 18,
              opacity: k, transform: `translateY(${(1 - k) * 16}px)` }}>
              <IconTile name={st.icon} size={84} shape="round" />
              <div style={{ fontFamily: FONT, lineHeight: 1.1, whiteSpace: 'nowrap' }}>
                <div style={{ fontSize: 32, fontWeight: 500, color: M.sub, textShadow: lp }}>{st.label}</div>
                <div style={{ fontSize: 40, fontWeight: 700, color: M.ink, textShadow: lp }}>{st.value}</div>
              </div>
            </div>
          );
        })}
        {status && (
          <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: stripH, background: accent, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 14,
            opacity: interpolate(p, [0.6, 1], [0, 1], { extrapolateLeft: 'clamp' }), boxShadow: 'inset 0 2px 4px rgba(0,0,0,0.18), inset 0 -2px 3px rgba(255,255,255,0.25)' }}>
            <Glyph name="check" size={40} color="#ffffff" />
            <div style={{ fontFamily: FONT, fontSize: 40, fontWeight: 700, color: '#ffffff', textShadow: '0 -1px 0 rgba(0,0,0,0.2)' }}>{status}</div>
          </div>
        )}
      </div>
      {/* front card: raised plate */}
      <div style={{ position: 'absolute', left: 0, top: 0, width: w, height: headH, borderRadius: 50, background: M.bg, border: `2px solid ${M.rim}`, boxSizing: 'border-box',
        boxShadow: `18px 18px 40px #b0b0b6, -18px -18px 40px #ffffff, inset 1px 1px 2px rgba(255,255,255,0.9)` }}>
        <div style={{ position: 'absolute', left: 36, top: 52 }}><IconTile name={icon} size={150} accent pressAt={openAt} hold={9999} held /></div>
        <div style={{ position: 'absolute', left: 220, top: 64, fontFamily: FONT, fontSize: 112, fontWeight: 700, letterSpacing: '-0.03em', color: M.ink, textShadow: lp, lineHeight: 1, whiteSpace: 'nowrap' }}>{value}</div>
        {sub && <div style={{ position: 'absolute', left: 224, top: 184, fontFamily: FONT, fontSize: 34, fontWeight: 500, color: M.sub, textShadow: lp, whiteSpace: 'nowrap' }}>{sub}</div>}
        {caption && <div style={{ position: 'absolute', right: 40, top: 34, fontFamily: FONT, fontSize: 32, fontWeight: 600, color: M.sub, textShadow: lp, whiteSpace: 'nowrap' }}>{caption}</div>}
        <div style={{ position: 'absolute', right: 40, bottom: 40, width: 16, height: 16, borderRadius: 8, background: accent, opacity: p, boxShadow: `0 0 6px 2px ${accent}66` }} />
      </div>
    </div>
  );
};
