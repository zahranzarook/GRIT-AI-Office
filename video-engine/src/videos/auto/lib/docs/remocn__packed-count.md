## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PackedCount } from "../lib/remocn/remocn/packed-count";

const PackedCountScene = () => <PackedCount value={41900} from={120} label="replays on a single launch clip" />;

export const RemotionRoot = () => (
  <Composition
    id="PackedCount"
    component={PackedCountScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Digits rise out of a mask as the counter climbs from a small start, packing tight and gaining a place each time a new digit joins. A caption slides in above at the start, and once the count lands a blue fill sweeps across the figure digit by digit. Pass `value`, `from` and `label`; `accent` recolors the fill. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "41900",
      description: "The number the count lands on.",
    },
    {
      name: "from",
      type: "number",
      default: "120",
      description: "Starting number the count climbs from.",
    },
    {
      name: "countLength",
      type: "number",
      default: "64",
      description: "Frames the count takes to climb to its value; the fill sweep follows it.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"\"",
      description: "Text before the number.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"\"",
      description: "Text after the number.",
    },
    {
      name: "label",
      type: "string",
      default: "\"replays on a single launch clip\"",
      description: "Caption above the number.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the final fill sweep; defaults to a sky blue.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage background color; overrides the theme ground.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Figtree\"",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>