## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ActivityRings } from "../lib/remocn/remocn/activity-rings";

const ActivityRingsScene = () => (
  <ActivityRings
    title="This quarter"
    rings={[
      { label: "Renders", value: 2400, goal: 1.2 },
      { label: "Templates", value: 64, goal: 1.1 },
      { label: "Hours saved", value: 420, unit: "h", goal: 1.05 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ActivityRings"
    component={ActivityRingsScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Three concentric rings fill clockwise one after another, snap closed, then lap past their goal with a check mark while the labels count up beside them. Pass `rings` (label, value, optional unit, and a `goal` fraction such as 1.14) and a `title`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "rings",
      type: "ActivityRing[]",
      default: "DEFAULT_RINGS",
      description: "Up to three rings, outermost first.",
    },
    {
      name: "title",
      type: "string",
      default: "\"This month\"",
      description: "Small heading above the readouts.",
    },
    {
      name: "goalLabel",
      type: "string",
      default: "\"of goal\"",
      description: "Text after the over-goal percentage on each readout.",
    },
    {
      name: "fill",
      type: "number",
      default: "42",
      description: "Frames the outer ring takes to close; inner rings follow 4 frames apart.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the outer hero ring.",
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