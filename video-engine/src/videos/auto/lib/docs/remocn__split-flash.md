## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SplitFlash } from "../lib/remocn/remocn/split-flash";

const SplitFlashScene = () => (
  <SplitFlash
    time="1:12.408"
    delta="−0.412"
    flashLabel="Fastest lap"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SplitFlash"
    component={SplitFlashScene}
    durationInFrames={192}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A lap clock runs with rolling tenths while an accent sector line draws under it. When the line is crossed the clock freezes on its final time, the line shoots up into a full-width purple band that blinks once, and the delta slides down from under it. Pass `time` as m:ss.mmm, plus `delta`, `label` and `flashLabel`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "time",
      type: "string",
      default: "\"1:12.408\"",
      description: "The time the clock freezes on, `m:ss.mmm`. Anything else is shown static.",
    },
    {
      name: "delta",
      type: "string",
      default: "\"−0.412\"",
      description: "Delta that drops in under the frozen time. Pass \"\" to hide.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Lap time\"",
      description: "Small label above the clock while it runs.",
    },
    {
      name: "flashLabel",
      type: "string",
      default: "\"Fastest lap\"",
      description: "Label once the clock freezes.",
    },
    {
      name: "freezeAt",
      type: "number",
      default: "42",
      description: "Frame the clock freezes on the final time.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Colour of the sector line and the live marker.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "scale",
      type: "number",
      default: "1",
      description: "Size of the foreground around the frame's center; the background stays put.",
    },
    {
      name: "delay",
      type: "number",
      default: "0",
      description: "Frames to hold the first frame before anything moves.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier; 1 is the designed pace.",
    },
  ]}
/>