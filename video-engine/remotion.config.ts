import { Config } from '@remotion/cli/config';
import fs from 'fs';
import os from 'os';

// Use a locally installed headless Chrome when one exists (sandbox: /opt/pw-browsers); otherwise Remotion downloads its own.
const findChrome = (): string | undefined => {
  if (process.env.BROWSER_EXECUTABLE && fs.existsSync(process.env.BROWSER_EXECUTABLE)) return process.env.BROWSER_EXECUTABLE;
  const root = '/opt/pw-browsers';
  if (fs.existsSync(root)) {
    for (const d of fs.readdirSync(root)) {
      const p = `${root}/${d}/chrome-headless-shell-linux64/chrome-headless-shell`;
      if (fs.existsSync(p)) return p;
    }
  }
  return undefined;
};
const chrome = findChrome();
if (chrome) Config.setBrowserExecutable(chrome);
Config.setConcurrency(Math.max(1, Math.floor(os.cpus().length / 2)));
Config.setVideoImageFormat('jpeg');
Config.setJpegQuality(92);
Config.setCodec('h264');
Config.setPixelFormat('yuv420p');
Config.setChromiumOpenGlRenderer('angle');
