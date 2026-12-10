// Surface tone: every matte surface tells its children whether it is light (canvas, plates, wells) or dark (matte black plates/windows).
// Text, icons, pills and counters read the tone and pick the right ink + letterpress/emboss automatically.
import { createContext, useContext } from 'react';
export type Tone = 'light' | 'dark';
export const ToneContext = createContext<Tone>('light');
export const useTone = () => useContext(ToneContext);
export const TONE = {
  light: { ink: '#2b2f36', soft: '#4d4d4d', sub: '#6b717b' },
  dark: { ink: '#F5F7FA', soft: '#d5dae1', sub: '#A3ACB9' },
};
// Letterpress: text looks pressed into the surface (light edge below on light surfaces, dark edge above on dark ones).
export const letterpress = (tone: Tone) =>
  tone === 'dark' ? '0 -1px 0 rgba(0,0,0,0.7), 0 1px 0 rgba(255,255,255,0.10)' : '0 1px 0 rgba(255,255,255,0.95), 0 -1px 0 rgba(0,0,0,0.13)';
