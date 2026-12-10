## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RadialBars } from "../lib/remocn/remocn/radial-bars";

const RadialBarsScene = () => (
  <RadialBars values={[8, 14, 22, 40, 90, 64, 30, 18]} value="2.4M" label="renders in the peak hour" />
);

export const RemotionRoot = () => (
  <Composition
    id="RadialBars"
    component={RadialBarsScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Bars grow around the dial in a sweep, the peak group is picked out with a bracket and a soft glow, and the center figure counts up under its label. Pass `values` (one bar each), `highlight`, `value`, `label` and `ticks`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "values",
      type: "number[]",
      default: "DEFAULT_VALUES",
      description: "Bar heights around the dial, one entry per bar.",
    },
    {
      name: "highlight",
      type: "number",
      description: "Index of the bar at the center of the focused group. Defaults to the peak.",
    },
    {
      name: "value",
      type: "string",
      default: "\"2.4M\"",
      description: "Center figure, as text.",
    },
    {
      name: "label",
      type: "string",
      default: "\"renders in the peak hour\"",
      description: "Caption under the center figure.",
    },
    {
      name: "ticks",
      type: "string[]",
      default: "[\"00:00\", \"06:00\", \"12:00\", \"18:00\"]",
      description: "Labels spaced evenly around the dial.",
    },
    {
      name: "sweep",
      type: "number",
      default: "54",
      description: "Frames for the bars to sweep in around the dial.",
    },
    {
      name: "group",
      type: "number",
      default: "5",
      description: "Number of bars in the highlighted group.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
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