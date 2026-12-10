## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SplitWord } from "../lib/remocn/remocn/split-word";

const SplitWordScene = () => <SplitWord word="Now" insert="Available" accent="#3B5BFD" />;

export const RemotionRoot = () => (
  <Composition
    id="SplitWord"
    component={SplitWordScene}
    durationInFrames={252}
    fps={60}
    width={1280}
    height={720}
  />
);
```

`word` rises in letter by letter, a hairline cuts through its middle, and the two halves slide apart to open an aurora-gradient band where `insert` sits. The halves then settle back with a small offset. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"Now\"",
      description: "The huge word that gets split open.",
    },
    {
      name: "insert",
      type: "string",
      default: "\"Available\"",
      description: "The word revealed inside the gap.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between letters as the word rises in.",
    },
    {
      name: "hold",
      type: "number",
      default: "14",
      description: "Frames the slit stays wide open before it settles.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the hairline cut.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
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