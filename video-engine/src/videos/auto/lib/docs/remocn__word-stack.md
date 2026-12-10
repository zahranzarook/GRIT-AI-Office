In Remotion, Word Stack pushes five to seven caps words up one at a time into a tight poster stack, and the last word turns into a serif gradient italic. Use it for a manifesto or tagline beat that builds into a poster.

## Good to know

- Length: 99 frames of motion at 30 fps (198 at 60 fps) with the default props. That is the minimum for its `Sequence`; add your own hold on top. The Usage example below is a 60 fps composition, so the numbers it hands to Remotion (`durationInFrames`, `Sequence` lengths) are doubled. The component's own props counted in frames stay in 30 fps frames at any frame rate, see [Frame rate](/docs/getting-started/installation#frame-rate).
- Installs: `remotion` from npm, plus the remocn helpers `frame-rate`, `timeline`. The shadcn CLI copies the source into your project.
- The letters are drawn from glyph outlines built into the file, so there is no font to load.

## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { WordStack } from "../lib/remocn/remocn/word-stack";

const WordStackScene = () => (
  <WordStack words={["Write", "it", "once", "ship", "it", "everywhere"]} />
);

export const RemotionRoot = () => (
  <Composition
    id="WordStack"
    component={WordStackScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each word pushes in from below on its own beat, and the earlier words in the stack shift up and out to make room. The last word swaps to a serif italic with a gradient sheen that slowly drifts while the poster holds. Pass `words` as a list of short words; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "words",
      type: "string[]",
      description: "Words pushed into the stack in order; the last one turns serif italic.",
    },
    {
      name: "beat",
      type: "number",
      default: "17",
      description: "Frames between one word pushing in and the next.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color mixed into the closing word's gradient.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
  ]}
/>