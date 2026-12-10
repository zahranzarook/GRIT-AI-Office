## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SpringBars } from "../lib/remocn/remocn/spring-bars";

const SpringBarsScene = () => (
  <SpringBars
    values={[0.58, 0.72, 0.52, 0.66, 0.97, 0.62, 0.7]}
    accentIndex={4}
    value="3.4×"
    caption="Least sag under the same load"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SpringBars"
    component={SpringBarsScene}
    durationInFrames={320}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Bars drop in as coiled springs and compress to their heights with a bounce, then the chart morphs so the highlighted bar becomes a gradient hero under its stat and caption. Pass `values` (relative heights from 0 to 1), `accentIndex`, `value` and `caption`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "values",
      type: "number[]",
      description: "Relative bar heights from 0 to 1; defaults to seven bars.",
    },
    {
      name: "accentIndex",
      type: "number",
      default: "4",
      description: "Index of the bar that becomes the hero.",
    },
    {
      name: "value",
      type: "string",
      default: "\"3.4×\"",
      description: "The hero stat, such as 3.4x.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"Least sag under the same load\"",
      description: "Line under the hero stat.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between springs as the weights drop.",
    },
    {
      name: "coils",
      type: "number",
      default: "11",
      description: "Zigzag turns in each spring.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the hero element.",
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
      default: "\"Schibsted Grotesk\"",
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
      description: "Dark or light palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier.",
    },
  ]}
/>