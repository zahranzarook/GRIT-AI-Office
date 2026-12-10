Import: import { CascadingText, CascadingTextDefaults } from '<lib>/curvable/components/cascading-text';
Spread CascadingTextDefaults and override what you need.

Props:
primary: string;
  text: string;
  padding: number;
  // 0 = no fade (word stays at primary throughout); otherwise the fade
  // duration in seconds. The fade always starts at COLOR_FADE_DELAY after
  // each word's tEnter.
  fadeDuration: number;
  // false = multi-step zoom (each word past `zoomAfterWord` fires its own
  // discrete zoom beat); true = a single continuous zoom curve where all
  // contributions overlap their full entrance.
  oneZoom: boolean;
  // false = dark mode (default): black bg, white resting text. true = light
  // mode: light bg, dark resting text. Accent color is the user's `primary`
  // in both modes.
  lightMode: boolean;