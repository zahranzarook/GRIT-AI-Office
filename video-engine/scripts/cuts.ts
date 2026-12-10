// Prints the AutoEpisode cut table (scene id, first frame, length) — Greenday uses it to test-render each scene.
import { buildCuts } from '../src/shared/cutTiming';
import ep from '../src/videos/auto/episode.json';
import tj from '../src/videos/auto/voice.timings.json';
const E = ep as any;
const TT = buildCuts(tj as any, E.scenes.map(({ id, s, w, beat }: any) => ({ id, s, w, beat })));
console.log('CUTS ' + JSON.stringify(TT.scenes.map((s: any) => ({ id: s.id, from: s.from, dur: s.dur }))));
