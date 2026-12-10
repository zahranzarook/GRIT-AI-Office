
const {bundle} = require('@remotion/bundler');
const {renderStill, selectComposition} = require('@remotion/renderer');
const path = require('path');
(async () => {
  const [outDir, framesJson, browser] = process.argv.slice(2);
  const frames = JSON.parse(framesJson);
  const serveUrl = await bundle({entryPoint: path.resolve('src/index.ts')});
  const inputProps = {strictGen: true};
  const opts = browser ? {browserExecutable: browser} : {};
  const composition = await selectComposition({serveUrl, id: 'AutoEpisode', inputProps, ...opts});
  const result = {};
  for (const [id, frame] of Object.entries(frames)) {
    try {
      await renderStill({serveUrl, composition, frame, inputProps, output: path.join(outDir, id + '.jpg'), imageFormat: 'jpeg',
                         jpegQuality: 70, scale: 0.5, timeoutInMilliseconds: 60000, ...opts});
      result[id] = 'ok';
    } catch (e) { result[id] = String((e && e.message) || e).slice(0, 600); }
  }
  console.log('STILLS_RESULT ' + JSON.stringify(result));
})().catch((e) => { console.log('STILLS_FATAL ' + String((e && e.message) || e).slice(0, 1500)); process.exit(1); });
