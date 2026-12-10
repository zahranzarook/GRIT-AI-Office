// node scripts/stills.mjs <CompositionId> <frame,frame,...> <outDir>   — one bundle, many stills
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import path from 'path'; import fs from 'fs';
import { findChrome } from './_chrome.mjs';
const [,, comp, framesArg, outDir] = process.argv;
const frames = framesArg.split(',').map(Number);
const browserExecutable = findChrome();
const serveUrl = await bundle({ entryPoint: path.resolve('src/index.ts') });
const composition = await selectComposition({ serveUrl, id: comp, browserExecutable });
fs.mkdirSync(outDir, { recursive: true });
for (const f of frames) {
  await renderStill({ composition, serveUrl, frame: f, output: `${outDir}/f${String(f).padStart(4, '0')}.png`, browserExecutable, imageFormat: 'png', chromiumOptions: { gl: 'angle' } });
  console.log('still', f);
}
