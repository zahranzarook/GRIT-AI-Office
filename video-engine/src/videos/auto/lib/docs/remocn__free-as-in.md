## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FreeAsIn } from "../lib/remocn/remocn/free-as-in";

const FreeAsInScene = () => <FreeAsIn word="Free" glosses={["as in beer.", "as in speech.", "as in no seats.", "as in yours."]} />;

export const RemotionRoot = () => (
  <Composition
    id="FreeAsIn"
    component={FreeAsInScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A big word fades in on the left, then a series of short glosses slide in one at a time beside it, each pushing the previous gloss up and dimming it; the last gloss lands in the accent color. Pass `word` and a `glosses` array. The gloss pacing stretches to fill the composition, so give it about 150 frames.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"Free\"",
      description: "The big headline word.",
    },
    {
      name: "glosses",
      type: "string[]",
      default: "DEFAULT_GLOSSES",
      description: "Short lines that follow the word; the last one is highlighted.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the last gloss; defaults to the theme accent.",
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
      default: "\"Albert Sans\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the big word.",
    },
    {
      name: "hold",
      type: "number",
      default: "46",
      description: "Frames the last gloss holds before the end; the glosses before it share the rest.",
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