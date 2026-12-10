## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ChordRing } from "../lib/remocn/remocn/chord-ring";

const ChordRingScene = () => (
  <ChordRing
    segments={["Acme", "Kitebase", "Lumen", "Fernway", "Quarry", "Orbitly"]}
    brandIndex={0}
    caption="Connects to everything"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ChordRing"
    component={ChordRingScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Ring segments grow in around a glowing center, then curved chords draw between them, with the `brandIndex` segment linked to every other one in the accent color. At the end the ring dims and the `caption` lands in the center. Pass up to 12 `segments` names (a segment named "remocn" renders as the Remocn logo) and a `caption`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "segments",
      type: "string[]",
      default: "DEFAULT_SEGMENTS",
      description: "Names around the ring. Up to 12 are used.",
    },
    {
      name: "brandIndex",
      type: "number",
      default: "0",
      description: "Index of the segment that links to all the others.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"Connects to everything\"",
      description: "Line shown in the center at the end.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2.2",
      description: "Frames between chords as they draw.",
    },
    {
      name: "thickness",
      type: "number",
      default: "10",
      description: "Thickness of the ring segments, in pixels at 720p.",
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
      description: "Color of the brand segment chords.",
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
      description: "Typeface for the names around the ring. Load the font in your project first.",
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
      description: "Color scheme. Ships dark and light.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>