## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PressStat } from "../lib/remocn/remocn/press-stat";

const PressStatScene = () => (
  <PressStat before="Edit time down" value={73} suffix="%" />
);

export const RemotionRoot = () => (
  <Composition
    id="PressStat"
    component={PressStatScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The caption rises in letter by letter, then presses open to make room while the figure inflates and counts from `from` up to `value`. Pass `before`, `value` and `suffix`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "before",
      type: "string",
      default: "\"Edit time down\"",
      description: "Caption shown before the figure.",
    },
    {
      name: "value",
      type: "number",
      default: "73",
      description: "Final number the figure counts up to.",
    },
    {
      name: "from",
      type: "number",
      default: "0",
      description: "Number the count starts from.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"\"",
      description: "Text drawn before the number.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"%\"",
      description: "Text drawn after the number, such as a percent sign.",
    },
    {
      name: "pressAt",
      type: "number",
      default: "30",
      description: "Frame at which the number presses in and starts counting.",
    },
    {
      name: "countLength",
      type: "number",
      default: "42",
      description: "Frames the count takes to reach the value.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color for highlights and small marks.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override. Pass \"transparent\" to composite over other layers.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"IBM Plex Mono\"",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color theme, \"dark\" or \"light\".",
    },
  ]}
/>