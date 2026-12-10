## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ShapeMorphO } from "../lib/remocn/remocn/shape-morph-o";

const ShapeMorphOScene = () => (
  <ShapeMorphO
    word="remocn"
    mark
    accent="#3B5BFD"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ShapeMorphO"
    component={ShapeMorphOScene}
    durationInFrames={320}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A single shape appears centred and morphs through circle, cookie, clover, burst, pill and square, then flies into the first o of the word as the other letters reveal and the counter opens. Pass `word` and `mark`, which sets a leading r as the R mark. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"remocn\"",
      description: "Word the shape lands in; its first o becomes the shape.",
    },
    {
      name: "mark",
      type: "boolean",
      default: "true",
      description: "Set a leading r as the R mark; ignored otherwise.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      description: "Typeface for the word. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the word; its o is traced from this weight.",
    },
    {
      name: "beat",
      type: "number",
      default: "16",
      description: "Frames between one shape change and the next.",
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