// Matte Tactile design tokens — the house style from 2026-11-21 (replaces Liquid Glass).
// Material recipes come from three Uiverse.io elements (MIT): Shoh2008 / cowardly-catfish-27,
// elijahgummer / light-jellyfish-4, adamgiebl / good-mouse-67.
export const M = {
  // light matte canvas (neumorphic: surfaces share the canvas colour, depth comes from paired shadows)
  bg: '#e0e0e0', bgHi: '#eceef0', bgLo: '#d3d4d8',
  shadowDark: '#bcbcbc', shadowLight: '#ffffff', rim: 'rgb(206, 206, 206)',
  // text on light surfaces
  ink: '#2b2f36', inkSoft: '#4d4d4d', sub: '#6b717b',
  // matte black hardware surfaces (windows, panels)
  black: '#0d0d0d', plate: '#1b1c1c', onDark: '#F5F7FA', onDarkSub: '#A3ACB9',
  // accent options (pick ONE per video) — all readable on the light canvas
  blue: '#2F7BFF', purple: '#7C5CF0', teal: '#0A8FA8',
};
export const RAISED = `18px 18px 40px #b0b0b6, -18px -18px 40px ${M.shadowLight}, inset 1px 1px 2px rgba(255,255,255,0.9)`;
export const WELL = `inset 8px 8px 20px ${M.shadowDark}, inset -8px -8px 20px ${M.shadowLight}`;
export const PILL_WELL = `inset 3px 3px 8px ${M.shadowDark}, inset -3px -3px 8px ${M.shadowLight}`;
