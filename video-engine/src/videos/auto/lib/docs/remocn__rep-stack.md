## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RepStack } from "../lib/remocn/remocn/rep-stack";

const RepStackScene = () => <RepStack word="AGAIN." reps={6} accent="#3B5BFD" />;

export const RemotionRoot = () => (
  <Composition
    id="RepStack"
    component={RepStackScene}
    durationInFrames={192}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A reel of outlined copies of the word runs upward through a cap-height gate, braking, and the last copy settles into it as a cutout of the dusk band. The echoes above and below dim back. Pass `word` (one short word, trailing punctuation takes the accent) and `reps` for the number of copies; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"AGAIN.\"",
      description: "One short word, set in caps. Trailing punctuation takes the accent.",
    },
    {
      name: "reps",
      type: "number",
      default: "6",
      description: "How many rows run through the gate before the last one locks.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the trailing punctuation.",
    },
    {
      name: "runLength",
      type: "number",
      default: "42",
      description: "Frames the reel of copies runs before it brakes into the gate.",
    },
    {
      name: "ink",
      type: "string",
      description: "Color of the outlined copies; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Archivo Narrow\"",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark ground; ships both.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
  ]}
/>