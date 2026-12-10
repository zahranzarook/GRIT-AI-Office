## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FractionSplit } from "../lib/remocn/remocn/fraction-split";

const FractionSplitScene = () => <FractionSplit line="Renders in 1/8 the time." highlight="1/8" accentPiece={0} />;

export const RemotionRoot = () => (
  <Composition
    id="FractionSplit"
    component={FractionSplitScene}
    durationInFrames={350}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A bar of eight segments splits into halves, quarters and eighths with a fraction label at each stage; then all but one piece drain away, the bar shifts up and the headline appears word by word with the `highlight` text in gradient. Pass `line` and `highlight`; `accentPiece` picks which of the eight pieces stays. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "line",
      type: "string",
      default: "\"Renders in 1/8 the time.\"",
      description: "Headline shown under the bar.",
    },
    {
      name: "highlight",
      type: "string",
      default: "\"1/8\"",
      description: "Part of the line set in gradient; should match the fraction.",
    },
    {
      name: "accentPiece",
      type: "number",
      default: "0",
      description: "Which of the eight pieces stays filled, from 0 to 7.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color of the filled piece.",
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
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between words as the line rises in.",
    },
    {
      name: "radius",
      type: "number",
      default: "8",
      description: "Corner radius of the bar pieces, in pixels at 1280×720.",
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
      description: "Light or dark palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
  ]}
/>