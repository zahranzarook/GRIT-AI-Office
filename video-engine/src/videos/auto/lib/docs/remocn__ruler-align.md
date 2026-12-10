## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RulerAlign } from "../lib/remocn/remocn/ruler-align";

const RulerAlignScene = () => <RulerAlign text="Made to measure." accent="#3B5BFD" />;

export const RemotionRoot = () => (
  <Composition
    id="RulerAlign"
    component={RulerAlignScene}
    durationInFrames={450}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The letters appear scattered at uneven heights, a ruler slides in beneath them, levels, then lifts so high letters drop onto its edge. Two taps then nudge the spacing tight. Pass `text` for your own line; letters without descenders sit best on the edge. It takes a `theme` prop and ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "text",
      type: "string",
      default: "\"Made to measure.\"",
      description: "The line the ruler straightens. Letters without descenders sit best on the edge.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "300",
      description: "Weight of the line.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between letters as they fade in.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "The ruler's straight edge.",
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
      description: "Light or dark ground; the component ships both.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>