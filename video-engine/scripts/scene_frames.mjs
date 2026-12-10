// node scripts/scene_frames.mjs src/videos/<folder> [fraction=0.72]  → comma list of one frame per scene (default 72% through each scene)
import fs from 'fs';
const dir = process.argv[2], frac = parseFloat(process.argv[3] || '0.72');
const t = JSON.parse(fs.readFileSync(dir + '/voice.timings.json'));
const src = fs.readFileSync(dir + '/timing.ts', 'utf8');
const defs = [...src.matchAll(/\{ id: '(\w+)', s: (\d+)/g)].map((m) => ({ id: m[1], s: +m[2] }));
const total = Math.ceil(t.duration * 30) + 15;
const from = defs.map((d, k) => (k === 0 ? 0 : Math.round(t.sentences[d.s].start * 30)));
console.log(defs.map((d, k) => Math.round(from[k] + ((k < defs.length - 1 ? from[k + 1] : total) - from[k]) * frac)).join(','));
