## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FourierSum } from "../lib/remocn/remocn/fourier-sum";

const FourierSumScene = () => (
  <FourierSum harmonics={[1, 3, 5, 7, 9]} title="Many parts. One signal." />
);

export const RemotionRoot = () => (
  <Composition
    id="FourierSum"
    component={FourierSumScene}
    durationInFrames={350}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Rows of sine waves draw in one by one. They then merge in order into a summed wave while a running "1× + 3× + 5×" caption builds, and the `title` fades in below. Pass `harmonics` (odd numbers give a square wave), `title` and `periods`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "harmonics",
      type: "number[]",
      default: "[1, 3, 5, 7, 9]",
      description: "Harmonic numbers to draw, one wave each. Odd numbers build a square wave.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Many parts. One signal.\"",
      description: "Caption shown after the waves merge.",
    },
    {
      name: "periods",
      type: "number",
      default: "2",
      description: "How many wave periods fit across the width.",
    },
    {
      name: "stagger",
      type: "number",
      default: "11",
      description: "Frames between harmonics folding into the sum.",
    },
    {
      name: "waveFill",
      type: "boolean",
      default: "true",
      description: "Tinted area under the final wave.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the row labels.",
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
      default: "\"Newsreader\"",
      description: "Typeface for the title. Load the font in your project first.",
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
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships dark and light.",
    },
  ]}
/>