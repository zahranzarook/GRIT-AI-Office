import React from 'react';
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from 'remotion';
import { M } from './tokens';

// Matte canvas: #e0e0e0 with a soft top-left light and a faint bottom-right shade that drift 20-40px,
// so the surface is never static. A fine grain keeps it matte (and stops banding in the MP4).
/** `image` (optional): a user-supplied picture printed faintly into the canvas (desaturated, multiplied) so the whole video picks up its subject. */
export const MatteBackground: React.FC<{ period?: number; image?: string; imageOpacity?: number }> = ({ period = 190, image, imageOpacity = 0.12 }) => {
  const f = useCurrentFrame();
  const p = (f / period) * Math.PI * 2;
  const blob = (x: number, y: number, size: number, color: string, op: number) => ({
    position: 'absolute' as const, left: x - size / 2, top: y - size / 2, width: size, height: size, borderRadius: '50%',
    background: `radial-gradient(circle at center, ${color} 0%, ${color}00 68%)`, opacity: op,
  });
  return (
    <AbsoluteFill style={{ background: `linear-gradient(150deg, ${M.bgHi} 0%, ${M.bg} 52%, ${M.bgLo} 100%)` }}>
      {image && <Img src={staticFile(image)} style={{ position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(1) contrast(0.9) blur(2px)', mixBlendMode: 'multiply', opacity: imageOpacity }} />}
      <div style={blob(260 + Math.sin(p) * 30, 420 + Math.cos(p) * 30, 900, '#ffffff', 0.5)} />
      <div style={blob(860 + Math.sin(p + 2) * 30, 1180 + Math.cos(p + 1) * 30, 860, '#a9abb3', 0.35)} />
      <div style={blob(300 + Math.sin(p * 0.7 + 4) * 30, 1700 + Math.cos(p * 0.7 + 3) * 30, 760, '#ffffff', 0.35)} />
    </AbsoluteFill>
  );
};
export const MatteGrain: React.FC = () => (
  <AbsoluteFill style={{ backgroundImage: `url(${staticFile('grain.png')})`, backgroundSize: '512px 512px', opacity: 0.07, mixBlendMode: 'multiply', pointerEvents: 'none' }} />
);
