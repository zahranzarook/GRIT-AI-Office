import fs from 'fs';
export function findChrome() {
  if (process.env.BROWSER_EXECUTABLE && fs.existsSync(process.env.BROWSER_EXECUTABLE)) return process.env.BROWSER_EXECUTABLE;
  const root = '/opt/pw-browsers';
  if (fs.existsSync(root)) for (const d of fs.readdirSync(root)) { const p = `${root}/${d}/chrome-headless-shell-linux64/chrome-headless-shell`; if (fs.existsSync(p)) return p; }
  return undefined; // let Remotion download its own
}
