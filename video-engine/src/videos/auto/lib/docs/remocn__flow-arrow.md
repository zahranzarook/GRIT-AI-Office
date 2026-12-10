## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FlowArrow } from "../lib/remocn/remocn/flow-arrow";

const FlowArrowScene = () => <FlowArrow metric="3×" label="faster growth" />;

export const RemotionRoot = () => (
  <Composition
    id="FlowArrow"
    component={FlowArrowScene}
    durationInFrames={310}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Dotted particles stream into a zigzag arrow that climbs diagonally, then a gradient sweep lands the metric and its label. Pass `metric` (for example 3x) and `label`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "metric",
      type: "string",
      default: "\"3×\"",
      description: "The big number or multiplier that lands.",
    },
    {
      name: "label",
      type: "string",
      default: "\"faster growth\"",
      description: "Short phrase under the metric.",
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
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the metric.",
    },
    {
      name: "flight",
      type: "number",
      default: "32",
      description: "Frames each dot takes to fly into the arrow; the metric lands after the last one.",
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