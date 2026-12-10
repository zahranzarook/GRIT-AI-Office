## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { NotYet } from "../lib/remocn/remocn/not-yet";

const NotYetScene = () => (
  <NotYet
    lines={["It can’t write your script.", "It can’t pick your music."]}
    word="Yet."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="NotYet"
    component={NotYetScene}
    durationInFrames={340}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each line builds word by word and finishes with the accent `word` (Yet. by default). The next line then pushes in beneath it while earlier lines shrink and dim above a thin rule, so the newest line is always the largest. Pass `lines` and optionally a different `word`. Timing compresses to fit the composition; 173 frames is the uncompressed length of the three defaults. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "lines",
      type: "string[]",
      default: "DEFAULT_LINES",
      description: "Lines of text; each one is followed by the accent word.",
    },
    {
      name: "word",
      type: "string",
      default: "\"Yet.\"",
      description: "Accent word appended to every line.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color; overrides the theme accent.",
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
      default: "\"Golos Text\"",
      description: "Typeface for the lines. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the lines.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between words as a line builds.",
    },
    {
      name: "scale",
      type: "number",
      default: "1",
      description: "Size of the text block around the frame's center; the background stays put.",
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
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>