## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MagnetLetters } from "../lib/remocn/remocn/magnet-letters";

const MagnetLettersScene = () => (
  <MagnetLetters before="Ship " wrongWord="someday" word="today" after="." />
);

export const RemotionRoot = () => (
  <Composition
    id="MagnetLetters"
    component={MagnetLettersScene}
    durationInFrames={510}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A sentence settles in, a horseshoe magnet sweeps across the wrong word and lines its scattered letters up, then repels it off the line. The sentence reflows and the right word drops in letter by letter before the magnet leaves. Pass `before`, `word`, `after` and `wrongWord`. It takes a `theme` prop and ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "before",
      type: "string",
      default: "\"Launch \"",
      description: "Text before the word that gets swapped. Keep the trailing space.",
    },
    {
      name: "word",
      type: "string",
      default: "\"videos\"",
      description: "The right word. It drops in once the wrong one is repelled.",
    },
    {
      name: "after",
      type: "string",
      default: "\", in code.\"",
      description: "Text after the swapped word.",
    },
    {
      name: "wrongWord",
      type: "string",
      default: "\"slides\"",
      description: "The wrong word the magnet pulls into line first, then repels.",
    },
    {
      name: "stagger",
      type: "number",
      default: "4",
      description: "Frames between letters of the right word dropping in.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Magnet body, landing ticks and the right word.",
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
      default: "\"Figtree\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark ground; the component ships both.",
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
  ]}
/>