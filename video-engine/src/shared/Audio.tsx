import React from 'react';
import { Audio, Sequence, staticFile } from 'remotion';
import { Cue, SFX_LEN, FPS } from './timing';
export const SfxTrack: React.FC<{ cues: Cue[] }> = ({ cues }) => (
  <>{cues.map((c, i) => (
    <Sequence key={i} from={Math.max(0, c.frame)} durationInFrames={Math.ceil(SFX_LEN[c.file] * FPS) + 3} layout="none">
      <Audio src={staticFile(`sfx/${c.file}.wav`)} volume={c.volume} />
    </Sequence>
  ))}</>
);
export const Voice: React.FC<{ file: string }> = ({ file }) => <Audio src={staticFile(`voice/${file}`)} volume={1} />;
