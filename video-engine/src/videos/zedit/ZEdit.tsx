// Talking-head reel edit: clean white stage, content on top (captions + gradient icon tiles, screen-recording card,
// pictures, video tiles, final reveal). The speaker cut-out is laid over this render afterwards by GRIT (bottom-middle).
// GRIT writes zedit.json before each render; media lives in public/zedit/.
import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { Glyph } from '../../shared/matte';
import data from './zedit.json';

type Icon = { glyph?: string; label: string; gradient?: string; logo?: string; hex?: string; mask?: boolean };
type Scene = {
  from: number; dur: number; type: 'caption' | 'screen' | 'image' | 'tiles' | 'final';
  caption?: string; keyword?: string; gradient?: string; icons?: Icon[];
  src?: string; srcs?: string[]; start?: number; rate?: number; w?: number; h?: number; audio?: boolean;
  step?: string; stepLabel?: string; fromRect?: [number, number, number, number];
};
type Sfx = { frame: number; file: string; volume: number };
type Theme = { bg?: string[]; ink?: string; sub?: string; font?: string; grads?: Record<string, [string, string]>; dark?: boolean } | null;
const D = data as unknown as { duration: number; scenes: Scene[]; sfx: Sfx[]; theme?: Theme };
const TH = D.theme ?? null;  // a design reference studied by GRIT: its background, colours and type (none = the clean white stage)
export const ZEDIT_FRAMES = Math.max(30, D.duration || 90);

const FONT = (TH?.font ? `"${TH.font}", ` : '') + '"SF Pro Display", "Inter Display", Inter, system-ui, sans-serif';
const INK = TH?.ink ?? '#0F172A', SLATE = TH?.sub ?? '#475569';
export const GRADS: Record<string, [string, string]> = {
  blue: ['rgb(59,130,246)', 'rgb(99,102,241)'], green: ['rgb(34,197,94)', 'rgb(13,148,136)'],
  orange: ['rgb(251,146,60)', 'rgb(239,68,68)'], purple: ['rgb(168,85,247)', 'rgb(99,102,241)'],
  pink: ['rgb(236,72,153)', 'rgb(168,85,247)'], dark: ['rgb(30,41,59)', 'rgb(15,23,42)'],
  ...(TH?.grads ?? {}),
};
const grad = (g?: string) => GRADS[g ?? 'blue'] ?? GRADS.blue;
const lg = (g?: string, deg = 135) => `linear-gradient(${deg}deg, ${grad(g)[0]}, ${grad(g)[1]})`;
const C = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const eCubic = Easing.bezier(0.65, 0, 0.35, 1), eOut = Easing.bezier(0.33, 1, 0.68, 1), eExpo = Easing.bezier(0.16, 1, 0.3, 1);
const back = (t: number) => { const s = 1.7; const x = t - 1; return 1 + (s + 1) * x * x * x + s * x * x; };
const enter = (f: number, len = 14, delay = 0) => interpolate(f - delay, [0, len], [0, 1], { ...C, easing: eOut });
const leave = (f: number, dur: number, len = 8) => interpolate(f, [dur - len, dur], [1, 0], { ...C, easing: eCubic });

const Stage: React.FC = () => (
  <AbsoluteFill style={{ background: TH?.bg?.length === 3 ? `radial-gradient(ellipse 85% 70% at 50% 42%, ${TH.bg[0]} 0%, ${TH.bg[1]} 55%, ${TH.bg[2]} 100%)`
    : 'radial-gradient(ellipse 85% 70% at 50% 42%, #FFFFFF 0%, #FAFAFB 55%, #F1F2F5 100%)' }} />
);

// ── step pill above the content ──
const StepPill: React.FC<{ step: string; label?: string; g?: string }> = ({ step, label, g }) => {
  const f = useCurrentFrame();
  const t = enter(f, 12);
  return (
    <div style={{ position: 'absolute', top: 70, left: 0, width: 1080, display: 'flex', justifyContent: 'center',
      opacity: t, transform: `translateY(${(1 - t) * -40}px)` }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 14, background: '#fff', borderRadius: 999, padding: '14px 30px 14px 16px',
        boxShadow: '0 10px 30px rgba(15,23,42,0.12), 0 2px 6px rgba(15,23,42,0.08)', fontFamily: FONT }}>
        <div style={{ width: 40, height: 40, borderRadius: 12, background: lg(g), display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <Glyph name="sparkles" size={24} color="#fff" stroke={2.4} />
        </div>
        <span style={{ fontSize: 30, fontWeight: 800, letterSpacing: '0.06em', background: lg(g), WebkitBackgroundClip: 'text', color: 'transparent' }}>{step}</span>
        {label ? <span style={{ fontSize: 30, fontWeight: 700, color: INK }}>{label}</span> : null}
      </div>
    </div>
  );
};

// ── caption + gradient keyword + three icon tiles ──
const IconTile: React.FC<{ icon: Icon; delay: number; size: number }> = ({ icon, delay, size }) => {
  const f = useCurrentFrame();
  const p = interpolate(f - delay, [0, 13], [0, 1], C);
  const s = p <= 0 ? 0 : back(p);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, opacity: Math.min(1, p * 1.6), transform: `scale(${0.4 + 0.6 * s}) translateY(${(1 - s) * 40}px)` }}>
      {icon.logo ? (
        <div style={{ position: 'relative', width: size, height: size, borderRadius: size * 0.26, background: '#FFFFFF',
          boxShadow: `0 ${size * 0.12}px ${size * 0.25}px rgba(15,23,42,0.18), 0 2px 6px rgba(15,23,42,0.08), inset 0 0 0 2px rgba(15,23,42,0.05)`,
          display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
          {icon.mask ? <div style={{ width: size * 0.52, height: size * 0.52, background: icon.hex === '#000000' || icon.hex === '#FFFFFF' ? '#0F172A' : icon.hex,
            WebkitMaskImage: `url(${staticFile(icon.logo)})`, WebkitMaskSize: 'contain', WebkitMaskRepeat: 'no-repeat', WebkitMaskPosition: 'center' }} />
            : <Img src={staticFile(icon.logo)} style={{ width: size * 0.62, height: size * 0.62, objectFit: 'contain' }} />}
          <div style={{ position: 'absolute', left: 0, top: 0, right: 0, height: '45%', background: 'linear-gradient(180deg, rgba(255,255,255,0.5), rgba(255,255,255,0))' }} />
        </div>
      ) : (
      <div style={{ position: 'relative', width: size, height: size, borderRadius: size * 0.26, background: lg(icon.gradient),
        boxShadow: `0 ${size * 0.12}px ${size * 0.25}px rgba(15,23,42,0.22), inset 0 -6px 14px rgba(0,0,0,0.12)`,
        display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
        <div style={{ position: 'absolute', left: 0, top: 0, right: 0, height: '48%', background: 'linear-gradient(180deg, rgba(255,255,255,0.38), rgba(255,255,255,0))', borderRadius: `${size * 0.26}px ${size * 0.26}px 40% 40%` }} />
        <Glyph name={icon.glyph ?? 'sparkles'} size={size * 0.48} color="#fff" stroke={2.2} tone="dark" />
      </div>)}
      <div style={{ fontFamily: FONT, fontSize: 38, fontWeight: 800, color: INK, textAlign: 'center', maxWidth: size + 60 }}>{icon.label}</div>
    </div>
  );
};

const CaptionScene: React.FC<{ sc: Scene }> = ({ sc }) => {
  const f = useCurrentFrame();
  const a = enter(f, 12), b = enter(f, 14, 5), out = leave(f, sc.dur);
  const icons = (sc.icons ?? []).slice(0, 3);
  const size = icons.length >= 3 ? 210 : 240;
  const cap = sc.caption ?? '';
  return (
    <AbsoluteFill style={{ opacity: out, transform: `scale(${0.96 + 0.04 * out})` }}>
      <div style={{ position: 'absolute', top: icons.length ? 150 : 300, left: 60, width: 960, textAlign: 'center', fontFamily: FONT }}>
        {cap ? <div style={{ fontSize: cap.length > 34 ? 72 : 92, fontWeight: 800, color: INK, lineHeight: 1.08, letterSpacing: '-0.02em',
          opacity: a, transform: `translateY(${(1 - a) * 40}px)` }}>{cap}</div> : null}
        {sc.keyword ? <div style={{ marginTop: 18, fontSize: sc.keyword.length > 12 ? 118 : 150, fontWeight: 900, lineHeight: 1.04, letterSpacing: '-0.03em',
          background: lg(sc.gradient, 100), WebkitBackgroundClip: 'text', color: 'transparent', paddingBottom: 10,
          opacity: b, transform: `scale(${0.85 + 0.15 * b})` }}>{sc.keyword}</div> : null}
      </div>
      {icons.length ? (
        <div style={{ position: 'absolute', top: 560, left: 0, width: 1080, display: 'flex', justifyContent: 'center', gap: 56 }}>
          {icons.map((ic, i) => <IconTile key={i} icon={ic} delay={10 + i * 6} size={size} />)}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ── mac-style card (screen recording or picture) ──
const Card: React.FC<{ sc: Scene; children: React.ReactNode; aspect: number }> = ({ sc, children, aspect }) => {
  const f = useCurrentFrame();
  const t = enter(f, 15), out = leave(f, sc.dur, 10);
  const W = 980, h = Math.min(820, Math.round(W * aspect)) + 44;
  const k = t * out;
  return (
    <div style={{ position: 'absolute', left: 50, top: 150, width: W, height: h, perspective: 1800 }}>
      <div style={{ width: '100%', height: '100%', borderRadius: 38, overflow: 'hidden', background: '#0B0F17',
        transform: `translateY(${(1 - t) * 140}px) rotateX(${(1 - k) * 24}deg) scale(${0.86 + 0.14 * k})`, opacity: Math.min(1, k * 1.5),
        transformOrigin: '50% 100%', boxShadow: '0 46px 120px rgba(15,23,42,0.26), 0 10px 28px rgba(15,23,42,0.13), inset 0 1px 0 rgba(255,255,255,0.10)' }}>
        <div style={{ height: 44, background: '#1E2330', display: 'flex', alignItems: 'center', gap: 10, paddingLeft: 20 }}>
          {['#FF5F57', '#FEBC2E', '#28C840'].map((c) => <div key={c} style={{ width: 14, height: 14, borderRadius: 7, background: c }} />)}
        </div>
        <div style={{ position: 'absolute', top: 44, left: 0, right: 0, bottom: 0 }}>{children}</div>
      </div>
    </div>
  );
};

const ScreenScene: React.FC<{ sc: Scene }> = ({ sc }) => (
  <Card sc={sc} aspect={(sc.h ?? 1080) / (sc.w ?? 1920)}>
    <OffthreadVideo src={staticFile(sc.src!)} muted startFrom={Math.round((sc.start ?? 0) * 30)} playbackRate={sc.rate ?? 1}
      style={{ width: '100%', height: '100%', objectFit: 'contain' }} />
  </Card>
);

const ImageScene: React.FC<{ sc: Scene }> = ({ sc }) => {
  const f = useCurrentFrame();
  const drift = interpolate(f, [0, sc.dur], [1, 1.03], C);
  return (
    <Card sc={sc} aspect={Math.min(0.84, (sc.h ?? 1080) / (sc.w ?? 1080))}>
      <Img src={staticFile(sc.src!)} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${drift})` }} />
    </Card>
  );
};

// ── three 9:16 video tiles, middle one in front ──
const Tile: React.FC<{ src: string; i: number; dur: number; audio: boolean; start: number }> = ({ src, i, dur, audio, start }) => {
  const f = useCurrentFrame();
  const p = interpolate(f - [4, 0, 8][i], [0, 13], [0, 1], C);
  const s = p <= 0 ? 0 : back(p), out = leave(f, dur);
  const mid = i === 1;
  const w = mid ? 420 : 340, h = mid ? 746 : 604;
  const x = mid ? 540 - w / 2 : i === 0 ? 70 : 1080 - 70 - w;
  return (
    <div style={{ position: 'absolute', left: x, top: mid ? 150 : 221, width: w, height: h, perspective: 1600, zIndex: mid ? 2 : 1,
      opacity: Math.min(1, p * 1.6) * out, transform: `scale(${(0.5 + 0.5 * s) * (0.94 + 0.06 * out)})` }}>
      <div style={{ width: '100%', height: '100%', borderRadius: 32, overflow: 'hidden', background: '#000',
        transform: mid ? 'none' : `rotateY(${i === 0 ? 16 : -16}deg)`, boxShadow: '0 34px 80px rgba(15,23,42,0.28)' }}>
        <OffthreadVideo src={staticFile(src)} startFrom={Math.round(start * 30)} volume={audio ? 0.22 : 0} muted={!audio}
          style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </div>
    </div>
  );
};
const TilesScene: React.FC<{ sc: Scene }> = ({ sc }) => {
  const srcs = (sc.srcs ?? []).slice(0, 3);
  const order = srcs.length === 1 ? [1] : srcs.length === 2 ? [0, 2] : [0, 1, 2];
  return <AbsoluteFill>{srcs.map((s, k) => <Tile key={k} src={s} i={order[k]} dur={sc.dur} audio={k === 0} start={sc.start ?? 5} />)}</AbsoluteFill>;
};

// ── final reveal: the output grows to full screen and plays with its own sound ──
const FinalScene: React.FC<{ sc: Scene }> = ({ sc }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [0, 15], [0, 1], { ...C, easing: eExpo });
  const [x0, y0, w0, h0] = sc.fromRect ?? [330, 400, 420, 746];
  const fade = interpolate(f, [sc.dur - 10, sc.dur], [1, 0], C);
  return (
    <AbsoluteFill style={{ opacity: fade }}>
      <div style={{ position: 'absolute', left: x0 * (1 - t), top: y0 * (1 - t), width: w0 + (1080 - w0) * t, height: h0 + (1920 - h0) * t,
        borderRadius: 40 * (1 - t), overflow: 'hidden', background: '#000' }}>
        <OffthreadVideo src={staticFile(sc.src!)} volume={1} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </div>
    </AbsoluteFill>
  );
};

const RENDER: Record<Scene['type'], React.FC<{ sc: Scene }>> = {
  caption: CaptionScene, screen: ScreenScene, image: ImageScene, tiles: TilesScene, final: FinalScene,
};

export const ZEdit: React.FC = () => (
  <AbsoluteFill>
    <Stage />
    {D.scenes.map((sc, i) => {
      const R = RENDER[sc.type] ?? CaptionScene;
      return (
        <Sequence key={i} from={sc.from} durationInFrames={Math.max(1, sc.dur)} layout="none">
          <R sc={sc} />
          {sc.step && sc.type !== 'final' ? <StepPill step={sc.step} label={sc.stepLabel} g={sc.gradient} /> : null}
        </Sequence>
      );
    })}
    {D.sfx.map((c, i) => (
      <Sequence key={'s' + i} from={Math.max(0, c.frame)} durationInFrames={60} layout="none">
        <Audio src={staticFile(`sfx_z/${c.file}.wav`)} volume={c.volume} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
