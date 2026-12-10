## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PointExpand } from "../lib/remocn/remocn/point-expand";

const PointExpandScene = () => (
  <PointExpand
    statements={["Launch films used to take weeks.", "Now they take an afternoon.", "Copy, paste, render."]}
    accent="#3B5BFD"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="PointExpand"
    component={PointExpandScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each statement rises word by word and ends in a round point that drops in, pulses `pulses` times, and then expands as a circle that becomes the next scene's ground, alternating a plain stage with an accent gradient. Pass up to five `statements` (trailing periods are replaced by the point) and an `accent`. It ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "statements",
      type: "string[]",
      description: "Up to five statements; each ends in an expanding point.",
    },
    {
      name: "pulses",
      type: "number",
      default: "2",
      description: "How many times the point pulses before it expands.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between words as a statement rises in.",
    },
    {
      name: "hold",
      type: "number",
      default: "6",
      description: "Frames the full stop rests before it pulses.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the points and the gradient scenes.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color on the plain scenes; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Fill of the plain scenes; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Inter Tight\"",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>