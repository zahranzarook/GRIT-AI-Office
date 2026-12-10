## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CrosshairLock } from "../lib/remocn/remocn/crosshair-lock";

const CrosshairLockScene = () => (
  <CrosshairLock x={0.7} y={0.94} label="Peak" value="2.4k/min" />
);

export const RemotionRoot = () => (
  <Composition
    id="CrosshairLock"
    component={CrosshairLockScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Two crosshair lines slide across a dot plot and lock onto a point with a ring, then a leader line pops out a label and value. Set the target with `x` and `y` (0 to 1 across the plot) and the callout with `label` and `value`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "x",
      type: "number",
      default: "0.7",
      description: "Horizontal position of the locked point, from 0 to 1.",
    },
    {
      name: "y",
      type: "number",
      default: "0.94",
      description: "Vertical position of the locked point, from 0 to 1.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Peak\"",
      description: "Small name above the callout value.",
    },
    {
      name: "value",
      type: "string",
      default: "\"2.4k/min\"",
      description: "The callout text, such as 2.4k/min.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the callout value.",
    },
    {
      name: "slide",
      type: "number",
      default: "26",
      description: "Frames the crosshair takes to glide onto the peak.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the hero element.",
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
      default: "\"Space Grotesk\"",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier.",
    },
  ]}
/>