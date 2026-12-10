## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FlipSting } from "../lib/remocn/remocn/flip-sting";

const FlipStingScene = () => (
  <FlipSting
    line="LAUNCH FILMS"
    accent="#3B5BFD"
    theme="dark"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="FlipSting"
    component={FlipStingScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The camera pulls out of the R while flat graphic frames flip inside the letters, slowing page by page until the last one lands and the logo fills with the gradient. A small tracked `line` rises under it. Pass `line` and `accent`. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "line",
      type: "string",
      default: "\"LAUNCH FILMS\"",
      description: "Small tracked line under the logo; empty hides it.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour for the mark and highlights; any CSS colour.",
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
      default: "\"Geist Mono\"",
      description: "Typeface for the line. Load the font in your project first.",
    },
    {
      name: "pull",
      type: "number",
      default: "68",
      description: "Frames the camera takes to pull out of the R to the whole logo.",
    },
    {
      name: "zoomFrom",
      type: "number",
      default: "3.6",
      description: "How far into the R the camera starts, as a zoom factor.",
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