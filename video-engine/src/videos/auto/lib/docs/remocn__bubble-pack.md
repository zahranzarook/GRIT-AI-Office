## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BubblePack } from "../lib/remocn/remocn/bubble-pack";

const BubblePackScene = () => (
  <BubblePack
    highlight={0}
    items={[
      { label: "Launch videos", value: 420 },
      { label: "Demos", value: 180 },
      { label: "Changelogs", value: 150 },
      { label: "Tutorials", value: 70 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="BubblePack"
    component={BubblePackScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Category bubbles pop in and pack together; the highlighted one swells into a large gradient bubble while its value counts up. Pass `items` (label and value, up to 16) and `highlight`, the index of the hero item. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "items",
      type: "BubbleItem[]",
      default: "DEFAULT_ITEMS",
      description: "Up to 16 categories; bubble area follows value.",
    },
    {
      name: "highlight",
      type: "number",
      default: "0",
      description: "Index in items of the bubble that grows into the hero.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between bubbles as they pop in.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the hero number.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the hero element.",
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
      default: "\"Bricolage Grotesque\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      description: "Dark or light palette.",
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
      description: "Playback multiplier.",
    },
  ]}
/>