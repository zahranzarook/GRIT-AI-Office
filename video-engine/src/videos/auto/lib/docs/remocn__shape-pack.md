## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ShapePack } from "../lib/remocn/remocn/shape-pack";

const ShapePackScene = () => (
  <ShapePack value={3.2} decimals={1} suffix="×" label="faster renders" />
);

export const RemotionRoot = () => (
  <Composition
    id="ShapePack"
    component={ShapePackScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Blocks fall one after another and pack into a twelve by eight grid, leaving a slot that the last block fills. That block counts up to `value` with its suffix and label. Pass `value`, `suffix`, `label` and optionally your own `logo` node; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "3.2",
      description: "Final number the locking block counts up to.",
    },
    {
      name: "decimals",
      type: "number",
      default: "1",
      description: "Decimal places shown while counting.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"×\"",
      description: "Text drawn after the number.",
    },
    {
      name: "label",
      type: "string",
      default: "\"faster renders\"",
      description: "Caption inside the locking block.",
    },
    {
      name: "fall",
      type: "number",
      default: "14",
      description: "Frames each block takes to fall into place.",
    },
    {
      name: "radius",
      type: "number",
      default: "2",
      description: "Corner radius of the blocks, in px at 720p.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "React node shown in the poster instead of the default Remocn logo.",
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
      description: "Color of the stat number.",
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