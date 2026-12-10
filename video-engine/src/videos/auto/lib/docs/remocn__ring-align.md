## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RingAlign } from "../lib/remocn/remocn/ring-align";

const RingAlignScene = () => <RingAlign word="Aligned." rings={6} />;

export const RemotionRoot = () => (
  <Composition
    id="RingAlign"
    component={RingAlignScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Rings of dots spin from offset angles and lock one by one, outer ring first, each with a small settle. Once the last ring locks, a bright beam sweeps through the aligned channel and leaves your `word` filled in a gradient. Pass `word` and `rings` (3 to 9). Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"Aligned.\"",
      description: "Word revealed in the channel once every slot lines up.",
    },
    {
      name: "rings",
      type: "number",
      default: "6",
      description: "Number of concentric rings, from 3 to 9.",
    },
    {
      name: "stagger",
      type: "number",
      default: "8",
      description: "Frames between rings locking into place, outermost first.",
    },
    {
      name: "dotSize",
      type: "number",
      default: "3.1",
      description: "Radius of the ring dots, in pixels at 720p.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the period at the end of the word.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink. Also colors the ring dots.",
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
      description: "Typeface for the word. Load the font in your project first.",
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