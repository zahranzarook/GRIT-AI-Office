/*
 * Media in the Matte Tactile style. Anything the user uploads (photos, screenshots, logos, video clips) is put through the same treatment:
 *   1. a MATTE GRADE (slightly lowered saturation and contrast, lifted blacks, fine grain) so it sits in the material instead of fighting it,
 *   2. a BEZEL (matte black plate or raised light plate) with an engraved inner edge,
 *   3. slow push (Ken Burns), spring entrance and an optional source/credit pill.
 * Files live in public/media/ and are referenced as 'media/<file>'. Videos are muted (the voiceover is the audio).
 * Surfaces adapted from Uiverse.io recipes (see Surfaces.tsx for credits).
 */
import React from 'react';
import { Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { EASE, FONT } from '../theme';
import { MatteBlack } from '../uiverse/Matte';
import { Plate, Well, Pill } from './Surfaces';

export type Grade = 'matte' | 'mono' | 'natural';
const GRADE_FILTER: Record<Grade, string> = {
  matte: 'saturate(0.88) contrast(0.95) brightness(1.03)',   // default: calm, slightly lifted, never neon
  mono: 'grayscale(1) contrast(1.05) brightness(1.02)',      // printed-in-the-surface look (logos, archival shots)
  natural: 'none',                                           // use only when colour accuracy matters (product shots, brand colours)
};
const isVid = (src: string, kind?: string) => (kind ?? (/\.(mp4|mov|webm|m4v)$/i.test(src) ? 'video' : 'image')) === 'video';

/** The treated media element itself (no frame). Fills its parent. */
export const MatteMedia: React.FC<{ src: string; kind?: 'image' | 'video'; fit?: 'cover' | 'contain'; focus?: string; grade?: Grade; push?: [number, number]; sceneFrames?: number; startFrom?: number; playbackRate?: number; radius?: number }> = ({
  src, kind, fit = 'cover', focus = '50% 50%', grade = 'matte', push = [1, 1.06], sceneFrames = 150, startFrom = 0, playbackRate = 1, radius = 24 }) => {
  const f = useCurrentFrame();
  const scale = interpolate(f, [0, sceneFrames], push, { easing: EASE, extrapolateRight: 'clamp' });
  const media: React.CSSProperties = { width: '100%', height: '100%', objectFit: fit, objectPosition: focus, transform: `scale(${scale})`, transformOrigin: focus, filter: GRADE_FILTER[grade] };
  return (
    <div style={{ position: 'absolute', inset: 0, borderRadius: radius, overflow: 'hidden', background: fit === 'contain' ? 'transparent' : '#0d0d0d' }}>
      {isVid(src, kind)
        ? <OffthreadVideo src={staticFile(src)} muted startFrom={startFrom} playbackRate={playbackRate} style={media} />
        : <Img src={staticFile(src)} style={media} />}
      {grade !== 'natural' && <>
        <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(255,255,255,0.06) 0%, rgba(40,42,50,0.07) 100%)', mixBlendMode: 'normal', pointerEvents: 'none' }} />
        <div style={{ position: 'absolute', inset: 0, backgroundImage: `url(${staticFile('grain.png')})`, backgroundSize: '512px 512px', opacity: 0.1, mixBlendMode: 'multiply', pointerEvents: 'none' }} />
      </>}
      <div style={{ position: 'absolute', inset: 0, borderRadius: 'inherit', boxShadow: 'inset 0 0 0 1px rgba(255,255,255,0.10), inset 0 10px 28px rgba(0,0,0,0.22), inset 0 -2px 10px rgba(255,255,255,0.05)', pointerEvents: 'none' }} />
    </div>
  );
};

/** Photo / screenshot / clip in a matte bezel. */
export const MediaFrame: React.FC<{
  src: string; kind?: 'image' | 'video'; x: number; y: number; w: number; h: number;
  fit?: 'cover' | 'contain'; focus?: string; grade?: Grade; enterAt?: number; push?: [number, number]; sceneFrames?: number;
  startFrom?: number; playbackRate?: number; bezel?: 'black' | 'plate'; radius?: number; source?: string;
}> = ({ src, kind, x, y, w, h, fit = 'cover', focus, grade = 'matte', enterAt = 0, push, sceneFrames, startFrom, playbackRate, bezel = 'black', radius = 36, source }) => {
  const inset = 14;
  const inner = (
    <>
      <div style={{ position: 'absolute', left: inset, top: inset, right: inset, bottom: inset }}>
        <MatteMedia src={src} kind={kind} fit={fit} focus={focus} grade={grade} push={push} sceneFrames={sceneFrames} startFrom={startFrom} playbackRate={playbackRate} radius={radius - inset} />
      </div>
      {source && <div style={{ position: 'absolute', left: 28, bottom: 28 }}><Pill tone="dark" enterAt={enterAt + 10} style={{ fontSize: 32, padding: '6px 20px' }}>{source}</Pill></div>}
    </>
  );
  const box: React.CSSProperties = { left: x, top: y, width: w, height: h };
  return bezel === 'plate' ? <Plate enterAt={enterAt} radius={radius} style={box}>{inner}</Plate> : <MatteBlack enterAt={enterAt} radius={radius} style={box}>{inner}</MatteBlack>;
};

/** Logo on an engraved well. `mono` prints it into the surface (multiply); leave false for brand colours. Official logos only. */
export const LogoTile: React.FC<{ src: string; x: number; y: number; w: number; h: number; mono?: boolean; enterAt?: number; pad?: number }> = ({ src, x, y, w, h, mono = false, enterAt = 0, pad = 40 }) => (
  <Well enterAt={enterAt} radius={Math.min(w, h) * 0.22} style={{ left: x, top: y, width: w, height: h }}>
    <Img src={staticFile(src)} style={{ position: 'absolute', left: pad, top: pad, width: w - pad * 2, height: h - pad * 2, objectFit: 'contain', filter: mono ? 'grayscale(1) contrast(1.1)' : 'none', mixBlendMode: mono ? 'multiply' : 'normal' }} />
  </Well>
);

/** Device / browser mount for screenshots and screen recordings. variant 'phone' | 'browser'. Mark generated mock-ups as Illustration. */
export const ScreenFrame: React.FC<{
  src: string; kind?: 'image' | 'video'; variant?: 'phone' | 'browser'; x: number; y: number; w: number; h: number; title?: string;
  focus?: string; grade?: Grade; enterAt?: number; push?: [number, number]; sceneFrames?: number; startFrom?: number; playbackRate?: number;
}> = ({ src, kind, variant = 'phone', x, y, w, h, title = '', focus = '50% 0%', grade = 'natural', enterAt = 0, push = [1, 1.03], sceneFrames, startFrom, playbackRate }) => {
  const phone = variant === 'phone';
  const top = phone ? 56 : 84, side = phone ? 18 : 14, bottom = phone ? 18 : 14;
  return (
    <MatteBlack enterAt={enterAt} radius={phone ? 70 : 32} style={{ left: x, top: y, width: w, height: h }}>
      {phone
        ? <div style={{ position: 'absolute', left: '50%', top: 20, width: 120, height: 22, marginLeft: -60, borderRadius: 11, background: '#050505', boxShadow: 'inset 0 1px 3px rgba(0,0,0,0.8), 0 1px 0 rgba(255,255,255,0.08)' }} />
        : <div style={{ height: 84, display: 'flex', alignItems: 'center', gap: 14, padding: '0 30px', borderBottom: '1px solid rgba(255,255,255,0.08)', fontFamily: FONT }}>
            {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <div key={c} style={{ width: 20, height: 20, borderRadius: 10, background: c, opacity: 0.85 }} />)}
            <div style={{ marginLeft: 18, color: '#A3ACB9', fontSize: 32, fontWeight: 500 }}>{title}</div>
          </div>}
      <div style={{ position: 'absolute', left: side, right: side, top, bottom }}>
        <MatteMedia src={src} kind={kind} fit="cover" focus={focus} grade={grade} push={push} sceneFrames={sceneFrames} startFrom={startFrom} playbackRate={playbackRate} radius={phone ? 54 : 18} />
      </div>
    </MatteBlack>
  );
};
