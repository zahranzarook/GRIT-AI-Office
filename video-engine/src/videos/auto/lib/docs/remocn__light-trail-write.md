## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { LightTrailWrite } from "../lib/remocn/remocn/light-trail-write";

const LightTrailWriteScene = () => (
  <LightTrailWrite
    finish="accent"
    accent="#3B5BFD"
    speed={1}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="LightTrailWrite"
    component={LightTrailWriteScene}
    durationInFrames={320}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A point of light writes the path stroke by stroke, leaving a trail that cools behind it, then a sweep turns the script into the lit logo. Pass your own single-stroke SVG `path` and choose `finish`. This component renders on its own dark ground and has no theme prop.

<PropsTable title="Props"
  rows={[
    {
      name: "path",
      type: "string",
      default: "DEFAULT_PATH",
      description: "Single monoline SVG path to write; defaults to a script remocn.",
    },
    {
      name: "strokeWidth",
      type: "number",
      description: "Stroke width in path units; defaults to 3.4% of the path height.",
    },
    {
      name: "finish",
      type: "\"solid\" | \"accent\"",
      default: "\"solid\"",
      description: "Final look: lit white with a sheen, or lit in the accent.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour for the mark and highlights; any CSS colour.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "background",
      type: "string",
      default: "\"#050508\"",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "write",
      type: "number",
      default: "80",
      description: "Frames the light takes to write the whole path.",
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
  ]}
/>