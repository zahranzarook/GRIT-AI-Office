## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { DotSort } from "../lib/remocn/remocn/dot-sort";

const DotSortScene = () => (
  <DotSort
    highlight={0}
    groups={[
      { label: "remocn", value: 41 },
      { label: "Kitebase", value: 23 },
      { label: "Lumen", value: 17 },
      { label: "Other", value: 19 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="DotSort"
    component={DotSortScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Four hundred dots start in a cloud, then sort into rows by group; the highlighted row gets the gradient, the rest dim, and its percentage and caption land. Pass `groups` (label and value) and `highlight`, the index of the hero group. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "groups",
      type: "DotSortGroup[]",
      default: "DEFAULT_GROUPS",
      description: "Groups the dots sort into, each with a label and value.",
    },
    {
      name: "highlight",
      type: "number",
      default: "0",
      description: "Index of the hero group.",
    },
    {
      name: "caption",
      type: "string",
      description: "Line under the percentage; defaults to a choose line.",
    },
    {
      name: "verb",
      type: "string",
      default: "\"choose\"",
      description: "Word before the hero group's name in the default caption.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      default: "\"Instrument Sans\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fly",
      type: "number",
      default: "28",
      description: "Frames each dot takes to fly into its row.",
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