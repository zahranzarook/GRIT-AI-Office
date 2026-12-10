// OPEN — Greenday's pure editor. Renders whatever timeline GRIT planned (core/studio.py writes studio.json): a
// background, media layers (videos / pictures in cards, windows or phones), text, icon rows, emoji, the speaker as a
// transparent video, captions in the reference's style, sound effects and audio. Any size.
import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Glyph } from '../../shared/matte';
import data from './studio.json';

type Box = [number, number, number, number];
type Style = { size: number; color: string; weight: number; font: string; case: string; box: string; highlight: string; align: string };
type Layer = { from: number; dur: number; type: 'media' | 'text' | 'icons' | 'emoji'; box: Box; fit: string; radius: number; shadow: boolean;
  frame: string; in: string; out: string; zoom: { from: number; to: number } | null; front: boolean; src?: string; image?: boolean;
  start?: number; volume?: number; text?: string; icons?: { glyph: string; label: string; color: string }[]; emoji?: string; style: Style };
type Group = { from: number; to: number; words: { w: string; f: number }[] };
type Caps = { y: number; size: number; color: string; highlight: string; box: string; stroke: string; case: string; font: string; weight: number; animation: string; groups: Group[] } | null;
type Speaker = { src: string; box: Box; fit: string; shadow: boolean; front: boolean; zooms: { f: number; scale: number; len: number }[] } | null;
type Data = { w: number; h: number; fps: number; duration: number; background: any; speaker: Speaker; layers: Layer[]; captions: Caps;
  sfx: { frame: number; file: string; volume: number }[]; audio: { src: string; volume: number; loop?: boolean }[] };
export const SD = data as unknown as Data;
export const STUDIO_FRAMES = Math.max(30, SD.duration || 90);

const FONTS: Record<string, string> = {
  sans: '"Inter", "SF Pro Display", "Helvetica Neue", Arial, sans-serif', rounded: '"SF Pro Rounded", "Nunito", "Inter", sans-serif',
  serif: '"New York", "Playfair Display", Georgia, serif', mono: '"SF Mono", "JetBrains Mono", Menlo, monospace',
  condensed: '"Avenir Next Condensed", "Arial Narrow", "Inter", sans-serif',
};
const font = (f?: string) => FONTS[f ?? 'sans'] ?? FONTS.sans;
const C = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const eOut = Easing.bezier(0.16, 1, 0.3, 1), eIn = Easing.bezier(0.7, 0, 0.84, 0);
const px = (b: Box) => ({ left: b[0] * SD.w, top: b[1] * SD.h, width: b[2] * SD.w, height: b[3] * SD.h });

// entrance / exit: returns opacity + transform
const motion = (f: number, dur: number, kin: string, kout: string, fps: number) => {
  const LEN = 12, OUT = 9;
  const s = spring({ frame: f, fps, config: { damping: 14, stiffness: 160, mass: 0.7 } });
  const t = interpolate(f, [0, LEN], [0, 1], { ...C, easing: eOut });
  const o = interpolate(f, [dur - OUT, dur], [1, 0], { ...C, easing: eIn });
  let op = 1, tr = '';
  switch (kin) {
    case 'pop': tr += `scale(${0.55 + 0.45 * s})`; op *= Math.min(1, t * 2); break;
    case 'zoom': tr += `scale(${1.35 - 0.35 * t})`; op *= t; break;
    case 'slide_up': tr += `translateY(${(1 - t) * 18}%)`; op *= t; break;
    case 'slide_down': tr += `translateY(${-(1 - t) * 18}%)`; op *= t; break;
    case 'slide_left': tr += `translateX(${(1 - t) * 30}%)`; op *= t; break;
    case 'slide_right': tr += `translateX(${-(1 - t) * 30}%)`; op *= t; break;
    case 'tilt': tr += `perspective(1600px) rotateX(${(1 - t) * 28}deg) scale(${0.86 + 0.14 * t}) translateY(${(1 - t) * 8}%)`; op *= t; break;
    case 'none': break;
    default: op *= t;
  }
  if (kout !== 'none' && dur > 20) {
    const q = 1 - o;
    switch (kout) {
      case 'pop': case 'zoom': tr += ` scale(${1 - 0.25 * q})`; break;
      case 'slide_down': tr += ` translateY(${q * 18}%)`; break;
      case 'slide_up': tr += ` translateY(${-q * 18}%)`; break;
      case 'slide_left': tr += ` translateX(${-q * 30}%)`; break;
      case 'slide_right': tr += ` translateX(${q * 30}%)`; break;
    }
    op *= o;
  }
  return { opacity: op, transform: tr || undefined };
};

const Background: React.FC = () => {
  const b = SD.background || {};
  if (!b.src) return <AbsoluteFill style={{ background: b.color || '#FFFFFF' }} />;
  const st: React.CSSProperties = { width: '100%', height: '100%', objectFit: 'cover', filter: b.blur ? `blur(${b.blur}px)` : undefined, transform: b.blur ? 'scale(1.08)' : undefined };
  return <AbsoluteFill style={{ background: b.color || '#000' }}>
    {b.image ? <Img src={staticFile(b.src)} style={st} /> : <OffthreadVideo src={staticFile(b.src)} startFrom={Math.round((b.start || 0) * SD.fps)} muted style={st} />}
    {b.dim ? <AbsoluteFill style={{ background: `rgba(0,0,0,${b.dim})` }} /> : null}
  </AbsoluteFill>;
};

const Framed: React.FC<{ l: Layer; children: React.ReactNode }> = ({ l, children }) => {
  const r = l.radius * Math.min(SD.w, SD.h);
  const shadow = l.shadow || l.frame !== 'none' ? '0 30px 80px rgba(0,0,0,0.28), 0 8px 24px rgba(0,0,0,0.16)' : undefined;
  if (l.frame === 'window') return <div style={{ width: '100%', height: '100%', borderRadius: Math.max(r, 18), overflow: 'hidden', background: '#0B0F17', boxShadow: shadow, display: 'flex', flexDirection: 'column' }}>
    <div style={{ height: 40, flex: 'none', background: '#1E2330', display: 'flex', alignItems: 'center', gap: 10, paddingLeft: 18 }}>
      {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <div key={c} style={{ width: 13, height: 13, borderRadius: 7, background: c }} />)}</div>
    <div style={{ flex: 1, position: 'relative' }}>{children}</div></div>;
  if (l.frame === 'phone') return <div style={{ width: '100%', height: '100%', borderRadius: 56, padding: 12, background: '#0A0A0A', boxShadow: shadow }}>
    <div style={{ width: '100%', height: '100%', borderRadius: 46, overflow: 'hidden', position: 'relative' }}>{children}</div></div>;
  return <div style={{ width: '100%', height: '100%', borderRadius: r, overflow: 'hidden', boxShadow: shadow,
    border: l.frame === 'card' ? '6px solid rgba(255,255,255,0.9)' : undefined, position: 'relative' }}>{children}</div>;
};

const cased = (t: string, c?: string) => (c === 'upper' ? t.toUpperCase() : t);

const LayerView: React.FC<{ l: Layer }> = ({ l }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const m = motion(f, l.dur, l.in, l.out, fps);
  const z = l.zoom ? interpolate(f, [0, l.dur], [l.zoom.from || 1, l.zoom.to || 1.1], C) : 1;
  const st = l.style;
  let body: React.ReactNode = null;
  if (l.type === 'media' && l.src) {
    const ms: React.CSSProperties = { width: '100%', height: '100%', objectFit: (l.fit as any) || 'contain', transform: `scale(${z})` };
    body = <Framed l={l}>{l.image ? <Img src={staticFile(l.src)} style={ms} />
      : <OffthreadVideo src={staticFile(l.src)} startFrom={Math.round((l.start || 0) * fps)} volume={l.volume || 0} muted={!l.volume} style={ms} />}</Framed>;
  } else if (l.type === 'text') {
    const size = st.size * SD.h;
    body = <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: st.align === 'left' ? 'flex-start' : 'center', transform: `scale(${z})` }}>
      <div style={{ fontFamily: font(st.font), fontWeight: st.weight, fontSize: size, lineHeight: 1.08, letterSpacing: '-0.02em', color: st.color,
        textAlign: st.align === 'left' ? 'left' : 'center', background: st.box || undefined, padding: st.box ? `${size * 0.18}px ${size * 0.4}px` : 0,
        borderRadius: st.box ? size * 0.25 : 0, textRendering: 'geometricPrecision' }}>{cased(l.text || '', st.case)}</div></div>;
  } else if (l.type === 'icons' && l.icons) {
    const n = l.icons.length; const bw = l.box[2] * SD.w, bh = l.box[3] * SD.h;
    const tile = Math.min(bh * 0.7, (bw / n) * 0.72);
    body = <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'space-evenly' }}>
      {l.icons.map((ic, i) => { const s = spring({ frame: f - 4 - i * 5, fps, config: { damping: 12, stiffness: 170, mass: 0.6 } });
        return <div key={i} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: tile * 0.12, transform: `scale(${s})`, opacity: Math.min(1, s * 1.5) }}>
          <div style={{ width: tile, height: tile, borderRadius: tile * 0.26, background: `linear-gradient(135deg, ${ic.color}, ${ic.color}CC)`, display: 'flex',
            alignItems: 'center', justifyContent: 'center', boxShadow: `0 ${tile * 0.12}px ${tile * 0.3}px ${ic.color}55`, position: 'relative', overflow: 'hidden' }}>
            <div style={{ position: 'absolute', left: 0, top: 0, right: 0, height: '46%', background: 'linear-gradient(180deg, rgba(255,255,255,0.35), rgba(255,255,255,0))' }} />
            <Glyph name={ic.glyph} size={tile * 0.5} color="#fff" stroke={2.2} tone="dark" /></div>
          {ic.label ? <div style={{ fontFamily: font(st.font), fontWeight: 800, fontSize: Math.max(18, tile * 0.2), color: st.color }}>{ic.label}</div> : null}
        </div>; })}</div>;
  } else if (l.type === 'emoji') {
    body = <div style={{ width: '100%', height: '100%', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: l.box[3] * SD.h * 0.8,
      transform: `rotate(${Math.sin(f / 9) * 6}deg)` }}>{l.emoji}</div>;
  }
  return <div style={{ position: 'absolute', ...px(l.box), ...m }}>{body}</div>;
};

const SpeakerView: React.FC<{ s: NonNullable<Speaker> }> = ({ s }) => {
  const f = useCurrentFrame();
  let sc = 1;
  for (const z of [...s.zooms].sort((a, b) => a.f - b.f)) {
    if (f < z.f) break;
    sc = interpolate(f, [z.f, z.f + z.len], [sc, z.scale], { ...C, easing: eOut });
  }
  const ent = interpolate(f, [0, 12], [0, 1], { ...C, easing: eOut });
  return <div style={{ position: 'absolute', ...px(s.box), overflow: 'visible', opacity: ent, transform: `translateY(${(1 - ent) * 8}%)` }}>
    <div style={{ width: '100%', height: '100%', transform: `scale(${sc})`, transformOrigin: '50% 35%',
      filter: s.shadow ? 'drop-shadow(0 24px 34px rgba(15,23,42,0.35)) drop-shadow(0 6px 10px rgba(15,23,42,0.18))' : undefined }}>
      <OffthreadVideo src={staticFile(s.src)} transparent={s.src.endsWith('.webm')} muted
        style={{ width: '100%', height: '100%', objectFit: (s.fit as any) || 'contain', objectPosition: '50% 100%' }} />
    </div></div>;
};

const Captions: React.FC<{ c: NonNullable<Caps> }> = ({ c }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const g = c.groups.find((x) => f >= x.from && f < x.to);
  if (!g) return null;
  const size = c.size * SD.h;
  return <div style={{ position: 'absolute', left: SD.w * 0.06, width: SD.w * 0.88, top: c.y * SD.h, transform: 'translateY(-50%)', display: 'flex',
    justifyContent: 'center', flexWrap: 'wrap', gap: `${size * 0.1}px ${size * 0.28}px`, textAlign: 'center' }}>
    {g.words.map((w, i) => {
      const said = f >= w.f; const next = g.words[i + 1]; const on = said && (!next || f < next.f);
      const s = c.animation === 'pop' ? spring({ frame: f - w.f, fps, config: { damping: 12, stiffness: 220, mass: 0.5 } }) : 1;
      const vis = c.animation === 'karaoke' || c.animation === 'none' ? 1 : c.animation === 'fade' ? interpolate(f, [g.from, g.from + 6], [0, 1], C) : (said ? 1 : 0);
      const color = on && c.highlight ? c.highlight : c.color;
      return <span key={i} style={{ fontFamily: font(c.font), fontWeight: c.weight, fontSize: size, lineHeight: 1.1, color,
        opacity: c.animation === 'karaoke' ? (said ? 1 : 0.45) : vis, transform: c.animation === 'pop' && said ? `scale(${0.7 + 0.3 * s})` : undefined,
        display: 'inline-block', WebkitTextStroke: c.stroke ? `${Math.max(2, size * 0.06)}px ${c.stroke}` : undefined, paintOrder: 'stroke fill',
        background: c.box || undefined, padding: c.box ? `0 ${size * 0.18}px` : 0, borderRadius: c.box ? size * 0.18 : 0,
        textShadow: !c.box && !c.stroke ? '0 3px 14px rgba(0,0,0,0.45)' : undefined }}>{cased(w.w, c.case)}</span>;
    })}
  </div>;
};

export const Studio: React.FC = () => {
  const back = SD.layers.filter((l) => !l.front), front = SD.layers.filter((l) => l.front);
  return <AbsoluteFill style={{ overflow: 'hidden' }}>
    <Background />
    {back.map((l, i) => <Sequence key={'b' + i} from={l.from} durationInFrames={l.dur}><LayerView l={l} /></Sequence>)}
    {SD.speaker && !SD.speaker.front ? <SpeakerView s={SD.speaker} /> : null}
    {front.map((l, i) => <Sequence key={'f' + i} from={l.from} durationInFrames={l.dur}><LayerView l={l} /></Sequence>)}
    {SD.speaker && SD.speaker.front ? <SpeakerView s={SD.speaker} /> : null}
    {SD.captions ? <Captions c={SD.captions} /> : null}
    {SD.audio.map((a, i) => <Audio key={'a' + i} src={staticFile(a.src)} volume={a.volume} loop={a.loop} />)}
    {SD.sfx.map((s, i) => <Sequence key={'s' + i} from={s.frame} durationInFrames={60}><Audio src={staticFile(`sfx_z/${s.file}.wav`)} volume={s.volume} /></Sequence>)}
  </AbsoluteFill>;
};
