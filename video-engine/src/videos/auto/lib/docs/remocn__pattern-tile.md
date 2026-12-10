## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PatternTile } from "../lib/remocn/remocn/pattern-tile";

const PatternTileScene = () => (
  <PatternTile steps={["tile", "rotate 90°", "mirror", "translate"]} unit="tiles" />
);

export const RemotionRoot = () => (
  <Composition
    id="PatternTile"
    component={PatternTileScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

One quarter-disc tile appears, rotates into a rosette, mirrors across an axis and slides out into a full wall while a four-step label highlights the current operation. A counter ends on the total tile count with an accent marker. Pass `steps` (four labels) and `unit`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "steps",
      type: "[string, string, string, string]",
      description: "Four step labels shown in order under the grid.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"tiles\"",
      description: "Noun shown after the tile counter.",
    },
    {
      name: "zoom",
      type: "number",
      default: "2.8",
      description: "How close the camera starts on the first tile; 1 frames the whole wall.",
    },
    {
      name: "highlight",
      type: "boolean",
      default: "true",
      description: "Dim the wall at the end so the first tile stands out.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the counter marker and highlights.",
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
      description: "Typeface for the labels. Load the font in your project first.",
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
      description: "Color scheme. Ships dark and light.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>