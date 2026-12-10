// Bold captions style: big word-by-word kinetic captions synced to the voice (viral-shorts look).
// Each scene draws its own full-bleed background, so it can sit next to Matte or Shapes scenes in a "free" video.
import React from 'react';
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT, SAFE, W, H } from '../../../shared/theme';

export type Word = { w: string; f: number };          // f = frame (relative to the scene) when the word is heard
type Sc = { kind: string; title?: string[]; image?: string; grade?: string; focus?: string };

const BG = '#0E0F13';
const full: React.CSSProperties = { position: 'absolute', left: -SAFE.left, top: -SAFE.top, width: W, height: H, overflow: 'hidden' };

// group the spoken words into short caption chunks (max 3 words / 14 characters)
const chunk = (words: Word[]) => {
  const out: Word[][] = []; let cur: Word[] = [];
  for (const wd of words) {
    const len = cur.map((x) => x.w).join(' ').length;
    if (cur.length && (cur.length >= 3 || len + 1 + wd.w.length > 14 || /[.,!?;:]$/.test(cur[cur.length - 1].w))) { out.push(cur); cur = []; }
    cur.push(wd);
  }
  if (cur.length) out.push(cur);
  return out;
};
const clean = (w: string) => w.replace(/[“”"]/g, '').toUpperCase();

const Photo: React.FC<{ src: string; dur: number; focus?: string; mono?: boolean }> = ({ src, dur, focus, mono }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, Math.max(dur, 30)], [1.04, 1.14], { extrapolateRight: 'clamp' });
  return <div style={full}>
    <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: focus ?? '50% 35%', transform: `scale(${s})`,
      filter: mono ? 'grayscale(1) contrast(1.1) brightness(0.8)' : 'saturate(0.95) brightness(0.72)' }} />
    <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,0.25) 0%, rgba(0,0,0,0.05) 35%, rgba(0,0,0,0.65) 75%, rgba(0,0,0,0.8) 100%)' }} />
  </div>;
};

// all positions below are canvas coordinates (1080 × 1920), inside a full-bleed container
const Caption: React.FC<{ words: Word[]; accent: string; top?: number; size?: number }> = ({ words, accent, top = 900, size }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const chunks = chunk(words);
  const active = [...chunks].reverse().find((c) => c[0].f - 2 <= f) ?? null;
  if (!active) return null;
  const txt = active.map((x) => x.w).join(' ');
  const longest = Math.max(...active.map((x) => clean(x.w).length));
  const s = Math.min(size ?? (txt.length <= 8 ? 136 : txt.length <= 12 ? 116 : 98), Math.floor((W - 160) / (longest * 0.7)));  // a long word must still fit
  const spoken = active.filter((x) => x.f - 2 <= f);
  const current = spoken[spoken.length - 1];
  return (
    <div style={{ position: 'absolute', left: 60, width: W - 120, top, display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: s * 0.32 }}>
      {active.map((x, i) => {
        const p = spring({ frame: f - (x.f - 2), fps, config: { damping: 12, stiffness: 220 } });
        const on = x === current;
        return <span key={i} style={{ fontFamily: FONT, fontWeight: 900, fontSize: s, lineHeight: 1.05, letterSpacing: '-0.02em',
          color: on ? accent : '#FFFFFF', opacity: x.f - 2 <= f ? 1 : 0, transform: `scale(${(0.7 + 0.3 * p) * (on ? 1.06 : 1)}) translateY(${(1 - p) * 30}px)`,
          display: 'inline-block', textShadow: '0 6px 0 rgba(0,0,0,0.35), 0 18px 40px rgba(0,0,0,0.35)' }}>{clean(x.w)}</span>;
      })}
    </div>
  );
};

const Kicker: React.FC<{ text?: string }> = ({ text }) => {
  const f = useCurrentFrame();
  if (!text) return null;
  const o = interpolate(f, [2, 10], [0, 1], { extrapolateRight: 'clamp' });
  return <div style={{ position: 'absolute', left: 0, width: W, top: 300, textAlign: 'center', opacity: o }}>
    <span style={{ fontFamily: FONT, fontWeight: 800, fontSize: 40, letterSpacing: '0.22em', color: 'rgba(255,255,255,0.85)', textTransform: 'uppercase',
      padding: '12px 28px', border: '2px solid rgba(255,255,255,0.35)', borderRadius: 999 }}>{text}</span>
  </div>;
};

export const CaptionScene: React.FC<{ sc: Sc; words: Word[]; dur: number; accent: string; k: number }> = ({ sc, words, dur, accent, k }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  if (sc.kind === 'punch') {
    const word = (sc.title ?? [''])[0];
    const p = spring({ frame: f - Math.min(k, 6), fps, config: { damping: 9, stiffness: 180 } });
    const shake = f >= k && f < k + 8 ? Math.sin(f * 2.2) * 8 : 0;
    const size = Math.min(word.length <= 4 ? 300 : word.length <= 7 ? 220 : word.length <= 10 ? 160 : 120, Math.floor((W - 120) / (Math.max(...word.split(' ').map((x) => x.length)) * 0.7)));
    return <div style={{ ...full, background: accent }}>
      <div style={{ position: 'absolute', top: 760, width: '100%', textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: size, color: '#fff',
        letterSpacing: '-0.03em', transform: `translateX(${shake}px) scale(${0.4 + 0.6 * p})`, textShadow: '0 10px 0 rgba(0,0,0,0.18)' }}>{word.toUpperCase()}</div>
      <Caption words={words} accent="#111" top={1120} size={64} />
    </div>;
  }
  if (sc.kind === 'cta') {
    const press = Math.min(18, dur - 12);
    const pr = interpolate(f, [press, press + 4, press + 10], [1, 0.9, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
    const p = spring({ frame: f - 2, fps, config: { damping: 12 } });
    return <div style={{ ...full, background: BG }}>
      <div style={{ position: 'absolute', top: 640, width: '100%', textAlign: 'center', fontFamily: FONT, fontWeight: 900, fontSize: 120, color: '#fff', lineHeight: 1.05,
        transform: `scale(${0.8 + 0.2 * p})` }}>{(sc.title ?? ['FOLLOW FOR', 'MORE']).map((l, i) => <div key={i}>{l.toUpperCase()}</div>)}</div>
      <div style={{ position: 'absolute', top: 1040, width: '100%', display: 'flex', justifyContent: 'center' }}>
        <div style={{ fontFamily: FONT, fontWeight: 900, fontSize: 64, color: '#fff', background: accent, padding: '26px 80px', borderRadius: 999, transform: `scale(${pr * p})`,
          boxShadow: '0 14px 0 rgba(0,0,0,0.25)' }}>FOLLOW</div>
      </div>
    </div>;
  }
  // 'say' / 'image': captions over a dark background or a full-bleed photo
  return <div style={{ ...full, background: BG }}>
    {sc.image ? <Photo src={sc.image} dur={dur} focus={sc.focus} mono={sc.grade === 'mono'} /> :
      <div style={{ position: 'absolute', inset: 0, background: `radial-gradient(ellipse at 50% 55%, ${accent}33 0%, transparent 60%)` }} />}
    <Kicker text={(sc.title ?? [])[0]} />
    <Caption words={words} accent={accent} top={sc.image ? 1120 : 820} />
  </div>;
};
