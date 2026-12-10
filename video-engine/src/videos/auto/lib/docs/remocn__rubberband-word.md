## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RubberbandWord } from "../lib/remocn/remocn/rubberband-word";

const RubberbandWordScene = () => (
  <RubberbandWord word="stretch" snapWord="deliver" />
);

export const RemotionRoot = () => (
  <Composition
    id="RubberbandWord"
    component={RubberbandWordScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A cursor reaches in, grabs the last letter of `word` and pulls it out on a taffy band while the letters spread and squash. On release the word snaps back, overshoots, and swaps to `snapWord`, closing with an accent period. Pass `word` and `snapWord`. It takes a `theme` prop and ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"tension\"",
      description: "The word the cursor grabs by its last letter.",
    },
    {
      name: "snapWord",
      type: "string",
      default: "\"release\"",
      description: "What the word becomes on the snap. Empty keeps the word and only accents it.",
    },
    {
      name: "period",
      type: "boolean",
      default: "true",
      description: "Close the final word with an accent period.",
    },
    {
      name: "hold",
      type: "number",
      default: "8",
      description: "Frames the stretched word holds before it snaps back.",
    },
    {
      name: "stretch",
      type: "number",
      default: "1",
      description: "How far the cursor pulls the last letter; 1 is a fifth of the frame width.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the pulled letter and the closing period.",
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
      description: "Light or dark ground; the component ships both.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>