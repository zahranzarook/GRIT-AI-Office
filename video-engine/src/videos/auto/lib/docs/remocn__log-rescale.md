## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LogRescale } from "../lib/remocn/remocn/log-rescale";

const LogRescaleScene = () => (
  <LogRescale
    title="remocn renders per year"
    data={[
      { label: "2023", value: 4800 },
      { label: "2024", value: 18000 },
      { label: "2025", value: 96000 },
      { label: "2026", value: 2400000 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="LogRescale"
    component={LogRescaleScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Bars rise on a linear axis where only the last one is visible, then the axis morphs to a log scale, the smaller bars grow into view, and their values label in. Pass `data` (label and value per bar), `accentIndex` for the hero bar (defaults to the largest), and a `title`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "data",
      type: "LogRescaleDatum[]",
      default: "DEFAULT_DATA",
      description: "Bars to plot, in order, with a label and value each.",
    },
    {
      name: "accentIndex",
      type: "number",
      description: "Index of the hero bar; defaults to the largest value.",
    },
    {
      name: "title",
      type: "string",
      default: "\"remocn renders per year\"",
      description: "Small heading over the chart.",
    },
    {
      name: "linearLabel",
      type: "string",
      default: "\"Linear\"",
      description: "Scale tag shown before the chart rescales.",
    },
    {
      name: "logLabel",
      type: "string",
      default: "\"Log\"",
      description: "Scale tag shown after the chart rescales.",
    },
    {
      name: "morphAt",
      type: "number",
      default: "64",
      description: "Frame at which the axis starts morphing from linear to log.",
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
      default: "\"Hanken Grotesk\"",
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