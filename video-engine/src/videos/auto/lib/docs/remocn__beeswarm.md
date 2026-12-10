## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { Beeswarm } from "../lib/remocn/remocn/beeswarm";

const BeeswarmScene = () => (
  <Beeswarm
    count={200}
    domain={[0, 14]}
    axisLabel="launch videos shipped per quarter"
    totalLabel="200 teams"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="Beeswarm"
    component={BeeswarmScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A pour of dots falls onto an axis as one grey swarm, then splits into a before group and an after group that slide to their medians and label themselves. Pass `before` and `after` as groups (label, median, spread), `count` of dots, and the axis `domain` and `axisLabel`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "before",
      type: "BeeswarmGroup",
      default: "DEFAULT_BEFORE",
      description: "Starting group with a label, median and spread.",
    },
    {
      name: "after",
      type: "BeeswarmGroup",
      default: "DEFAULT_AFTER",
      description: "Improved group with a label, median and spread.",
    },
    {
      name: "count",
      type: "number",
      default: "200",
      description: "Number of dots in the swarm.",
    },
    {
      name: "domain",
      type: "[number, number]",
      default: "[0, 14]",
      description: "Axis range as a minimum and maximum.",
    },
    {
      name: "tickStep",
      type: "number",
      default: "2",
      description: "Spacing between axis ticks.",
    },
    {
      name: "axisLabel",
      type: "string",
      default: "\"launch videos shipped per quarter\"",
      description: "Caption under the axis.",
    },
    {
      name: "totalLabel",
      type: "string",
      default: "\"200 teams\"",
      description: "Label on the full swarm before it splits.",
    },
    {
      name: "split",
      type: "number",
      default: "32",
      description: "Frames each dot takes to cross from the mixed swarm to its group.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the two median numbers.",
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
      default: "\"DM Sans\"",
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