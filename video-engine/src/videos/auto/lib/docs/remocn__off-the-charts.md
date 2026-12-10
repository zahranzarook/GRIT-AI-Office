## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { OffTheCharts } from "../lib/remocn/remocn/off-the-charts";

const OffTheChartsScene = () => (
  <OffTheCharts
    target={100}
    caption="of the Q4 target"
    data={[
      { label: "Q1", value: 58 },
      { label: "Q2", value: 74 },
      { label: "Q3", value: 86 },
      { label: "Q4", value: 260 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="OffTheCharts"
    component={OffTheChartsScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Quarterly bars climb against a dashed target line inside a framed axis; the last bar presses against the ceiling, snaps through it, and the overshoot value slams in with its caption. Pass `data`, `target`, and `max` (the axis ceiling), with `unit`, `value` and `caption` for the text. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "data",
      type: "OffTheChartsDatum[]",
      default: "DEFAULT_DATA",
      description: "Bars to plot, in order, with a label and value each.",
    },
    {
      name: "accentIndex",
      type: "number",
      description: "Index of the bar that breaks out; defaults to the last.",
    },
    {
      name: "target",
      type: "number",
      default: "100",
      description: "Value where the dashed target line sits.",
    },
    {
      name: "max",
      type: "number",
      default: "150",
      description: "Value at the top of the framed axis.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"%\"",
      description: "Unit appended to values.",
    },
    {
      name: "targetLabel",
      type: "string",
      default: "\"Target\"",
      description: "Label on the target line.",
    },
    {
      name: "value",
      type: "string",
      description: "Hero text; defaults to the accent bar value plus unit.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"of the Q4 target\"",
      description: "Line under the hero value.",
    },
    {
      name: "push",
      type: "number",
      default: "26",
      description: "Frames the highlighted bar climbs and presses on the frame before it breaks through.",
    },
    {
      name: "radius",
      type: "number",
      default: "4",
      description: "Corner radius of the bars, in pixels at 720p.",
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