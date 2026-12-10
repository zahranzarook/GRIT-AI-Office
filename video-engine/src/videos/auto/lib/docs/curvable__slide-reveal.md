Import: import { SlideReveal, SlideRevealDefaults } from '<lib>/curvable/components/slide-reveal';
Spread SlideRevealDefaults and override what you need.

Props:
text: string;
  primary: string;              // accent (born color)
  lightMode: boolean;
  fontFamily: string;
  fontSize: number;
  fontWeight: number;
  letterSpacing: number;
  wordGap: number;
  totalFrames: number;
  exitX: number;
  exitY: number;
  bezierP1x: number;
  bezierP1y: number;
  bezierP2x: number;
  bezierP2y: number;
  wordEntranceFrames: number;
  wordEntranceBlur: number;
  wordEntranceY: number;
  wordEntranceP1x: number;
  wordEntranceP1y: number;
  wordEntranceP2x: number;
  wordEntranceP2y: number;
  accentEnabled: boolean;
  accentHoldFrames: number;
  accentFadeFrames: number;
  startDelayFrames: number;
  holdFrames: number;
  loop: boolean;