## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SquircleWave } from "../lib/remocn/remocn/squircle-wave";

const SquircleWaveScene = () => (
  <SquircleWave
    accent="#3B5BFD"
    theme="dark"
    speed={1}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SquircleWave"
    component={SquircleWaveScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A dot grid fades up, then a diagonal wave of squircle cells sweeps across it and the cells inside the R mark lock in solid as the crest passes, leaving only the mark. There is no text prop and the mark is the baked-in Remocn R. Pass `accent` for the wake colour. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Colour of the wave's leading edge behind the crest.",
    },
    {
      name: "sweep",
      type: "number",
      default: "70",
      description: "Frames for the wave to cross the frame.",
    },
    {
      name: "angle",
      type: "number",
      default: "16",
      description: "Tilt of the wave front in degrees.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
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
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
  ]}
/>