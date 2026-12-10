## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PointHop } from "../lib/remocn/remocn/point-hop";

const PointHopScene = () => (
  <PointHop value={0.0000342} unit="s" label="scene refresh after a prop change" />
);

export const RemotionRoot = () => (
  <Composition
    id="PointHop"
    component={PointHopScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The tiny value starts as a long string of zeros. Its decimal point hops three digits at a time while the unit prefix swaps, once per step, until the figure reads cleanly. Pass `value` in base units, `unit`, `prefixes` and `label`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "3.42e-05",
      description: "Value in base units, such as seconds.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"s\"",
      description: "Base unit symbol shown after the prefix.",
    },
    {
      name: "prefixes",
      type: "string[]",
      default: "[\"\", \"m\", \"µ\", \"n\"]",
      description: "Unit prefixes in order of three digits each, starting with none.",
    },
    {
      name: "label",
      type: "string",
      default: "\"scene refresh after a prop change\"",
      description: "Caption that rises in at the top.",
    },
    {
      name: "hop",
      type: "number",
      default: "7",
      description: "Frames for the point to hop over one digit.",
    },
    {
      name: "rest",
      type: "number",
      default: "12",
      description: "Frames the number rests between prefix steps.",
    },
    {
      name: "accent",
      type: "string",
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
      description: "Background color override. Pass \"transparent\" to composite over other layers.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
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
      description: "Color theme, \"dark\" or \"light\".",
    },
  ]}
/>