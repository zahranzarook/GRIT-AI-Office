## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { GlyphMatrix } from "../lib/remocn/remocn/glyph-matrix";

const GlyphMatrixScene = () => (
  <GlyphMatrix
    label="remocn"
    accent="#3B5BFD"
    theme="dark"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="GlyphMatrix"
    component={GlyphMatrixScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A round LED dot matrix shows 3, 2, 1, then its dots arc and hop into a pixel R, which slides aside as `label` types in beside it. Pass `label`; Remocn types emocn so the lockup reads as the real logo. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "label",
      type: "string",
      default: "\"remocn\"",
      description: "Word typed in beside the pixel R; Remocn types emocn.",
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
      description: "Typeface for a label other than remocn. Load the font in your project first.",
    },
    {
      name: "countStep",
      type: "number",
      default: "16",
      description: "Frames each countdown number holds; the rest of the sting slides with it.",
    },
    {
      name: "typeStep",
      type: "number",
      default: "2.5",
      description: "Frames between typed letters.",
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
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
  ]}
/>