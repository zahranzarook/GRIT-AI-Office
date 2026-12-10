import { Easing } from 'remotion';
export const W = 1080, H = 1920, FPS = 30;
// Safe zone: 220 top, 380 bottom, 160 right, 64 left
export const SAFE = { top: 220, bottom: 380, right: 160, left: 64 };
export const SAFE_W = W - SAFE.left - SAFE.right; // 856
export const SAFE_H = H - SAFE.top - SAFE.bottom; // 1320
export const C = {
  base: '#0A0F1E', base2: '#070B16', charcoal: '#14161C', white: '#F5F7FA', grey: '#A3ACB9',
  blue: '#2F7BFF', purple: '#8B5CF6', cyan: '#22D3EE',
};
export const FONT = '"SF Pro Display", "Inter Display", Inter, "Noto Sans Sinhala", system-ui, sans-serif';
export const EASE = Easing.bezier(0.22, 1, 0.36, 1);
export const SPRING_NOBOUNCE = { damping: 200 };
export const SPRING_GLASS = { damping: 18, stiffness: 140 }; // plates, pills, controls (name is historical)
// type scale (px) for 1080x1920
export const T = { hero: 112, head: 76, sub: 44, label: 34, num: 200 };
