// The brand's logo card that closes every video (the gold looks close on their own gold emblem instead).
// A clean 2.2-second card in the video's own colours: the logo on a soft plate, the brand name and its link.
import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, interpolate, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { BRAND, BRAND_LOGO, BRAND_URL } from './brand';

export const OUTRO_FRAMES = 66;

export const LogoOutro: React.FC<{ bg?: string; ink?: string; accent?: string; font?: string }> = ({ bg, ink, accent, font }) => {
  const f = useCurrentFrame();
  const { width, height, fps } = useVideoConfig();
  const u = Math.min(width, height) / 1080;  // 1 = a 1080-wide vertical frame
  const pop = spring({ frame: f - 2, fps, config: { damping: 14, mass: 0.7 } });
  const txt = spring({ frame: f - 10, fps, config: { damping: 18 } });
  const fadeIn = interpolate(f, [0, 8], [0, 1], { extrapolateRight: 'clamp' });
  const out = interpolate(f, [OUTRO_FRAMES - 8, OUTRO_FRAMES], [1, 0.0], { extrapolateLeft: 'clamp', easing: Easing.in(Easing.quad) });
  const B = bg || '#0F1110', I = ink || '#F2F4F1', A = accent || '#83A94B';
  const size = 360 * u;
  return (
    <AbsoluteFill style={{ background: B, opacity: fadeIn, alignItems: 'center', justifyContent: 'center', fontFamily: font || 'Inter, system-ui, sans-serif' }}>
      <AbsoluteFill style={{ background: `radial-gradient(60% 45% at 50% 45%, ${A}33 0%, transparent 70%)`, opacity: pop }} />
      <div style={{ opacity: out, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 34 * u,
        transform: `scale(${0.86 + 0.14 * pop})`, filter: `blur(${(1 - pop) * 10}px)` }}>
        {BRAND_LOGO ? (
          <div style={{ width: size, height: size, borderRadius: 64 * u, background: '#FFFFFF', display: 'flex', alignItems: 'center', justifyContent: 'center',
            boxShadow: `0 ${30 * u}px ${80 * u}px rgba(0,0,0,.35), 0 0 0 ${2 * u}px ${A}55` }}>
            <Img src={staticFile(BRAND_LOGO)} style={{ maxWidth: size * 0.78, maxHeight: size * 0.78, objectFit: 'contain' }} />
          </div>
        ) : null}
        {BRAND ? <div style={{ color: I, fontSize: 64 * u, fontWeight: 800, letterSpacing: -1 * u, textAlign: 'center', maxWidth: width * 0.84,
          opacity: txt, transform: `translateY(${(1 - txt) * 30 * u}px)` }}>{BRAND}</div> : null}
        {BRAND_URL ? <div style={{ color: I, fontSize: 34 * u, fontWeight: 600, opacity: 0.7 * txt, letterSpacing: 1 * u, borderBottom: `${4 * u}px solid ${A}`, paddingBottom: 6 * u }}>{BRAND_URL.replace(/^https?:\/\//, '').replace(/\/$/, '')}</div> : null}
      </div>
      <Sequence from={2} durationInFrames={30} layout="none"><Audio src={staticFile('sfx/whoosh.wav')} volume={0.25} /></Sequence>
      <Sequence from={8} durationInFrames={20} layout="none"><Audio src={staticFile('sfx/pop.wav')} volume={0.18} /></Sequence>
    </AbsoluteFill>
  );
};
