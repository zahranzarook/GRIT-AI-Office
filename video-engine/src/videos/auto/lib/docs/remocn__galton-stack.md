## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { GaltonStack } from "../lib/remocn/remocn/galton-stack";

const GaltonStackScene = () => (
  <GaltonStack count={260} label="95% of renders under 2s" markerLabel="2s" />
);

export const RemotionRoot = () => (
  <Composition
    id="GaltonStack"
    component={GaltonStackScene}
    durationInFrames={350}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Dots fall through a field of pegs into bins and stack into a bell curve, then the camera settles on a marker line and the label lands. Pass `count` of dots, `marker` (0 to 1 across the bins) and its `markerLabel`, plus a `label` for the claim. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "count",
      type: "number",
      default: "260",
      description: "Number of falling dots, from 20 to 600.",
    },
    {
      name: "marker",
      type: "number",
      default: "0.733",
      description: "Marker position across the bins, from 0 to 1.",
    },
    {
      name: "label",
      type: "string",
      default: "\"95% of renders under 2s\"",
      description: "Claim shown with the marker.",
    },
    {
      name: "markerLabel",
      type: "string",
      default: "\"2s\"",
      description: "Short tag on the marker line.",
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
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the big figure in the label.",
    },
    {
      name: "pourLength",
      type: "number",
      default: "50",
      description: "Frames over which the balls are released; the marker lands after the last one settles.",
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