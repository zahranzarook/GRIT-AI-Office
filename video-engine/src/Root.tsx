import React from 'react';
import { Composition } from 'remotion';
import { W, H, FPS } from './shared/theme';
// ── add one import pair + one <Composition> per video ──
import { UiverseClaude } from './videos/example-uiverse-claude/Video';
import { DURATION as D_EXAMPLE } from './videos/example-uiverse-claude/timing';

import { RosaParks } from './videos/rosa-parks/Video';
import { DURATION as D_ROSA } from './videos/rosa-parks/timing';
import { AutoEpisode } from './videos/auto/Video';
import { DURATION as D_AUTO } from './videos/auto/Video';
import autoEp from './videos/auto/episode.json';
const AW = (autoEp as any).width ?? W, AH = (autoEp as any).height ?? H;  // 1920×1080 when a horizontal video is asked for
import { MotionKit, MOTION_KIT_FRAMES } from './videos/motion-kit/MotionKit';
import { StyleShowcase, SHOWCASE_FRAMES } from './videos/style-showcase/Showcase';
import { ZEdit, ZEDIT_FRAMES } from './videos/zedit/ZEdit';
import { Studio, STUDIO_FRAMES, SD } from './videos/studio/Studio';
import { TalkHead, TALKHEAD_FRAMES } from './videos/talkhead/TalkHead';

export const Root: React.FC = () => (
  <>
    <Composition id="UiverseClaude" component={UiverseClaude} width={W} height={H} fps={FPS} durationInFrames={D_EXAMPLE} />
    <Composition id="RosaParks" component={RosaParks} width={W} height={H} fps={FPS} durationInFrames={D_ROSA} />
    <Composition id="AutoEpisode" component={AutoEpisode} width={AW} height={AH} fps={FPS} durationInFrames={D_AUTO} />
    <Composition id="MotionKit" component={MotionKit} width={W} height={H} fps={FPS} durationInFrames={MOTION_KIT_FRAMES} />
    <Composition id="StyleShowcase" component={StyleShowcase} width={W} height={H} fps={FPS} durationInFrames={SHOWCASE_FRAMES} />
    <Composition id="ZEdit" component={ZEdit} width={W} height={H} fps={FPS} durationInFrames={ZEDIT_FRAMES} />
    <Composition id="Studio" component={Studio} width={SD.w || W} height={SD.h || H} fps={FPS} durationInFrames={STUDIO_FRAMES} />
    <Composition id="TalkHead" component={TalkHead} width={1080} height={1920} fps={30} durationInFrames={TALKHEAD_FRAMES} />
  </>
);
