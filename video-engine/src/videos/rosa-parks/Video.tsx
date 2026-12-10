// One Seat Changed History — Rosa Parks, ~22 s quality test of the fast-cut motion kit with images.
import React from 'react';
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { AccentContext } from '../../shared/Accent';
import { KineticText } from '../../shared/KineticText';
import { Counter } from '../../shared/Counter';
import { Cursor } from '../../shared/Cursor';
import { FastScene, InFx, OutFx } from '../../shared/FastScene';
import { SfxTrack, Voice } from '../../shared/Audio';
import { M, MatteBackground, MatteGrain, Plate, Pill, IconTile, MediaFrame, MatteRippleRings, MatteStateSwitch, SwitchIcons, UvNeuButton } from '../../shared/matte';
import { FONT, SPRING_GLASS } from '../../shared/theme';
import { TT, CUES, K } from './timing';

const ACCENT = '#B5471F'; // burnt orange, from the highlighted seat (4:1 on the canvas)
const col: React.CSSProperties = { position: 'absolute', left: 28, width: 800 };
const H = (lines: string[], size: number, accent: string[] = [], top = 40, at = 1) => <div style={{ ...col, top }}><KineticText lines={lines} size={size} at={at} accentWords={accent} /></div>;
const center = (top: number, el: React.ReactNode, gap = 28) => <div style={{ ...col, top, display: 'flex', justifyContent: 'center', gap }}>{el}</div>;
const IMG = (src: string, top = 260, at = 2) => <MediaFrame src={`media/${src}`} x={38} y={top} w={780} h={585} enterAt={at} bezel="plate" />;
const ILL = (top: number, at: number) => center(top, <Pill enterAt={at}>Illustration</Pill>);

// letter keycap (raised, presses in)
const Key: React.FC<{ ch: string; size?: number; enterAt?: number; pressAt?: number }> = ({ ch, size = 280, enterAt = 0, pressAt = 9999 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const s = spring({ frame: f - enterAt, fps, config: SPRING_GLASS });
  const e = Easing.bezier(0.42, 0, 0.58, 1);
  const p = interpolate(f, [pressAt, pressAt + 6], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: e });
  const off = size * 0.07 * (1 - p), blur = size * 0.2;
  return (
    <div style={{ width: size, height: size, borderRadius: size * 0.24, background: M.bg, border: `2px solid ${M.rim}`,
      boxShadow: `${off}px ${off}px ${blur}px rgba(176,176,182,${1 - p}), -${off}px -${off}px ${blur}px rgba(255,255,255,${1 - p}), inset ${6 * p}px ${6 * p}px ${blur * 0.5}px rgba(188,188,188,${p}), inset -${6 * p}px -${6 * p}px ${blur * 0.5}px rgba(255,255,255,${p})`,
      opacity: interpolate(f - enterAt, [0, 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }), transform: `translateY(${(1 - s) * 40}px) scale(${(0.94 + 0.06 * s) * (1 - 0.03 * p)})`,
      display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: FONT, fontSize: size * 0.56, fontWeight: 800, color: p > 0.5 ? ACCENT : M.ink, textShadow: '0 2px 0 rgba(255,255,255,0.9)' }}>{ch}</div>
  );
};

const SCENES: Record<string, { el: React.FC; inFx?: InFx; outFx?: OutFx }> = {
  hookA: { el: () => <>{H(['One seat'], 120, ['seat'], 20)}{IMG('seats.svg', 220, 0)}{ILL(830, 14)}</>, outFx: 'zoomOut' },
  hookB: { el: () => <>{H(['Changed', 'history'], 112, ['history'], 20)}{center(330, <MatteRippleRings size={560} text="1955" startAt={2} cycle={36} amount={0.22} />)}</>, inFx: 'zoomIn', outFx: 'slideLeft' },
  date: { el: () => (
    <Plate enterAt={0} style={{ left: 148, top: 160, width: 560, height: 560 }}>
      <div style={{ position: 'absolute', top: 50, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 52, fontWeight: 700, letterSpacing: '0.12em', color: M.sub }}>DECEMBER</div>
      <div style={{ position: 'absolute', top: 130, width: '100%' }}><Counter from={1} to={1} start={2} dur={4} size={260} color={ACCENT} /></div>
      <div style={{ position: 'absolute', top: 430, width: '100%', display: 'flex', justifyContent: 'center' }}><Pill enterAt={24} accent>1955</Pill></div>
    </Plate>), inFx: 'slideLeft', outFx: 'slideUp' },
  place: { el: () => <>{H(['Montgomery,', 'Alabama'], 104, ['Montgomery,'], 60)}{center(470, <IconTile name="pin" size={260} enterAt={2} pressAt={6} accent />)}</>, inFx: 'slideUp' },
  bus: { el: () => <>{H(['On a city bus'], 96, ['bus'], 20)}{IMG('bus.svg')}{ILL(880, 22)}</>, inFx: 'iris', outFx: 'slideLeft' },
  order: { el: () => (
    <>{H(['Ordered to', 'give up her seat'], 88, ['seat'], 20)}
      <Plate enterAt={2} style={{ left: 38, top: 330, width: 780, height: 430 }}>
        <div style={{ position: 'absolute', left: 0, right: 0, top: 50, display: 'flex', justifyContent: 'center' }}><IconTile name="user" size={170} enterAt={6} pressAt={K.give} accent /></div>
        <div style={{ position: 'absolute', top: 250, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 64, fontWeight: 700, color: M.ink, textShadow: '0 1px 0 rgba(255,255,255,0.9)' }}>Rosa Parks</div>
      </Plate>
      {center(820, <Pill enterAt={K.white}>For a white passenger</Pill>)}</>), inFx: 'slideLeft' },
  refuse: { el: () => <>{H(['She refuses'], 112, ['refuses'], 40)}{center(380, <><Key ch="N" enterAt={2} pressAt={K.no1} /><Key ch="O" enterAt={6} pressAt={K.no2} /></>, 48)}</>, inFx: 'zoomIn', outFx: 'zoomOut' },
  arrest: { el: () => <>{H(['Arrested'], 120, ['Arrested'], 60)}{center(380, <IconTile name="lock" size={300} enterAt={0} pressAt={K.lock} accent hold={40} />)}{center(780, <Pill enterAt={K.lock + 12} accent>December 1, 1955</Pill>)}</>, inFx: 'zoomIn', outFx: 'slideUp' },
  boycott: { el: () => <>{H(['The boycott'], 104, ['boycott'], 20)}{IMG('walkers.svg', 240)}{ILL(860, 20)}</>, inFx: 'slideUp', outFx: 'slideLeft' },
  days: { el: () => (
    <>{H(['Off the buses for'], 76, [], 20)}
      <Plate enterAt={0} style={{ left: 38, top: 200, width: 780, height: 520 }}>
        <div style={{ position: 'absolute', top: 70, width: '100%' }}><Counter to={381} start={K.count} dur={24} size={250} color={ACCENT} /></div>
        <div style={{ position: 'absolute', top: 360, width: '100%', textAlign: 'center', fontFamily: FONT, fontSize: 64, fontWeight: 700, color: M.ink }}>days</div>
      </Plate></>), inFx: 'slideLeft', outFx: 'zoomOut' },
  court: { el: () => <>{H(['The Supreme Court'], 88, ['Supreme'], 20)}{IMG('court.svg', 220)}{ILL(840, 20)}</>, inFx: 'iris', outFx: 'slideUp' },
  ruling: { el: () => <>{H(['Bus segregation:', 'unconstitutional'], 84, ['unconstitutional'], 30)}{center(450, <MatteStateSwitch scale={3.4} toggleAt={K.unconst}
        a={{ face: { icon: 'lock', color: '#8b8f97' }, track: '#d3d5d9', layer: <SwitchIcons icons={['user', 'minus', 'user']} side="right" color="#6b717b" /> }}
        b={{ face: { icon: 'check', color: ACCENT }, track: '#2b2f36', layer: <SwitchIcons icons={['user', 'user', 'user']} side="left" color="#F5F7FA" tone="dark" /> }} />)}{center(760, <Pill enterAt={K.unconst + 10} accent>Struck down, 1956</Pill>)}</>, inFx: 'slideUp' },
  cta: { el: () => (
    <>{H(['Follow for', 'more history'], 96, ['history'], 60)}
      <Plate enterAt={2} style={{ left: 108, top: 420, width: 640, height: 330 }}><div style={{ position: 'absolute', left: 35, top: 78 }}><UvNeuButton label="Follow" scale={3} pressAt={K.ctaPress} /></div></Plate>
      <Cursor path={[{ x: 720, y: 950, f: 0 }, { x: 440, y: 600, f: K.ctaPress - 2 }]} clicks={[K.ctaPress]} /></>), inFx: 'iris', outFx: 'none' },
};

export const RosaParks: React.FC = () => (
  <AccentContext.Provider value={{ accent: ACCENT, neighbor: M.purple }}>
    <AbsoluteFill>
      <MatteBackground />
      {TT.scenes.map((sc) => { const d = SCENES[sc.id]; const El = d.el; return <FastScene key={sc.id} from={sc.from} dur={sc.dur} inFx={d.inFx} outFx={d.outFx}><El /></FastScene>; })}
      <MatteGrain />
      <Voice file="rosa-parks.wav" />
      <SfxTrack cues={CUES} />
    </AbsoluteFill>
  </AccentContext.Provider>
);
