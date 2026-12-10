## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { NameGloss } from "../lib/remocn/remocn/name-gloss";

const NameGlossScene = () => (
  <NameGloss
    parts={[
      { word: "Brand", gloss: "Your colors, your type, your logo." },
      { word: "kit", gloss: "Packed into every scene you install." },
    ]}
    why="So every film looks like yours."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="NameGloss"
    component={NameGlossScene}
    durationInFrames={340}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The name words rise in the middle as one phrase, then glide apart into columns across the top. Under each one its gloss builds word by word, and the `why` sentence resolves last in the accent color. Pass `parts` as `{ word, gloss }` pairs, usually two or three, and a closing `why`. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "parts",
      type: "{ word: string; gloss: string }[]",
      default: "DEFAULT_PARTS",
      description: "Name words, each with the gloss shown beneath its column.",
    },
    {
      name: "why",
      type: "string",
      default: "DEFAULT_WHY",
      description: "Closing sentence in the accent color.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between words as a gloss writes in.",
    },
    {
      name: "hold",
      type: "number",
      default: "42",
      description: "Frames held on the finished card; the glosses space out to fit the rest.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the closing sentence.",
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
      default: "\"Geologica\"",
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