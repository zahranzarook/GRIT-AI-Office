// What a scene written by Greenday (Gemini) gets, and the safety net around it.
// A generated scene is one file in ./gen exporting `Scene: React.FC<GenProps>`. It fills the whole 1080 × 1920 frame.
import React from 'react';
import { getInputProps, staticFile } from 'remotion';

export type GenWord = { w: string; f: number };
export type GenProps = {
  dur: number;            // frames this scene lasts (30 fps)
  k: number;              // frame inside the scene where the key word is heard — land the main motion here
  say: string;            // the sentence the narrator says during this scene
  words: GenWord[];       // every spoken word and the frame (inside the scene) it is heard
  bg: string; ink: string; sub: string; accent: string; font: string;   // the brand look
  img: (name: string) => string | undefined;   // a picture from the reel folder by its name/keyword, ready for <Img src>
};

export const SAFE_BOX = { left: 64, top: 220, right: 920, bottom: 1540 }; // keep text inside this box (platform UI covers the rest)

// strictGen (set only by the test-still pass) makes a broken scene fail loudly so it can be fixed or dropped.
const strict = (() => { try { return Boolean((getInputProps() as any)?.strictGen); } catch { return false; } })();

export class GenBoundary extends React.Component<{ fallback: React.ReactNode; children: React.ReactNode }, { bad: boolean }> {
  state = { bad: false };
  static getDerivedStateFromError() { return { bad: true }; }
  componentDidCatch(e: unknown) { if (strict) throw e; }
  render() { return this.state.bad ? this.props.fallback : this.props.children; }
}

export const imageLookup = (images: { name: string; src: string }[]) => (name: string) => {
  const n = (name || '').toLowerCase().replace(/\.(jpe?g|png|webp)$/, '');
  const hit = images.find((i) => i.name === n) ?? images.find((i) => i.name.includes(n) || n.includes(i.name));
  return hit ? staticFile(hit.src) : undefined;
};

// Library components are built for a 1280 × 720 stage. LibStage gives them that stage, scaled and centred in the
// vertical frame, with the brand font wired into the CSS variables they read.
export const LibStage: React.FC<{ scale?: number; top?: number; width?: number; height?: number; font?: string;
  style?: React.CSSProperties; children: React.ReactNode }> = ({ scale = 1, top = 600, width = 1280, height = 720, font, style, children }) => {
  const vars = font ? { ['--font-geist-sans' as any]: font, ['--font-geist-mono' as any]: font, ['--font-sans' as any]: font,
    ['--font-mono' as any]: font, fontFamily: font } : {};
  return (
    <div style={{ position: 'absolute', left: (1080 - width * scale) / 2, top, width, height, transform: `scale(${scale})`,
      transformOrigin: '0 0', overflow: 'hidden', ...vars, ...style }}>
      <div style={{ position: 'relative', width, height }}>{children}</div>
    </div>
  );
};
