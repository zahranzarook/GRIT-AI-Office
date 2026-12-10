## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SparklineThread } from "../lib/remocn/remocn/sparkline-thread";

const SparklineThreadScene = () => (
  <SparklineThread
    values={[20, 26, 24, 35, 34, 49, 56, 64, 77]}
    metric="+212%"
    label="weekly renders"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SparklineThread"
    component={SparklineThreadScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Data points pop in, a glowing thread draws through them and thickens into an area fill, then a bloom at the last point leads to the metric counting up with its label. Pass `values` (one number per point), `metric` and `label`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "values",
      type: "number[]",
      default: "DEFAULT_VALUES",
      description: "Data points along the line, in order.",
    },
    {
      name: "metric",
      type: "string",
      default: "\"+212%\"",
      description: "The stat that counts up, such as +212%.",
    },
    {
      name: "label",
      type: "string",
      default: "\"weekly renders\"",
      description: "Line under the metric.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between data points as they pop in.",
    },
    {
      name: "drawDuration",
      type: "number",
      default: "42",
      description: "Frames the thread takes to run through the points; the thickening and the landing follow it.",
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