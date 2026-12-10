## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { UnitGrid } from "../lib/remocn/remocn/unit-grid";

const UnitGridScene = () => (
  <UnitGrid total={100} highlighted={33} caption="1 in 3 teams ship weekly" />
);

export const RemotionRoot = () => (
  <Composition
    id="UnitGrid"
    component={UnitGridScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Dots fade in across the grid, then the highlighted dots flip to the accent color in a sweeping order while the stat line and caption come in. Pass `total`, `highlighted` and `caption`; a total of 100 lays out as ten by ten, and it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "total",
      type: "number",
      default: "100",
      description: "Number of dots in the grid.",
    },
    {
      name: "highlighted",
      type: "number",
      default: "33",
      description: "How many dots light up.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"1 in 3 teams ship weekly\"",
      description: "Line shown under the stat.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "flip",
      type: "number",
      default: "10",
      description: "Frames each highlighted unit takes to flip.",
    },
    {
      name: "dotSize",
      type: "number",
      default: "0.34",
      description: "Unit radius as a share of the grid pitch.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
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
      description: "Background fill; pass \"transparent\" to drop it.",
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
      description: "Color theme, \"dark\" or \"light\".",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>