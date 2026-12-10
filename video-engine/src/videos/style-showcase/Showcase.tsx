// Visual reference for the whole Matte Tactile system (24 s, silent). Every component the style provides appears here once.
// Needs sample media: python3 scripts/make_samples.py
import React from 'react';
import { AbsoluteFill } from 'remotion';
import { AccentContext } from '../../shared/Accent';
import { KineticText } from '../../shared/KineticText';
import { Scene } from '../../shared/Scene';
import { M, MatteBackground, MatteGrain, MatteBlack, IconTile, Pill, StatCard, ListRow, Meter, Knob, BarChart, LineChart, Callout, Avatar, MediaFrame, ScreenFrame, LogoTile, PlateWipe, UvGlossSwitch, UvHardwareSwitch, UvNeuButton } from '../../shared/matte';

export const SHOWCASE_FRAMES = 720;
const col: React.CSSProperties = { position: 'absolute', left: 28, width: 800 };
const H = (lines: string[], size = 72, accent: string[] = [], top = 40) => <div style={{ ...col, top }}><KineticText lines={lines} size={size} accentWords={accent} at={1} /></div>;

const Icons: React.FC = () => {
  const names = ['check', 'close', 'arrowRight', 'play', 'search', 'link', 'copy', 'code', 'lock', 'star', 'heart', 'bolt', 'globe', 'chat', 'user', 'mail'];
  return (
    <>
      {H(['Matte icon set'], 72, ['icon'], 0)}
      {names.map((n, i) => (
        <div key={n} style={{ position: 'absolute', left: 28 + (i % 4) * 216, top: 130 + Math.floor(i / 4) * 200 }}>
          <IconTile name={n} size={150} shape={i % 3 === 0 ? 'round' : 'square'} accent={i % 5 === 0} enterAt={2 + i * 2} pressAt={30 + i * 3} />
        </div>
      ))}
      <MatteBlack enterAt={10} style={{ left: 28, top: 960, width: 800, height: 230 }}>
        {['bell', 'sliders', 'download', 'sparkles', 'pulse'].map((n, i) => <div key={n} style={{ position: 'absolute', left: 36 + i * 150, top: 50 }}><IconTile name={n} size={120} shape="round" enterAt={14 + i * 3} pressAt={60 + i * 5} accent={i === 3} /></div>)}
      </MatteBlack>
    </>
  );
};

const Kit: React.FC = () => (
  <>
    {H(['Cards, meters, knobs'], 64, ['knobs'], 0)}
    <StatCard x={28} y={110} w={390} h={290} label="Revenue" value={33.2} prefix="$" suffix="B" decimals={1} icon="dollar" delta="13×" numberSize={96} enterAt={4} />
    <StatCard x={438} y={110} w={390} h={290} label="Staff" value={5300} format={(v) => Math.round(v).toLocaleString('en-US')} icon="user" numberSize={96} enterAt={10} />
    <Meter x={28} y={450} w={800} label="Capacity" value={0.72} enterAt={16} />
    <Meter x={28} y={570} w={800} label="Quality" value={0.91} enterAt={22} />
    <Knob x={268} y={700} size={320} value={0.68} valueText="68%" label="Level" enterAt={28} />
  </>
);

const Charts: React.FC = () => (
  <>
    {H(['Charts'], 72, [], 0)}
    <BarChart x={28} y={110} w={800} h={540} data={[{ label: 'Q1', value: 12 }, { label: 'Q2', value: 18 }, { label: 'Q3', value: 26 }, { label: 'Q4', value: 41 }]} highlight={3} format={(v) => `$${v}B`} enterAt={4} />
    <LineChart x={28} y={690} w={800} h={500} points={[8, 12, 10, 18, 22, 19, 31, 38]} labels={['Jan', 'Mar', 'May', 'Jul', 'Sep']} enterAt={14} />
  </>
);

const Media: React.FC = () => (
  <>
    {H(['Uploads adopt the style'], 64, ['adopt'], 0)}
    <MediaFrame src="media/sample-landscape.jpg" x={28} y={100} w={800} h={500} enterAt={4} source="Source: sample" sceneFrames={120} />
    <ScreenFrame src="media/sample-clip.mp4" variant="phone" x={28} y={640} w={340} h={600} enterAt={12} grade="matte" sceneFrames={120} />
    <LogoTile src="media/sample-logo.png" x={400} y={640} w={428} h={290} enterAt={18} />
    <Avatar x={420} y={970} size={200} initials="AI" enterAt={24} />
    <div style={{ position: 'absolute', left: 650, top: 1010 }}><Pill enterAt={30} accent style={{ fontSize: 32 }}>graded</Pill></div>
  </>
);

const Controls: React.FC = () => (
  <>
    {H(['Rows, switches, quotes'], 64, ['quotes'], 0)}
    <ListRow x={28} y={100} w={800} icon="bolt" title="Turbo mode" sub="Faster renders" enterAt={4} accent right={<UvGlossSwitch scale={1.7} toggleAt={40} />} />
    <ListRow x={28} y={270} w={800} icon="shield" title="Privacy" sub="Stays on device" enterAt={10} right={<UvHardwareSwitch scale={1.0} toggleAt={62} />} />
    <ListRow x={28} y={440} w={800} icon="bell" title="Alerts" sub="Daily summary" enterAt={16} right={<Pill accent style={{ fontSize: 32 }}>On</Pill>} />
    <Callout x={28} y={640} w={800} h={380} lines={['Every element,', 'one material.']} by="Matte Tactile" accentWords={['material.']} enterAt={22} />
    <div style={{ position: 'absolute', left: 140, top: 1060 }}><UvNeuButton label="Press me" scale={2.6} pressAt={80} /></div>
  </>
);

const Title: React.FC = () => (
  <>
    <div style={{ ...col, top: 190 }}><KineticText lines={['Matte Tactile']} size={112} accentWords={['Tactile']} at={2} /></div>
    <div style={{ position: 'absolute', left: 278, top: 470 }}><UvGlossSwitch scale={4} toggleAt={20} /></div>
    <div style={{ position: 'absolute', left: 176, top: 660 }}><UvHardwareSwitch scale={2.4} toggleAt={36} /></div>
    <div style={{ position: 'absolute', left: 162, top: 860 }}><UvNeuButton label="Press me" scale={2.8} pressAt={54} /></div>
  </>
);

export const StyleShowcase: React.FC = () => (
  <AccentContext.Provider value={{ accent: M.blue, neighbor: M.purple }}>
    <AbsoluteFill>
      <MatteBackground />
      <Scene from={0} dur={120}><Icons /></Scene>
      <Scene from={120} dur={120}><Kit /></Scene>
      <Scene from={240} dur={120}><Charts /></Scene>
      <Scene from={360} dur={120}><Media /></Scene>
      <Scene from={480} dur={113} exit={false}><Controls /></Scene>
      <Scene from={593} dur={127} enter={false} exit={false}><Title /></Scene>
      <PlateWipe at={584} dur={18} dir="left" />
      <MatteGrain />
    </AbsoluteFill>
  </AccentContext.Provider>
);
