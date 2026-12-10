## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { EmbossedMark } from "../lib/remocn/remocn/embossed-mark";

const EmbossedMarkScene = () => <EmbossedMark name="emocn" />;

export const RemotionRoot = () => (
  <Composition
    id="EmbossedMark"
    component={EmbossedMarkScene}
    durationInFrames={320}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A mark is pressed into a grey surface; a raking light sweeps around it, deepening the shadows. The camera eases out, a foil fill appears in the mark and the `name` letters fade in after it. Pass a custom `logo` node (square slot, black fill) to replace the default R and set `name` to the letters that follow. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Custom mark to deboss instead of the R (square slot, black fill).",
    },
    {
      name: "name",
      type: "string",
      default: "\"emocn\"",
      description: "Letters printed after the mark; with the default R this reads Remocn.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between letters of the name as they print.",
    },
    {
      name: "relief",
      type: "number",
      default: "1",
      description: "Depth of the deboss and press; 0 flattens the mark.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color stop in the foil fill.",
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
      description: "Typeface for the name. Load the font in your project first.",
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
      description: "Color scheme. Ships dark and light.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>