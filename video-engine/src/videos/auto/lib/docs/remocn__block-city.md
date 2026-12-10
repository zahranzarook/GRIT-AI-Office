## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BlockCity } from "../lib/remocn/remocn/block-city";

const BlockCityScene = () => (
  <BlockCity value={340} prefix="+" suffix="%" caption="renders" />
);

export const RemotionRoot = () => (
  <Composition
    id="BlockCity"
    component={BlockCityScene}
    durationInFrames={500}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A camera flies low over a grid of blocks that rise like a city, then cranes up into a front view where the tallest tower is lit and the stat counts up beside it. Pass `value`, `prefix`, `suffix` and `caption` for the number, and `data` (one number per column) to shape the skyline. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "340",
      description: "Hero number, counted up on the accent block.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"+\"",
      description: "Text before the number, such as a plus sign.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"%\"",
      description: "Text after the number, such as a percent sign.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"renders\"",
      description: "Muted word after the number.",
    },
    {
      name: "data",
      type: "number[]",
      description: "Optional dataset: one value per column, left to right (any scale).",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the hero number.",
    },
    {
      name: "countUp",
      type: "number",
      default: "40",
      description: "Frames the hero number takes to count up.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the hero tower and number.",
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
      default: "\"Sora\"",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette.",
    },
  ]}
/>