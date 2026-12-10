// npx tsx scripts/dump_cues.ts src/videos/<folder> <slug>   → out/<slug>/cues.json  (used by mix.py and validate_cues.py)
import fs from 'fs';
import path from 'path';
const [dir, slug] = process.argv.slice(2);
(async () => {
  const m = await import(path.resolve(dir, 'timing.ts'));
  fs.mkdirSync(`out/${slug}`, { recursive: true });
  fs.writeFileSync(`out/${slug}/cues.json`, JSON.stringify({ duration: m.DURATION, cues: m.CUES }, null, 1));
  console.log(`out/${slug}/cues.json`, m.CUES.length, 'cues,', m.DURATION, 'frames');
})();
