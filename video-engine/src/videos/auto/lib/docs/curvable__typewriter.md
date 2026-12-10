Import: import { Typewriter, TypewriterDefaults } from '<lib>/curvable/components/typewriter';
Spread TypewriterDefaults and override what you need.

Props:
text: string;
  primary: string;
  lightMode: boolean;
  fontFamily: string;
  fontSize: number;
  fontWeight: number;
  letterSpacing: number;
  framesPerChar: number;
  fadeFrames: number;
  fadeMode: FadeMode;
  caretShape: CaretShape;
  caretWidth: number;
  caretBlockWidth: number;
  caretHeightRatio: number;
  caretBlockHeightRatio: number;
  caretBlockOpacity: number;
  caretGap: number;
  caretBlinkHz: number;
  startDelayFrames: number;
  holdFrames: number;
  loop: boolean;