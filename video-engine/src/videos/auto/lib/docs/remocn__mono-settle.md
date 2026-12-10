## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MonoSettle } from "../lib/remocn/remocn/mono-settle";

const MonoSettleScene = () => (
  <MonoSettle lines={["From your editor", "to the edit."]} highlight="the edit." />
);

export const RemotionRoot = () => (
  <Composition
    id="MonoSettle"
    component={MonoSettleScene}
    durationInFrames={250}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The lines rise in monospace, a wave of morphing turns each glyph into proportional type, and `highlight` takes the accent color. Pass `lines` and `highlight`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "lines",
      type: "string[]",
      default: "[\"From your editor\", \"to the edit.\"]",
      description: "Lines of text shown top to bottom",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"the edit.\"",
      description: "Words in the lines shown in the accent color",
    },
    {
      name: "settleAt",
      type: "number",
      default: "36",
      description: "Frame the mono letters start settling into the sans.",
    },
    {
      name: "sweep",
      type: "number",
      default: "26",
      description: "Frames the settle wave takes to cross a line.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color (any valid CSS color)",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Overrides the theme's stage color",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
      description: "Typeface the letters settle into. Load the font in your project first.",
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
      description: "Playback speed multiplier",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark palettes",
    },
  ]}
/>