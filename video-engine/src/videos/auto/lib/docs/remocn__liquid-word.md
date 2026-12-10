## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LiquidWord } from "../lib/remocn/remocn/liquid-word";

const LiquidWordScene = () => <LiquidWord from="idea" to="product" />;

export const RemotionRoot = () => (
  <Composition
    id="LiquidWord"
    component={LiquidWordScene}
    durationInFrames={290}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The `from` word holds, then melts under a swirl gradient, sags, drips and slumps into one pool. The `to` word rises out of the pool letter by letter from the center, and the liquid sets into solid ink. Pass `from` and `to` for your own words. It takes a `theme` prop and ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "from",
      type: "string",
      default: "\"draft\"",
      description: "The word that melts.",
    },
    {
      name: "to",
      type: "string",
      default: "\"shipped\"",
      description: "The word that re-forms out of the pool, crisp and kerned.",
    },
    {
      name: "meltAt",
      type: "number",
      default: "12",
      description: "Frame the first word starts to melt; the rest of the timeline follows.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between letters of the new word rising out of the pool.",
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
      default: "\"Sora\"",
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
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "accent",
      type: "string",
      description: "Kept for API parity; the liquid uses its own gradient palette.",
    },
  ]}
/>