## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MovesUp } from "../lib/remocn/remocn/moves-up";

const MovesUpScene = () => (
  <MovesUp
    items={["Captions", "Voiceover", "Vertical cuts", "Brand kits", "Templates"]}
    shipped="live"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="MovesUp"
    component={MovesUpScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The first three `items` settle under the Now, Next and Later labels at descending sizes. Every item past the third then advances the queue: the current Now item gets a `shipped` tag and exits upward while the others move up and enlarge. Pass five or more `items` to see movement; timing adapts to the composition length, and 152 frames is the uncompressed length for five items. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "items",
      type: "string[]",
      default: "DEFAULT_ITEMS",
      description: "Roadmap items in order; the first three show, the rest queue behind them.",
    },
    {
      name: "labels",
      type: "[string, string, string]",
      default: "[\"Now\", \"Next\", \"Later\"]",
      description: "Three row labels, for the current, next and later rows.",
    },
    {
      name: "shipped",
      type: "string",
      default: "\"shipped\"",
      description: "Tag shown beside an item as it ships.",
    },
    {
      name: "hold",
      type: "number",
      default: "22",
      description: "Frames the first three rows hold before the first item ships.",
    },
    {
      name: "interval",
      type: "number",
      default: "66",
      description: "Frames between one item shipping and the next.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the Now label and the shipped tag.",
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