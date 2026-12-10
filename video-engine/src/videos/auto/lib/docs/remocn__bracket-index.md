## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BracketIndex } from "../lib/remocn/remocn/bracket-index";

const BracketIndexScene = () => (
  <BracketIndex
    prefix="Motion for"
    words={["launches", "changelogs", "demos"]}
    product="remocn"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="BracketIndex"
    component={BracketIndexScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A prefix phrase sits on screen while brackets open around the first word and roll through each next word, then close around the product name as the prefix steps aside. Pass `prefix`, `words` and `product`; each extra word adds 38 frames. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "prefix",
      type: "string",
      default: "\"Motion for\"",
      description: "Text set before the brackets; it steps aside for the product.",
    },
    {
      name: "words",
      type: "string[]",
      default: "[\"launches\", \"changelogs\", \"demos\"]",
      description: "Words indexed inside the brackets, in order.",
    },
    {
      name: "product",
      type: "string",
      default: "\"remocn\"",
      description: "Final word the brackets close on.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour for the mark and highlights; any CSS colour.",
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
      default: "\"Manrope\"",
      description: "Typeface for the indexed words. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the indexed words.",
    },
    {
      name: "hold",
      type: "number",
      default: "22",
      description: "Frames each word holds in the brackets before the next rolls in.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      description: "Dark or light palette and ground.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
  ]}
/>