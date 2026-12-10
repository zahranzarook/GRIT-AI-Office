## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { StemStretch } from "../lib/remocn/remocn/stem-stretch";

const StemStretchScene = () => (
  <StemStretch value="4 hours" label="back, every week" steps={4} />
);

export const RemotionRoot = () => (
  <Composition
    id="StemStretch"
    component={StemStretchScene}
    durationInFrames={270}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The figure rises in, then in `steps` springy snaps its vertical stems stretch apart into long stripes with a gradient glow. The caption rises in word by word below. Pass `value`, `label` and `steps`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"4 hours\"",
      description: "Heading text whose stems stretch, such as a number and a unit.",
    },
    {
      name: "label",
      type: "string",
      default: "\"back, every week\"",
      description: "Caption that rises in word by word under the figure.",
    },
    {
      name: "steps",
      type: "number",
      default: "4",
      description: "Number of snaps the stretch is split into.",
    },
    {
      name: "snapGap",
      type: "number",
      default: "12",
      description: "Frames between the stretch's snaps.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between label words.",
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
      default: "\"Instrument Sans\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color theme, \"dark\" or \"light\".",
    },
  ]}
/>