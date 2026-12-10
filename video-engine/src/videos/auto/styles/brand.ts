// The page/brand the video is made for (written into episode.json by the app). Empty = no brand name on screen.
import ep from '../episode.json';
const e: any = ep;
export const BRAND: string = String(e.brand || '').trim();
export const BRAND_UP: string = BRAND.toUpperCase();
export const BRAND_URL: string = String(e.url || '').trim();
export const BRAND_LOGO: string = String(e.logo || '').trim();  // a file under public/, e.g. brand/logo.png
// short form for signs and small labels
export const brandShort = (n = 14): string => (BRAND_UP.length <= n ? BRAND_UP : BRAND_UP.split(/\s+/).map(w => w[0]).join('').slice(0, n));
