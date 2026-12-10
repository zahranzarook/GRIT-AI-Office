## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { Nonstop } from "../lib/remocn/remocn/nonstop";

const NonstopScene = () => (
  <Nonstop label="From idea to export" from={3} unit="stops" />
);

export const RemotionRoot = () => (
  <Composition
    id="Nonstop"
    component={NonstopScene}
    durationInFrames={370}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A label sits above a counter that rolls down from `from` to zero beside `unit`, then the line resolves into the large phrase. Pass `label`, `from` and `unit` to count your own steps. It ships in light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "label",
      type: "string",
      default: "\"From idea to export\"",
      description: "Small line above the counter.",
    },
    {
      name: "from",
      type: "number",
      default: "3",
      description: "Number the counter starts from.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"stops\"",
      description: "Unit label next to the counter.",
    },
    {
      name: "interval",
      type: "number",
      default: "20",
      description: "Frames between one count and the next.",
    },
    {
      name: "hold",
      type: "number",
      default: "26",
      description: "Frames the zero holds before it turns into \"No\".",
    },
    {
      name: "accent",
      type: "string",
      description: "Accent color override; falls back to the theme accent.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override; falls back to the theme background.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Red Hat Display\"",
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
      description: "Ships light and dark; picks the palette.",
    },
  ]}
/>