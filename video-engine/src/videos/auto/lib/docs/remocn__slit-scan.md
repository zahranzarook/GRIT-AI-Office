## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SlitScan } from "../lib/remocn/remocn/slit-scan";

const SlitScanScene = () => (
  <SlitScan word="Faster." caption="First render in 1.8s, down from 4.7s" />
);

export const RemotionRoot = () => (
  <Composition
    id="SlitScan"
    component={SlitScanScene}
    durationInFrames={250}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A word streaks through vertical fluted slices and resolves into clean type, then a caption with a stat fades in under it. Pass `word`, `caption` and `slices`; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"Faster.\"",
      description: "The word that resolves from the scan.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"First render in 1.8s, down from 4.7s\"",
      description: "Stat line under the word.",
    },
    {
      name: "slices",
      type: "number",
      default: "120",
      description: "Number of vertical slices in the scan.",
    },
    {
      name: "trail",
      type: "number",
      default: "34",
      description: "Frames the farthest slice lags behind the word at the start.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the word.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour (any CSS colour).",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color of the settled word; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the fluted ground; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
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
      description: "Colour scheme; ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier; above 1 plays faster.",
    },
  ]}
/>