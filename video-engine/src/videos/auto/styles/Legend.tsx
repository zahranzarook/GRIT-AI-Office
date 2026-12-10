// Gold documentary: black stage, matte antique gold (dull, victorious — never shiny), Bodoni Moda Black
// capitals, compass lines and drifting gold dust, photos graded warm and framed in old gold. Strong, motivational, fast — every scene lands on the key word.
import React from 'react';
import { BRAND } from './brand';
import { AbsoluteFill, Img, continueRender, delayRender, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';

export const LG = {
  black: '#070605', deep: '#0E0B07', panel: '#15110A', ivory: '#EAE0CB', dim: '#8C7D60',
  g1: '#E6D3A3', g2: '#C2A469', g3: '#94743F', g4: '#5C4524', rim: 'rgba(194,164,105,0.3)',
};
export const GOLD = `linear-gradient(180deg, ${LG.g1} 0%, ${LG.g2} 38%, ${LG.g3} 62%, ${LG.g4} 100%)`;
export const SERIF = '"Bodoni Moda", "Didot", "Times New Roman", serif';
export const ITALIC = '"Cormorant Garamond", Georgia, serif';
const EMBOSS = 'drop-shadow(0 3px 0 rgba(60,38,8,0.9)) drop-shadow(0 8px 18px rgba(0,0,0,0.85))';

const fontHandle = typeof document !== 'undefined' ? delayRender('legend fonts') : null;
if (typeof document !== 'undefined') {
  const faces: [string, string, string, string][] = [
    ['Bodoni Moda', 'bodoni-moda-latin-700-normal', '700', 'normal'], ['Bodoni Moda', 'bodoni-moda-latin-900-normal', '900', 'normal'],
    ['Cormorant Garamond', 'cormorant-garamond-latin-600-normal', '600', 'normal'],
    ['Cormorant Garamond', 'cormorant-garamond-latin-600-italic', '600', 'italic'], ['Cormorant Garamond', 'cormorant-garamond-latin-700-italic', '700', 'italic'],
  ];
  Promise.all(faces.map(([fam, file, weight, style]) => new FontFace(fam, `url(${staticFile(`legend/fonts/${file}.woff2`)})`, { weight, style })
    .load().then((f) => (document as any).fonts.add(f)))).catch(() => null).finally(() => fontHandle !== null && continueRender(fontHandle));
}

const C = { extrapolateLeft: 'clamp' as const, extrapolateRight: 'clamp' as const };
const sp = (f: number, fps: number, at = 0, damping = 13) => spring({ frame: f - at, fps, config: { damping, stiffness: 200, mass: 0.7 } });
const fade = (f: number, at = 0, len = 6) => interpolate(f, [at, at + len], [0, 1], C);

export type LegendItem = { icon?: string; label?: string; word?: string };
export type LegendScene = {
  layout: 'title' | 'portrait' | 'photo' | 'year' | 'stat' | 'quote' | 'icons' | 'timeline' | 'versus' | 'place' | 'cta';
  label?: string; lines?: string[]; accent?: string[]; image?: string; name?: string; role?: string;
  value?: number; prefix?: string; suffix?: string; unit?: string; quote?: string; by?: string;
  items?: LegendItem[]; points?: { year: string; label: string; word?: string }[]; left?: LegendItem; right?: LegendItem; win?: 'left' | 'right';
  place?: string; emblem?: string;
};

// ── background: black, faint graticule globe, slow compass, drifting gold dust, vignette ──
export const LegendBackground: React.FC = () => {
  const f = useCurrentFrame();
  const dust = Array.from({ length: 46 }, (_, i) => {
    const x = random(`x${i}`) * 1080, y0 = random(`y${i}`) * 1920, sp = 0.3 + random(`s${i}`) * 0.9, r = 1.5 + random(`r${i}`) * 3.5;
    const y = (y0 - f * sp * 2 + 1920 * 4) % 1920;
    return { x: x + Math.sin(f / 40 + i) * 12, y, r, o: 0.15 + 0.4 * random(`o${i}`) };
  });
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 60% at 50% 42%, #1A140B 0%, ${LG.black} 70%)` }}>
      <svg width={1080} height={1920} style={{ position: 'absolute', inset: 0, opacity: 0.16 }}>
        <g transform={`translate(540 860) rotate(${f * 0.04})`} stroke={LG.g3} fill="none" strokeWidth={1.4}>
          {[220, 360, 500, 640].map((r) => <circle key={r} r={r} />)}
          {Array.from({ length: 12 }, (_, i) => <line key={i} x1={0} y1={0} x2={Math.cos(i * Math.PI / 6) * 700} y2={Math.sin(i * Math.PI / 6) * 700} />)}
          {[-300, -150, 0, 150, 300].map((y) => <ellipse key={y} cx={0} cy={y} rx={Math.sqrt(Math.max(0, 640 * 640 - y * y))} ry={40} />)}
        </g>
      </svg>
      {dust.map((d, i) => <div key={i} style={{ position: 'absolute', left: d.x, top: d.y, width: d.r * 2, height: d.r * 2, borderRadius: '50%',
        background: LG.g2, opacity: d.o, boxShadow: `0 0 ${d.r * 2}px ${LG.g3}` }} />)}
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse 75% 70% at 50% 45%, transparent 45%, rgba(0,0,0,0.85) 100%)' }} />
    </AbsoluteFill>
  );
};

// ── gold text: matte antique-gold fill, embossed, with a soft sheen passing over it (no shine) ──
export const GoldText: React.FC<{ text: string; size: number; at?: number; weight?: number; sweepAt?: number; style?: React.CSSProperties }> = ({ text, size, at = 0, weight = 900, sweepAt, style }) => {
  const f = useCurrentFrame();
  const sw = interpolate(f, [sweepAt ?? at + 8, (sweepAt ?? at + 8) + 16], [-40, 140], C);
  return (
    <span style={{ position: 'relative', display: 'inline-block', fontFamily: SERIF, fontWeight: weight, fontSize: size, lineHeight: 1.02,
      letterSpacing: '0.02em', backgroundImage: `linear-gradient(105deg, transparent ${sw - 12}%, rgba(255,244,220,0.3) ${sw}%, transparent ${sw + 12}%), ${GOLD}`,
      WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent', filter: EMBOSS, ...style }}>{text}</span>
  );
};

const Divider: React.FC<{ at?: number; w?: number }> = ({ at = 0, w = 640 }) => {
  const f = useCurrentFrame();
  const t = interpolate(f, [at, at + 10], [0, 1], C);
  return (
    <div style={{ position: 'relative', width: w, height: 30, margin: '0 auto', opacity: t }}>
      <div style={{ position: 'absolute', top: 14, left: (w / 2) * (1 - t), width: w * t, height: 2, background: `linear-gradient(90deg, transparent, ${LG.g2}, transparent)` }} />
      <div style={{ position: 'absolute', left: w / 2 - 12, top: 3, width: 24, height: 24, background: GOLD, transform: `rotate(45deg) scale(${t})`, filter: EMBOSS,
        clipPath: 'polygon(50% 0, 62% 38%, 100% 50%, 62% 62%, 50% 100%, 38% 62%, 0 50%, 38% 38%)' }} />
    </div>
  );
};

const Label: React.FC<{ text: string; at?: number }> = ({ text, at = 0 }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 22, opacity: fade(f, at, 8) }}>
      <div style={{ width: 70, height: 2, background: `linear-gradient(90deg, transparent, ${LG.g2})` }} />
      <span style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 32, letterSpacing: '0.26em', color: LG.g2, textTransform: 'uppercase' }}>{text}</span>
      <div style={{ width: 70, height: 2, background: `linear-gradient(90deg, ${LG.g2}, transparent)` }} />
    </div>
  );
};

const Headline: React.FC<{ lines: string[]; accent?: string[]; at?: number; max?: number }> = ({ lines, accent = [], at = 0, max = 150 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const longest = Math.max(...lines.map((l) => l.length), 1);
  const size = Math.min(max, longest <= 7 ? 150 : longest <= 10 ? 122 : longest <= 14 ? 96 : longest <= 18 ? 78 : 64);
  const hot = (l: string) => accent.some((a) => a && l.toLowerCase().includes(a.toLowerCase()));
  return (
    <div style={{ textAlign: 'center' }}>
      {lines.map((l, i) => {
        const s = sp(f, fps, at + i * 4, 12);
        const gold = hot(l) || lines.length === 1 || i === lines.length - 1;
        return (
          <div key={i} style={{ opacity: fade(f, at + i * 4, 4), transform: `translateY(${(1 - s) * 80}px) scale(${1.25 - 0.25 * s})`, filter: `blur(${(1 - s) * 6}px)` }}>
            {gold ? <GoldText text={l.toUpperCase()} size={size} at={at + i * 4} />
              : <span style={{ fontFamily: SERIF, fontWeight: 700, fontSize: size * 0.86, color: LG.ivory, letterSpacing: '0.03em',
                textShadow: '0 4px 14px rgba(0,0,0,0.9)' }}>{l.toUpperCase()}</span>}
          </div>
        );
      })}
    </div>
  );
};

const Glyph: React.FC<{ icon?: string; size: number }> = ({ icon, size }) =>
  icon ? <div style={{ width: size, height: size, background: GOLD, WebkitMaskImage: `url(${staticFile(icon)})`, maskImage: `url(${staticFile(icon)})`,
    WebkitMaskSize: 'contain', maskSize: 'contain', WebkitMaskRepeat: 'no-repeat', maskRepeat: 'no-repeat', WebkitMaskPosition: 'center', maskPosition: 'center',
    filter: EMBOSS }} /> : null;

// a medal: gold ring, dark centre, gold glyph
const Medal: React.FC<{ icon?: string; size: number; at: number }> = ({ icon, size, at }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = sp(f, fps, at, 11);
  return (
    <div style={{ width: size, height: size, borderRadius: '50%', background: GOLD, padding: size * 0.05, boxShadow: '0 18px 40px rgba(0,0,0,0.8), 0 0 40px rgba(194,164,105,0.18)',
      transform: `scale(${s}) rotate(${(1 - s) * -40 + Math.sin((f + at * 5) / 22) * 4}deg) translateY(${Math.sin((f + at * 7) / 16) * 9}px)`, opacity: fade(f, at, 4) }}>
      <div style={{ width: '100%', height: '100%', borderRadius: '50%', background: `radial-gradient(circle at 40% 35%, #2A2112, ${LG.black} 75%)`,
        boxShadow: 'inset 0 6px 16px rgba(0,0,0,0.9), inset 0 -2px 4px rgba(230,211,163,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <Glyph icon={icon} size={size * 0.48} />
      </div>
    </div>
  );
};

// gold-framed picture with a warm documentary grade and a quick push
const Framed: React.FC<{ src?: string; w: number; h: number; dur: number; at?: number; round?: boolean }> = ({ src, w, h, dur, at = 0, round }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = sp(f, fps, at, 15);
  const flash = interpolate(f, [at + 2, at + 5, at + 12], [0, 0.55, 0], C);
  return (
    <div style={{ width: w, height: h, padding: 10, borderRadius: round ? '50%' : 18, background: GOLD, boxShadow: '0 30px 80px rgba(0,0,0,0.9), 0 0 60px rgba(194,164,105,0.15)',
      transform: `scale(${0.82 + 0.18 * s})`, opacity: fade(f, at, 4) }}>
      <div style={{ position: 'relative', width: '100%', height: '100%', borderRadius: round ? '50%' : 10, overflow: 'hidden', background: '#000', border: '3px solid #2A1E0A' }}>
        {src ? <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 30%',
          filter: 'sepia(0.35) saturate(0.85) contrast(1.12) brightness(0.92)', transform: `scale(${interpolate(f, [0, dur], [1.12, 1.0], C)})` }} /> : null}
        <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 40%, transparent 50%, rgba(0,0,0,0.6))' }} />
        <AbsoluteFill style={{ background: `rgba(230,211,163,${flash})` }} />
      </div>
    </div>
  );
};

// ── layouts (inside the 856 × 1320 safe box) ──
const Title: React.FC<{ sc: LegendScene }> = ({ sc }) => (
  <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
    <div style={{ width: 856, marginTop: -120 }}>
      {sc.label ? <div style={{ marginBottom: 40 }}><Label text={sc.label} /></div> : null}
      <Headline lines={sc.lines?.length ? sc.lines : ['']} accent={sc.accent} at={2} />
      <div style={{ marginTop: 40 }}><Divider at={10} /></div>
    </div>
  </AbsoluteFill>
);

const Portrait: React.FC<{ sc: LegendScene; dur: number }> = ({ sc, dur }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ alignItems: 'center' }}>
      <div style={{ marginTop: 30, transform: `rotate(${Math.sin(f / 30) * 1.2}deg)` }}><Framed src={sc.image} w={600} h={700} dur={dur} /></div>
      <div style={{ marginTop: 50, textAlign: 'center', width: 856 }}>
        {sc.name ? <GoldText text={sc.name.toUpperCase()} size={sc.name.length > 16 ? 66 : 84} at={6} /> : null}
        {sc.role ? <div style={{ marginTop: 14, fontFamily: ITALIC, fontStyle: 'italic', fontWeight: 600, fontSize: 46, color: LG.ivory, opacity: fade(f, 12, 8) }}>{sc.role}</div> : null}
        <div style={{ marginTop: 22 }}><Divider at={10} w={420} /></div>
      </div>
    </AbsoluteFill>
  );
};

const Photo: React.FC<{ sc: LegendScene; dur: number }> = ({ sc, dur }) => (
  <AbsoluteFill style={{ alignItems: 'center' }}>
    <div style={{ marginTop: 20 }}><Framed src={sc.image} w={856} h={sc.lines?.length ? 780 : 1060} dur={dur} /></div>
    {sc.lines?.length ? <div style={{ position: 'absolute', top: 850, width: 856 }}><Headline lines={sc.lines} accent={sc.accent} at={5} max={92} /></div> : null}
  </AbsoluteFill>
);

const Year: React.FC<{ sc: LegendScene; k: number }> = ({ sc, k }) => {
  const f = useCurrentFrame();
  const target = Math.round(sc.value ?? 0);
  const t = interpolate(f, [Math.max(2, k - 10), Math.max(2, k - 10) + 18], [0, 1], { ...C, easing: (x) => 1 - Math.pow(1 - x, 3) });
  const from = Math.max(0, target - 60);
  const shown = Math.round(from + (target - from) * t);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ position: 'absolute', width: 760, height: 760, borderRadius: '50%', border: `2px solid ${LG.rim}`, transform: `rotate(${f * 0.6}deg)`,
        boxShadow: 'inset 0 0 80px rgba(194,164,105,0.08)', top: 200 }}>
        {Array.from({ length: 24 }, (_, i) => <div key={i} style={{ position: 'absolute', left: 379, top: 0, width: 2, height: i % 6 ? 18 : 40, background: LG.g3,
          transformOrigin: '1px 380px', transform: `rotate(${i * 15}deg)` }} />)}
      </div>
      <div style={{ textAlign: 'center', marginTop: -60 }}>
        {sc.label ? <Label text={sc.label} /> : null}
        <div style={{ marginTop: 20 }}><GoldText text={String(shown)} size={250} sweepAt={Math.max(2, k - 10) + 18} /></div>
        {sc.lines?.length ? <div style={{ marginTop: 30, fontFamily: SERIF, fontWeight: 700, fontSize: 52, color: LG.ivory, letterSpacing: '0.06em', opacity: fade(f, k, 8) }}>
          {sc.lines.join(' ').toUpperCase()}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

const Stat: React.FC<{ sc: LegendScene; k: number }> = ({ sc, k }) => {
  const f = useCurrentFrame();
  const target = sc.value ?? 0;
  const t = interpolate(f, [Math.max(2, k - 8), Math.max(2, k - 8) + 20], [0, 1], { ...C, easing: (x) => 1 - Math.pow(1 - x, 4) });
  const v = target * t;
  const txt = Math.abs(target) >= 100 || Number.isInteger(target) ? Math.round(v).toLocaleString('en-US') : String(Math.round(v * 10) / 10);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ textAlign: 'center', marginTop: -100, width: 856 }}>
        {sc.label ? <Label text={sc.label} /> : null}
        <div style={{ marginTop: 20 }}><GoldText text={`${sc.prefix ?? ''}${txt}${sc.suffix ?? ''}`} size={txt.length > 6 ? 170 : 230} sweepAt={k + 10} /></div>
        {sc.unit ? <div style={{ marginTop: 10, fontFamily: SERIF, fontWeight: 700, fontSize: 54, color: LG.ivory, letterSpacing: '0.08em', opacity: fade(f, k, 8) }}>{sc.unit.toUpperCase()}</div> : null}
        <div style={{ marginTop: 34 }}><Divider at={k} w={480} /></div>
      </div>
    </AbsoluteFill>
  );
};

const Quote: React.FC<{ sc: LegendScene }> = ({ sc }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const words = (sc.quote ?? '').split(' ');
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ width: 820, textAlign: 'center', marginTop: -80 }}>
        <div style={{ height: 150, marginBottom: -40 }}><GoldText text="“" size={260} at={0} /></div>
        <div style={{ fontFamily: ITALIC, fontStyle: 'italic', fontWeight: 700, fontSize: words.length > 14 ? 62 : 76, lineHeight: 1.18, color: LG.ivory }}>
          {words.map((w, i) => {
            const s = sp(f, fps, 4 + i * 1.6, 15);
            return <span key={i} style={{ display: 'inline-block', marginRight: 16, opacity: fade(f, 4 + i * 1.6, 4), transform: `translateY(${(1 - s) * 30}px)` }}>{w}</span>;
          })}
        </div>
        {sc.by ? <div style={{ marginTop: 40 }}><Label text={sc.by} at={10 + words.length * 1.6} /></div> : null}
      </div>
    </AbsoluteFill>
  );
};

const Icons: React.FC<{ sc: LegendScene; beats?: (number | undefined)[] }> = ({ sc, beats = [] }) => {
  const f = useCurrentFrame();
  const items = (sc.items ?? []).slice(0, 4);
  const size = items.length <= 2 ? 300 : items.length === 3 ? 220 : 170;
  return (
    <AbsoluteFill style={{ alignItems: 'center' }}>
      <div style={{ marginTop: 120, width: 856 }}><Headline lines={sc.lines?.length ? sc.lines : ['']} accent={sc.accent} at={0} max={96} /></div>
      <div style={{ marginTop: 90, display: 'flex', gap: 36, justifyContent: 'center', flexWrap: 'wrap', width: 856 }}>
        {items.map((it, i) => (
          <div key={i} style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26, width: size + 40 }}>
            <Medal icon={it.icon} size={size} at={beats[i] ?? 6 + i * 4} />
            {it.label ? <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 36, color: LG.ivory, letterSpacing: '0.08em', textAlign: 'center',
              opacity: fade(f, (beats[i] ?? 6 + i * 4) + 4, 6) }}>{it.label.toUpperCase()}</div> : null}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Timeline: React.FC<{ sc: LegendScene; k: number; dur: number; beats?: (number | undefined)[] }> = ({ sc, k, dur, beats = [] }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const pts = (sc.points ?? []).slice(0, 4);
  const draw = interpolate(f, [4, Math.max(16, Math.min(dur - 8, k + 14))], [0, 1], C);
  const top = 300, gap = 740 / Math.max(1, pts.length - 1 || 1);
  return (
    <AbsoluteFill>
      {sc.lines?.length ? <div style={{ position: 'absolute', top: 40, width: 856 }}><Headline lines={sc.lines} accent={sc.accent} max={86} /></div> : null}
      <div style={{ position: 'absolute', left: 140, top, width: 6, height: 740 * draw, background: GOLD, borderRadius: 3, boxShadow: '0 0 20px rgba(194,164,105,0.4)' }} />
      {pts.map((p, i) => {
        const at = beats[i] ?? 4 + i * ((Math.max(16, k + 10) - 4) / Math.max(1, pts.length));
        const s = sp(f, fps, at, 13);
        return (
          <div key={i} style={{ position: 'absolute', left: 110, top: top + i * (pts.length > 1 ? gap : 0) - 30, display: 'flex', alignItems: 'center', gap: 40,
            opacity: fade(f, at, 4), transform: `translateX(${(1 - s) * 120}px)` }}>
            <div style={{ width: 66, height: 66, borderRadius: '50%', background: GOLD, boxShadow: '0 0 24px rgba(194,164,105,0.5)', filter: EMBOSS }} />
            <div>
              <GoldText text={p.year} size={84} at={at} />
              <div style={{ fontFamily: ITALIC, fontStyle: 'italic', fontWeight: 600, fontSize: 46, color: LG.ivory, maxWidth: 560 }}>{p.label}</div>
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

const Versus: React.FC<{ sc: LegendScene; k: number; beats?: (number | undefined)[] }> = ({ sc, k, beats = [] }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const sides = [sc.left ?? {}, sc.right ?? {}];
  return (
    <AbsoluteFill>
      {sc.lines?.length ? <div style={{ position: 'absolute', top: 60, width: 856 }}><Headline lines={sc.lines} accent={sc.accent} max={86} /></div> : null}
      {sides.map((it, i) => {
        const at = beats[i] ?? 4 + i * 5;
        const s = sp(f, fps, at, 12);
        const lose = f >= k && sc.win && sc.win !== (i ? 'right' : 'left');
        return (
          <div key={i} style={{ position: 'absolute', top: 420, left: i ? 460 : 0, width: 396, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30,
            opacity: fade(f, at, 4) * (lose ? 0.4 : 1), transform: `translateX(${(1 - s) * (i ? 260 : -260)}px)`, filter: lose ? 'grayscale(1)' : undefined }}>
            <Medal icon={it.icon} size={300} at={at} />
            <div style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 44, color: LG.ivory, letterSpacing: '0.06em', textAlign: 'center' }}>{(it.label ?? '').toUpperCase()}</div>
          </div>
        );
      })}
      <div style={{ position: 'absolute', top: 530, left: 368, width: 120, textAlign: 'center', opacity: fade(f, 10, 4), transform: `scale(${sp(f, fps, 10, 9)})` }}>
        <GoldText text="VS" size={84} at={10} />
      </div>
    </AbsoluteFill>
  );
};

const Place: React.FC<{ sc: LegendScene; dur: number }> = ({ sc, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const drop = sp(f, fps, 4, 9);
  return (
    <AbsoluteFill style={{ alignItems: 'center' }}>
      {sc.image ? <div style={{ marginTop: 40 }}><Framed src={sc.image} w={856} h={760} dur={dur} /></div> : <div style={{ height: 420 }} />}
      <div style={{ marginTop: 60, display: 'flex', alignItems: 'center', gap: 30 }}>
        <div style={{ transform: `translateY(${(1 - drop) * -200}px)`, opacity: fade(f, 4, 4) }}><Glyph icon={sc.items?.[0]?.icon} size={110} /></div>
        <GoldText text={(sc.place ?? '').toUpperCase()} size={(sc.place ?? '').length > 14 ? 70 : 96} at={8} />
      </div>
      {sc.lines?.length ? <div style={{ marginTop: 26, fontFamily: ITALIC, fontStyle: 'italic', fontWeight: 600, fontSize: 50, color: LG.ivory, opacity: fade(f, 12, 8) }}>{sc.lines.join(' ')}</div> : null}
    </AbsoluteFill>
  );
};

const Cta: React.FC<{ sc: LegendScene; dur: number }> = ({ sc, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = sp(f, fps, 0, 14);
  return (
    <AbsoluteFill style={{ alignItems: 'center' }}>
      <div style={{ marginTop: 40, width: 540, height: 540, opacity: fade(f, 0, 8), transform: `scale(${0.85 + 0.15 * s})`,
        WebkitMaskImage: 'radial-gradient(circle at 50% 50%, black 52%, transparent 70%)', maskImage: 'radial-gradient(circle at 50% 50%, black 52%, transparent 70%)' }}>
        {sc.emblem ? <Img src={staticFile(sc.emblem)} style={{ width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${interpolate(f, [0, dur], [1, 1.06], C)})` }} /> : null}
      </div>
      <div style={{ marginTop: 20, width: 856 }}><Headline lines={sc.lines?.length ? sc.lines : (BRAND ? ['Follow', BRAND] : ['Follow for more'])} accent={BRAND ? [BRAND.toLowerCase()] : []} at={8} max={110} /></div>
      <div style={{ marginTop: 34, fontFamily: SERIF, fontWeight: 700, fontSize: 26, letterSpacing: '0.16em', color: LG.dim, whiteSpace: 'nowrap', opacity: fade(f, 18, 8) }}>THE PEOPLE · THE STORIES · THE LEGACY</div>
    </AbsoluteFill>
  );
};

export const LegendBody: React.FC<{ sc: LegendScene; dur: number; k: number; beats?: (number | undefined)[] }> = ({ sc, dur, k, beats }) => {
  switch (sc.layout) {
    case 'portrait': return <Portrait sc={sc} dur={dur} />;
    case 'photo': return <Photo sc={sc} dur={dur} />;
    case 'year': return <Year sc={sc} k={k} />;
    case 'stat': return <Stat sc={sc} k={k} />;
    case 'quote': return <Quote sc={sc} />;
    case 'icons': return <Icons sc={sc} beats={beats} />;
    case 'timeline': return <Timeline sc={sc} k={k} dur={dur} beats={beats} />;
    case 'versus': return <Versus sc={sc} k={k} beats={beats} />;
    case 'place': return <Place sc={sc} dur={dur} />;
    case 'cta': return <Cta sc={sc} dur={dur} />;
    case 'title': default: return <Title sc={sc} />;
  }
};

// ── word-by-word captions, 3 words at a time, the spoken word in gold ──
export const LegendCaptions: React.FC<{ words: { w: string; f: number }[]; hideFrom?: number }> = ({ words, hideFrom = 1e9 }) => {
  const f = useCurrentFrame();
  if (f >= hideFrom || !words.length) return null;
  const groups: { w: string; f: number }[][] = [];
  words.forEach((w, i) => { if (i % 3 === 0) groups.push([]); groups[groups.length - 1].push(w); });
  const gi = groups.findIndex((g, i) => f >= g[0].f - 2 && (i === groups.length - 1 || f < groups[i + 1][0].f - 2));
  if (gi < 0) return null;
  const g = groups[gi];
  const t = interpolate(f, [g[0].f - 2, g[0].f + 3], [0, 1], C);
  return (
    <div style={{ position: 'absolute', left: 0, top: 1400, width: 1080, display: 'flex', justifyContent: 'center', gap: 20, pointerEvents: 'none',
      opacity: t, transform: `translateY(${(1 - t) * 24}px)` }}>
      {g.map((w, i) => {
        const on = f >= w.f - 2 && (i === g.length - 1 || f < g[i + 1].f - 2);
        return on ? <GoldText key={i} text={w.w.toUpperCase()} size={60} weight={900} at={w.f - 2} style={{ transform: 'scale(1.06)', margin: '0 8px' }} />
          : <span key={i} style={{ fontFamily: SERIF, fontWeight: 700, fontSize: 56, color: LG.ivory, textShadow: '0 4px 14px rgba(0,0,0,0.95)' }}>{w.w.toUpperCase()}</span>;
      })}
    </div>
  );
};
