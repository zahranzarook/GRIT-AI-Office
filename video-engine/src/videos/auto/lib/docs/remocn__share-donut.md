## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ShareDonut } from "../lib/remocn/remocn/share-donut";

const ShareDonutScene = () => (
  <ShareDonut
    highlight={0}
    segments={[
      { label: "remocn", value: 38 },
      { label: "Kitebase", value: 24 },
      { label: "Lumen", value: 17 },
      { label: "Other", value: 21 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ShareDonut"
    component={ShareDonutScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A gradient donut sweeps around one segment after another, then the highlighted slice detaches, the rest dim, and its percentage counts up in the center. Pass `segments` (label and value) and `highlight`, the index of the hero slice. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "segments",
      type: "DonutSegment[]",
      default: "DEFAULT_SEGMENTS",
      description: "Slices of the donut, each with a label and value.",
    },
    {
      name: "highlight",
      type: "number",
      default: "0",
      description: "Index of the hero slice that gets the gradient.",
    },
    {
      name: "drawLength",
      type: "number",
      default: "52",
      description: "Frames for the ring to draw all the way round.",
    },
    {
      name: "thickness",
      type: "number",
      default: "12",
      description: "Ring thickness, in px at 720p.",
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
      default: "\"DM Sans\"",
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