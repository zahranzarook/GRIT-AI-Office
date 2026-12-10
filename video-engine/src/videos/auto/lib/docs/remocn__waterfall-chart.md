## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { WaterfallChart } from "../lib/remocn/remocn/waterfall-chart";

const WaterfallChartScene = () => (
  <WaterfallChart
    title="Net revenue, Q3"
    start={{ label: "Start", value: 52 }}
    steps={[
      { label: "Churn", value: -7 },
      { label: "New", value: 24 },
      { label: "Expansion", value: 12 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="WaterfallChart"
    component={WaterfallChartScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A starting column is set, then each step floats up or down as a green gain or red loss, and the total rises last in gradient while its value counts up. Pass `start`, `steps` (label and signed value), `totalLabel` and `title`; use `format` to control how numbers print. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "start",
      type: "WaterfallStep",
      default: "DEFAULT_START",
      description: "The opening column, with a label and value.",
    },
    {
      name: "steps",
      type: "WaterfallStep[]",
      default: "DEFAULT_STEPS",
      description: "Changes applied in order; negative values step down.",
    },
    {
      name: "totalLabel",
      type: "string",
      default: "\"MRR\"",
      description: "Label on the final total column.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Net revenue, Q3\"",
      description: "Small heading over the chart.",
    },
    {
      name: "format",
      type: "(value: number) => string",
      default: "defaultFormat",
      description: "Turns a number into display text, such as $84k.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Instrument Sans\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "grow",
      type: "number",
      default: "15",
      description: "Frames each step bar takes to grow.",
    },
    {
      name: "radius",
      type: "number",
      default: "2",
      description: "Corner radius of the bars, in px at 720p.",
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