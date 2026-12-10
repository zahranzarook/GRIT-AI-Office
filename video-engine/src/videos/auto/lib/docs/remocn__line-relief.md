## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LineRelief } from "../lib/remocn/remocn/line-relief";

const LineReliefScene = () => <LineRelief word="LAUNCH" accent="#3B5BFD" />;

export const RemotionRoot = () => (
  <Composition
    id="LineRelief"
    component={LineReliefScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Forty thin horizontal lines sweep across the frame and rise into the shape of the word like a relief map. They then flatten while the solid word resolves out of a soft blur. Pass `word` (short, caps work best); `accent` tints the night sky, and it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "word",
      type: "string",
      default: "\"LAUNCH\"",
      description: "The word ruled out of the lines. Keep it short.",
    },
    {
      name: "count",
      type: "number",
      default: "40",
      description: "Number of horizontal lines in the field.",
    },
    {
      name: "sweep",
      type: "number",
      default: "16",
      description: "Frames the rise takes to sweep from the left edge to the right.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Tint for the sky behind the lines.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the dusk sky; pass \"transparent\" to drop it.",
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
      description: "Playback speed multiplier.",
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
      description: "Light or dark ground; ships both.",
    },
  ]}
/>