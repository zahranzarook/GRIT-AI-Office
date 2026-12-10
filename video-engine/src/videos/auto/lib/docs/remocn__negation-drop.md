## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { NegationDrop } from "../lib/remocn/remocn/negation-drop";

const NegationDropScene = () => (
  <NegationDrop
    lines={["You can’t animate.", "You don’t have a team.", "It isn’t done."]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="NegationDrop"
    component={NegationDropScene}
    durationInFrames={270}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Condensed all-caps lines rise in one after another. Then, line by line, the first contraction (can't, don't, isn't) loses its negation, which falls away, and the remaining stem word lands on a highlighted block while the line closes up. Pass `lines` that each contain a can't, don't or isn't style contraction. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "lines",
      type: "string[]",
      default: "DEFAULT_LINES",
      description: "Lines to set in caps; the first contraction in each line flips.",
    },
    {
      name: "dropAt",
      type: "number",
      default: "44",
      description: "Frame the first contraction drops.",
    },
    {
      name: "stagger",
      type: "number",
      default: "14",
      description: "Frames between one line's drop and the next.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the highlight block behind the kept word.",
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
      default: "\"Barlow Condensed\"",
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