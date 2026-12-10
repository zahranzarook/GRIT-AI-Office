## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ChartMorph } from "../lib/remocn/remocn/chart-morph";

const ChartMorphScene = () => (
  <ChartMorph
    suffix="k"
    caption="renders in May"
    data={[
      { label: "Jan", value: 12 },
      { label: "Feb", value: 18 },
      { label: "Mar", value: 23 },
      { label: "Apr", value: 31 },
      { label: "May", value: 46 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ChartMorph"
    component={ChartMorphScene}
    durationInFrames={364}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A segmented ring unrolls into a stacked bar, the segments tip upright into columns, and the columns collapse into a line chart with an area fill that ends on the last value. Pass `data` (label and value per point), `suffix` for the unit, and `caption` for the line under the value. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "data",
      type: "ChartMorphDatum[]",
      default: "DEFAULT_DATA",
      description: "Points to plot, in order; the last one is the hero value.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"k\"",
      description: "Unit appended to the final value.",
    },
    {
      name: "caption",
      type: "string",
      description: "Line under the value; defaults to renders in the last label.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between bars as they tip up out of the stack.",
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
      default: "\"Manrope\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the final value.",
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
  ]}
/>