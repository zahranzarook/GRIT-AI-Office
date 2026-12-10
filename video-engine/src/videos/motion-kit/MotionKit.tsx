// MOTION KIT TOUR (21 s, no voice): every fast-cut component and transition added for story-driven videos.
// Render: npx remotion render src/index.ts MotionKit out/motion-kit.mp4
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { AccentContext } from '../../shared/Accent';
import { KineticText } from '../../shared/KineticText';
import { FastScene, InFx, OutFx } from '../../shared/FastScene';
import { SfxTrack } from '../../shared/Audio';
import { Cue } from '../../shared/timing';
import { M, MatteBackground, MatteGrain, Pill, Plate, MatteDotRing, MatteDial, MatteExpandCard, MatteRippleRings, MatteDayNight, MatteStateSwitch, SwitchLabel, UvHardwareSwitch, UvGlossSwitch } from '../../shared/matte';

const ACCENT = M.blue;
const col: React.CSSProperties = { position: 'absolute', left: 28, width: 800 };
const H = (lines: string[], accent: string[] = [], top = 20, size = 84) => <div style={{ ...col, top }}><KineticText lines={lines} size={size} at={1} accentWords={accent} /></div>;
const center = (top: number, el: React.ReactNode) => <div style={{ ...col, top, display: 'flex', justifyContent: 'center', gap: 28 }}>{el}</div>;

type Sc = { id: string; dur: number; inFx: InFx; outFx: OutFx; el: React.ReactNode };
const SCENES: Sc[] = [
  { id: 'ring', dur: 90, inFx: 'rise', outFx: 'slideLeft', el: <>{H(['Dot ring'], ['ring'])}{center(300, <MatteDotRing size={560} label="Processing" enterAt={4} startAt={8} cycle={40} />)}</> },
  { id: 'dial', dur: 90, inFx: 'slideLeft', outFx: 'zoomOut', el: <>{H(['Rotary dial'], ['dial'])}{center(270, <MatteDial scale={2.6} labels={['OFF', '1', '2', '3', '4', '5']} steps={[{ at: 20, to: 1 }, { at: 42, to: 3 }, { at: 64, to: 4 }]} enterAt={2} />)}</> },
  { id: 'card', dur: 105, inFx: 'iris', outFx: 'fade', el: <>{H(['Expanding card'], ['card'], 0, 76)}
      <MatteExpandCard x={48} y={170} w={760} icon="chart" value="1.2M" sub="monthly users" caption="Illustration" enterAt={4} openAt={30}
        stats={[{ icon: 'trendUp', label: 'Growth', value: '+18%' }, { icon: 'clock', label: 'Avg. time', value: '6 min' }, { icon: 'globe', label: 'Countries', value: '42' }, { icon: 'star', label: 'Rating', value: '4.8' }]} status="On track" /></> },
  { id: 'ripple', dur: 85, inFx: 'zoomIn', outFx: 'slideUp', el: <>{H(['Ripple rings'], ['Ripple'])}{center(300, <MatteRippleRings size={600} icon="bell" enterAt={2} startAt={6} cycle={40} />)}</> },
  { id: 'daynight', dur: 85, inFx: 'slideUp', outFx: 'slideLeft', el: <>{H(['Before', 'and after'], ['after'], 40, 96)}{center(480, <MatteDayNight scale={3.2} toggleAt={22} offAt={60} sunColor={ACCENT} />)}</> },
  { id: 'state', dur: 85, inFx: 'slideLeft', outFx: 'slideLeft', el: <>{H(['Same switch,', 'your story'], ['story'], 40, 92)}{center(480, <MatteStateSwitch scale={3.2} toggleAt={24}
      a={{ face: { icon: 'lock', color: '#8b8f97' }, track: '#d3d5d9', layer: <SwitchLabel text="CLOSED" side="right" /> }}
      b={{ face: { icon: 'unlock', color: ACCENT }, track: '#2b2f36', layer: <SwitchLabel text="OPEN" side="left" color="#F5F7FA" /> }} />)}</> },
  { id: 'recolour', dur: 90, inFx: 'slideLeft', outFx: 'fade', el: <>{H(['Recoloured', 'to fit'], ['Recoloured'], 20, 92)}
      <Plate enterAt={4} style={{ left: 38, top: 300, width: 780, height: 520 }}>
        <div style={{ position: 'absolute', left: 138, top: 80 }}><UvHardwareSwitch scale={2.4} finish="matte" ledOff="#9aa0aa" ledOn={ACCENT} toggleAt={20} /></div>
        <div style={{ position: 'absolute', left: 278, top: 300 }}><UvGlossSwitch scale={3} offColor="#c9cbd0" onColor={ACCENT} toggleAt={44} /></div>
      </Plate></> },
  { id: 'end', dur: 85, inFx: 'iris', outFx: 'none', el: <>{H(['Motion kit'], ['kit'], 60, 112)}{center(340, <MatteDotRing size={420} enterAt={6} startAt={10} cycle={40} />)}{center(860, <Pill enterAt={20} accent>Fast cuts · matte</Pill>)}</> },
];
let acc = 0;
const PLACED = SCENES.map((s) => { const from = acc; acc += s.dur; return { ...s, from }; });
export const MOTION_KIT_FRAMES = acc;

const cues: Cue[] = [];
const c = (frame: number, file: Cue['file'], volume = 0.1) => cues.push({ frame, file, volume });
const F = (id: string) => PLACED.find((s) => s.id === id)!.from;
PLACED.forEach((s, k) => { if (k) c(s.from - 4, k % 2 ? 'whoosh' : 'swoosh', 0.1); });
c(6, 'tick', 0.08); [8, 48].forEach((t) => c(F('ring') + t, 'keytap', 0.08));
[20, 42, 64].forEach((t) => { c(F('dial') + t, 'click', 0.1); c(F('dial') + t + 14, 'tick', 0.07); });
c(F('card') + 6, 'swoosh', 0.08); c(F('card') + 30, 'click', 0.1); [38, 42, 46, 50].forEach((t, i) => i % 2 === 0 && c(F('card') + t, 'tick', 0.07)); c(F('card') + 62, 'pop', 0.09);
[6, 46].forEach((t) => c(F('ripple') + t, 'tick', 0.08)); c(F('ripple') + 26, 'pop', 0.07);
[22, 60].forEach((t) => { c(F('daynight') + t, 'click', 0.1); c(F('daynight') + t + 14, 'tick', 0.07); });
c(F('state') + 24, 'click', 0.1); c(F('state') + 38, 'tick', 0.07);
c(F('recolour') + 20, 'click', 0.1); c(F('recolour') + 34, 'tick', 0.07); c(F('recolour') + 44, 'click', 0.1); c(F('recolour') + 51, 'tick', 0.07);
c(F('end') + 10, 'tick', 0.08); c(F('end') + 20, 'pop', 0.09);
const CUES = cues.sort((a, b) => a.frame - b.frame);

export const MotionKit: React.FC = () => (
  <AccentContext.Provider value={{ accent: ACCENT, neighbor: M.purple }}>
    <AbsoluteFill>
      <MatteBackground />
      {PLACED.map((s) => <FastScene key={s.id} from={s.from} dur={s.dur} inFx={s.inFx} outFx={s.outFx}>{s.el}</FastScene>)}
      <MatteGrain />
      <SfxTrack cues={CUES} />
    </AbsoluteFill>
  </AccentContext.Provider>
);
