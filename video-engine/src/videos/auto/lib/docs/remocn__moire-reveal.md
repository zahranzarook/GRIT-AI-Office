## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MoireReveal } from "../lib/remocn/remocn/moire-reveal";

const MoireRevealScene = () => (
  <MoireReveal value="10×" caption="faster first frame on remocn render" />
);

export const RemotionRoot = () => (
  <Composition
    id="MoireReveal"
    component={MoireRevealScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A field of fine lines turns and drifts until it locks into the figure, then a small pill caption fades in beneath. Pass `value` and `caption`, or set `shape` to `mark` to reveal the Remocn mark instead of text; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"10×\"",
      description: "Figure that the line pattern resolves into.",
    },
    {
      name: "shape",
      type: "\"text\" | \"mark\"",
      default: "\"text\"",
      description: "Reveal the value as text or as the Remocn mark.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"faster first frame on remocn render\"",
      description: "Small pill caption that fades in under the figure.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for highlights and small marks.",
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
      default: "\"Geist\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "lineSpacing",
      type: "number",
      default: "7",
      description: "Distance between the lines, in pixels at 720p; tighter lines give a finer moire.",
    },
    {
      name: "angle",
      type: "number",
      default: "11",
      description: "Degrees the inner grid starts turned before it swings into line.",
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
      description: "Color theme, \"dark\" or \"light\".",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>