## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { DominoRun } from "../lib/remocn/remocn/domino-run";

const DominoRunScene = () => <DominoRun count={13} value="10x" caption="Every push tips a bigger one." />;

export const RemotionRoot = () => (
  <Composition
    id="DominoRun"
    component={DominoRunScene}
    durationInFrames={330}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A row of dominoes, each taller than the one before, tips over one after another until the largest falls and the big value and caption fade in. Pass `count` (5 to 24) for the number of dominoes, plus `value` and `caption`. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "count",
      type: "number",
      default: "13",
      description: "Number of dominoes, from 5 to 24.",
    },
    {
      name: "value",
      type: "string",
      default: "\"10×\"",
      description: "The stat revealed when the last domino falls.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"Every push tips a bigger one.\"",
      description: "Caption under the stat.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the big value.",
    },
    {
      name: "stagger",
      type: "number",
      default: "1.2",
      description: "Frames between dominoes as the row appears.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color of the stat gradient.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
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
      description: "Light or dark palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
  ]}
/>