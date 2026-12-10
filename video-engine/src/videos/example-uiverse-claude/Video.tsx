// REFERENCE IMPLEMENTATION of the Matte Tactile style (11 scenes, 57 s). Copy this folder as the starting point for a new video; replace scenes, timing frames and copy.
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { AccentContext } from '../../shared/Accent';
import { KineticText } from '../../shared/KineticText';
import { Counter } from '../../shared/Counter';
import { Cursor } from '../../shared/Cursor';
import { Scene } from '../../shared/Scene';
import { SfxTrack, Voice } from '../../shared/Audio';
import { M, MatteBackground, MatteGrain, Plate, Well, Pill, MatteWindow, MatteBlack, UvGlossSwitch, UvHardwareSwitch, UvNeuButton } from '../../shared/matte';
import { EASE, FONT } from '../../shared/theme';
import { TT, CUES, HK, PROMPT_PRESS, PK, PASTE, BD, RS, LIC, PAID, CTA_PRESS } from './timing';

const ACCENT = M.blue; // one accent colour (matches the blue end of the glossy switch)
const L = (id: string, i: number, frac = 0) => TT.rel(id, i, frac);
const col: React.CSSProperties = { position: 'absolute', left: 28, width: 800 };
const sub = (size = 40): React.CSSProperties => ({ fontFamily: FONT, fontSize: size, fontWeight: 500, color: M.sub, textAlign: 'center', lineHeight: 1.25 });
const clampI = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: EASE });
const commas = (v: number) => Math.round(v).toLocaleString('en-US');
const H = (lines: string[], size: number, accent: string[] = [], top = 100, at = 1, color = M.ink, weight = 700) => (
  <div style={{ ...col, top }}><KineticText lines={lines} size={size} at={at} accentWords={accent} color={color} weight={weight} /></div>
);
const rise = (f: number, at: number): React.CSSProperties => { const o = clampI(f, at, at + 14); return { opacity: o, transform: `translateY(${(1 - o) * 30}px)` }; };

// 1 ── hook: the three controls on the bare matte canvas (their native habitat)
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      {H(['Every switch & button', 'in this video is FREE'], 64, ['FREE'], 70, 2)}
      <div style={{ position: 'absolute', left: 278, top: 330, ...rise(f, 8) }}><UvGlossSwitch scale={4} toggleAt={HK.g} /></div>
      <div style={{ position: 'absolute', left: 176, top: 520, ...rise(f, 14) }}><UvHardwareSwitch scale={2.4} toggleAt={HK.h} /></div>
      <div style={{ position: 'absolute', left: 162, top: 720, ...rise(f, 20) }}><UvNeuButton label="Press me" scale={2.8} pressAt={HK.b} /></div>
    </>
  );
};

// 2 ── library
const Library: React.FC = () => (
  <>
    {H(['Uiverse.io'], 112, ['Uiverse.io'], 50, 1)}
    <div style={{ ...col, top: 230 }}><KineticText lines={['Their words: “largest', 'open-source UI library”']} size={44} weight={500} color={M.sub} at={10} /></div>
    <Plate enterAt={8} style={{ left: 38, top: 470, width: 780, height: 420 }}>
      <div style={{ position: 'absolute', top: 70, width: '100%' }}><Counter to={3000} format={commas} suffix="+" start={6} dur={24} size={168} color={ACCENT} /></div>
      <div style={{ ...sub(42), position: 'absolute', top: 290, width: '100%' }}>UI elements</div>
    </Plate>
    <div style={{ ...col, top: 950, display: 'flex', justifyContent: 'center', gap: 18 }}>
      <Pill enterAt={L('library', 1, 0.55)}>Open source</Pill>
      <Pill enterAt={L('library', 2, 0.35)} accent>MIT licensed</Pill>
    </div>
  </>
);

// 3 ── the prompt (illustration) with the neumorphic Copy button
const Prompt: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <>
      {H(['Ready-made prompt'], 64, ['prompt'], 20, 1)}
      <MatteWindow title="Uiverse · element prompt" x={28} y={140} w={800} h={1000} enterAt={4}>
        <div style={{ position: 'absolute', left: 30, top: 30, width: 740, fontSize: 38, fontWeight: 600, color: M.onDark, lineHeight: 1.3 }}>Add this UI element from Uiverse.io to my project.</div>
        {[['Code', L('prompt', 3, 0.5)], ['Creator credit', L('prompt', 3, 0.68)], ['Instructions', L('prompt', 3, 0.88)]].map(([t, at], i) => (
          <div key={t as string} style={{ position: 'absolute', left: 30, top: 190 + i * 100, ...rise(f, at as number) }}>
            <Pill tone="dark" accent={i === 1} style={{ fontSize: 42, padding: '14px 34px' }}>{t as string}</Pill>
          </div>
        ))}
        {[640, 560, 440].map((w, i) => <div key={i} style={{ position: 'absolute', left: 30, top: 520 + i * 40, width: w, height: 16, borderRadius: 8, background: 'rgba(255,255,255,0.12)' }} />)}
        <div style={{ position: 'absolute', left: 30, top: 700 }}><UvNeuButton label="Copy prompt" scale={2.4} pressAt={PROMPT_PRESS} /></div>
      </MatteWindow>
      <Cursor path={[{ x: 640, y: 1120, f: 0 }, { x: 300, y: 1000, f: PROMPT_PRESS - 2 }]} clicks={[PROMPT_PRESS]} />
    </>
  );
};

// 4 ── the three picks, each control on a raised plate
const Picks: React.FC = () => {
  const rows = [
    { y: 120, e: PK.e1, name: 'Glossy toggle', by: 'Shoh2008' },
    { y: 450, e: PK.e2, name: 'Hardware switch', by: 'elijahgummer' },
    { y: 780, e: PK.e3, name: 'Soft neumorphic button', by: 'adamgiebl' },
  ];
  return (
    <>
      {H(['I picked three'], 72, ['three'], 10, 1)}
      {rows.map((r, i) => (
        <Plate key={i} enterAt={r.e} style={{ left: 38, top: r.y, width: 780, height: 300 }}>
          {i === 0 && <div style={{ position: 'absolute', left: 262, top: 56 }}><UvGlossSwitch scale={3.4} toggleAt={r.e + 14} /></div>}
          {i === 1 && <div style={{ position: 'absolute', left: 159, top: 52 }}><UvHardwareSwitch scale={2.2} toggleAt={r.e + 14} /></div>}
          {i === 2 && <div style={{ position: 'absolute', left: 162, top: 40 }}><UvNeuButton label="Press me" scale={2.4} pressAt={r.e + 14} /></div>}
          <div style={{ position: 'absolute', left: 36, right: 36, bottom: 22, display: 'flex', justifyContent: 'space-between', alignItems: 'center', fontFamily: FONT }}>
            <div style={{ fontSize: 36, fontWeight: 600, color: M.ink }}>{r.name}</div>
            <Pill enterAt={r.e + 6} accent style={{ fontSize: 32, padding: '6px 20px' }}>by {r.by}</Pill>
          </div>
        </Plate>
      ))}
    </>
  );
};

// 5 ── paste into Claude (typed prompt + neumorphic Send)
const MSG = 'Add this UI element from Uiverse.io';
const Paste: React.FC = () => {
  const f = useCurrentFrame();
  const typed = Math.max(0, Math.min(MSG.length, Math.floor((f - PASTE.start) * PASTE.rate)));
  return (
    <>
      {H(['Pasted into Claude'], 64, ['Claude'], 30, 1)}
      <MatteBlack enterAt={4} style={{ left: 38, top: 200, width: 780, height: 560 }}>
        <div style={{ position: 'absolute', left: 36, top: 30, fontFamily: FONT, fontSize: 32, color: M.onDarkSub, fontWeight: 500 }}>Claude</div>
        <div style={{ position: 'absolute', left: 36, right: 36, top: 100, fontFamily: FONT, fontSize: 44, fontWeight: 500, color: M.onDark, lineHeight: 1.3 }}>
          {typed > 0 ? MSG.slice(0, typed) : ' '}{typed < MSG.length && <span style={{ display: 'inline-block', width: 4, height: 46, background: ACCENT, verticalAlign: 'middle', marginLeft: 4 }} />}
        </div>
        <div style={{ position: 'absolute', left: 200, top: 400 }}><UvNeuButton label="Send" scale={2} pressAt={PASTE.press} /></div>
      </MatteBlack>
      <Cursor path={[{ x: 640, y: 860, f: 0 }, { x: 400, y: 680, f: PASTE.press - 2 }]} clicks={[PASTE.press]} />
    </>
  );
};

// 6 ── Claude builds it: matte window, hardware switches flip to green
const Build: React.FC = () => {
  const f = useCurrentFrame();
  const rows = [
    { t: 'HTML + CSS → React', s: 'plain code, now components', at: BD[0] },
    { t: 'Creator credit kept', s: 'MIT comment on top', at: BD[1] },
    { t: 'Dropped into Remotion', s: 'ready to render', at: BD[2] },
  ];
  return (
    <>
      {H(['Claude builds it'], 72, ['builds'], 20, 1)}
      <MatteWindow title="Claude · Remotion project" x={28} y={150} w={800} h={900} enterAt={4}>
        {rows.map((r, i) => (
          <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: 20 + i * 238, height: 214, borderBottom: i < 2 ? '1px solid rgba(255,255,255,0.07)' : 'none', ...rise(f, 8 + i * 6) }}>
            <div style={{ position: 'absolute', left: 40, top: 16, fontFamily: FONT }}>
              <div style={{ fontSize: 46, fontWeight: 700, color: M.onDark }}>{r.t}</div>
              <div style={{ fontSize: 34, fontWeight: 500, color: M.onDarkSub, marginTop: 2 }}>{r.s}</div>
            </div>
            <div style={{ position: 'absolute', left: 40, top: 142 }}><UvHardwareSwitch scale={1.1} toggleAt={r.at} /></div>
          </div>
        ))}
      </MatteWindow>
    </>
  );
};

// 7 ── result: three engraved rows (wells) with glossy switches
const Result: React.FC = () => {
  const rows = [
    { n: 3, l: 'prompts', s: RS[0] }, { n: 3, l: 'components', s: RS[1] }, { n: 0, l: 'hand-written CSS', s: RS[2] },
  ];
  return (
    <>
      {H(['The result'], 72, ['result'], 20, 1)}
      <Well enterAt={4} style={{ left: 38, top: 170, width: 780, height: 780 }}>
        {rows.map((r, i) => (
          <div key={i} style={{ position: 'absolute', left: 0, right: 0, top: 40 + i * 240, height: 200 }}>
            <div style={{ position: 'absolute', left: 50, top: 14, width: 150 }}><Counter from={0} to={r.n} start={r.s} dur={14} size={150} color={M.ink} /></div>
            <div style={{ position: 'absolute', left: 240, top: 54, width: 300, fontFamily: FONT, fontSize: 42, fontWeight: 600, color: M.inkSoft, lineHeight: 1.2 }}>{r.l}</div>
            <div style={{ position: 'absolute', left: 610, top: 74 }}><UvGlossSwitch scale={1.4} toggleAt={r.s + 24} /></div>
          </div>
        ))}
      </Well>
    </>
  );
};

// 8 ── the trick
const Trick: React.FC = () => {
  const f = useCurrentFrame();
  const rows = [
    { t: 'Free open-source design', at: L('trick', 8, 0.18), a: false },
    { t: '+ AI that writes code', at: L('trick', 8, 0.5), a: false },
    { t: '= Working UI', at: L('trick', 8, 0.78), a: true },
  ];
  return (
    <>
      {H(["That's the trick"], 76, ['trick'], 70, 1)}
      <Plate enterAt={8} style={{ left: 38, top: 280, width: 780, height: 640 }}>
        {rows.map((r, i) => (
          <div key={i} style={{ position: 'absolute', left: 40, right: 40, top: 40 + i * 190, height: 150, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, borderRadius: 75, fontFamily: FONT, fontSize: 46, fontWeight: 700,
            background: M.bg, border: `2px solid ${M.rim}`, boxShadow: 'inset 6px 6px 14px #bcbcbc, inset -6px -6px 14px #ffffff', color: r.a ? ACCENT : M.inkSoft, ...rise(f, r.at) }}>
            {r.a && <span style={{ width: 18, height: 18, borderRadius: 9, background: ACCENT, boxShadow: `0 0 8px 3px ${ACCENT}` }} />}{r.t}
          </div>
        ))}
      </Plate>
    </>
  );
};

// 9 ── keep the credit (glossy switch flips on)
const License: React.FC = () => (
  <>
    {H(["Keep the", "creator's credit"], 80, ['credit'], 60, 1)}
    <Plate enterAt={8} style={{ left: 38, top: 400, width: 780, height: 460 }}>
      <div style={{ ...sub(40), position: 'absolute', top: 50, width: '100%' }}>Credit the creator</div>
      <div style={{ position: 'absolute', left: 262, top: 150 }}><UvGlossSwitch scale={3.4} toggleAt={LIC} /></div>
      <div style={{ position: 'absolute', top: 330, width: '100%', display: 'flex', justifyContent: 'center' }}><Pill enterAt={LIC + 16} accent style={{ fontSize: 40 }}>MIT license</Pill></div>
    </Plate>
  </>
);

// 10 ── free vs paid (green LED = free, red LED = not free)
const Paid: React.FC = () => (
  <>
    <MatteBlack enterAt={4} style={{ left: 38, top: 150, width: 780, height: 340 }}>
      <div style={{ position: 'absolute', left: 40, top: 36, fontFamily: FONT, fontSize: 60, fontWeight: 700, color: M.onDark }}>Uiverse</div>
      <div style={{ position: 'absolute', right: 40, top: 46 }}><Pill tone="dark" accent enterAt={PAID.on + 10} style={{ fontSize: 40 }}>Free</Pill></div>
      <div style={{ position: 'absolute', left: 243, top: 190 }}><UvHardwareSwitch scale={1.4} toggleAt={PAID.on} /></div>
    </MatteBlack>
    <MatteBlack enterAt={PAID.e2} style={{ left: 38, top: 540, width: 780, height: 340 }}>
      <div style={{ position: 'absolute', left: 40, top: 36, fontFamily: FONT, fontSize: 60, fontWeight: 700, color: M.onDark }}>Claude Code</div>
      <div style={{ position: 'absolute', left: 40, top: 120 }}><Pill tone="dark" enterAt={PAID.e2 + 12} style={{ fontSize: 36 }}>Paid plan or API account</Pill></div>
      <div style={{ position: 'absolute', left: 243, top: 210 }}><UvHardwareSwitch scale={1.4} /></div>
    </MatteBlack>
  </>
);

// 11 ── CTA with the neumorphic Follow button
const Cta: React.FC = () => (
  <>
    {H(['Follow for more', 'AI tool tricks'], 84, ['tricks'], 120, 2)}
    <Plate enterAt={8} style={{ left: 108, top: 440, width: 640, height: 330 }}>
      <div style={{ position: 'absolute', left: 35, top: 78 }}><UvNeuButton label="Follow" scale={3} pressAt={CTA_PRESS} /></div>
    </Plate>
    <div style={{ ...col, top: 830, display: 'flex', justifyContent: 'center' }}><Pill enterAt={36} style={{ fontSize: 40, padding: '14px 34px' }}>Links in description</Pill></div>
    <Cursor path={[{ x: 700, y: 900, f: 12 }, { x: 440, y: 600, f: CTA_PRESS - 2 }]} clicks={[CTA_PRESS]} />
  </>
);

export const UiverseClaude: React.FC = () => {
  const S = (id: string) => TT.scenes.find((s) => s.id === id)!;
  const sc = (id: string, el: React.ReactNode, extra: object = {}) => <Scene key={id} from={S(id).from} dur={S(id).dur} {...extra}>{el}</Scene>;
  return (
    <AccentContext.Provider value={{ accent: ACCENT, neighbor: M.purple }}>
      <AbsoluteFill>
        <MatteBackground />
        {sc('hook', <Hook />)}
        {sc('library', <Library />)}
        {sc('prompt', <Prompt />)}
        {sc('picks', <Picks />)}
        {sc('paste', <Paste />)}
        {sc('build', <Build />)}
        {sc('result', <Result />)}
        {sc('trick', <Trick />)}
        {sc('license', <License />)}
        {sc('paid', <Paid />)}
        {sc('cta', <Cta />, { exit: false })}
        <MatteGrain />
        <Voice file="uiverse-claude.wav" />
        <SfxTrack cues={CUES} />
      </AbsoluteFill>
    </AccentContext.Provider>
  );
};
