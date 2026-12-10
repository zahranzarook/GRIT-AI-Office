## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MacroPan } from "../lib/remocn/remocn/macro-pan";

const MacroPanScene = () => (
  <MacroPan title="Built to move." label="remocn" index="01" accent="#3B5BFD" />
);

export const RemotionRoot = () => (
  <Composition
    id="MacroPan"
    component={MacroPanScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The camera starts zoomed into the letters and pans across them, then pulls back to reveal the whole headline ending on a gradient while the corner label settles. Pass `title`, `label` and `index`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Built to move.\"",
      description: "One-line headline. A closing period or other punctuation takes the accent.",
      description: "Headline revealed by the pan",
    },
    {
      name: "label",
      type: "string",
      default: "\"remocn\"",
      description: "Running label in the corner. \"remocn\" is set as the real logo.",
      description: "Running label in the corner; Remocn shows the logo",
    },
    {
      name: "index",
      type: "string",
      default: "\"01\"",
      description: "Number set before the label, like a reel or chapter.",
      description: "Number before the label, like a reel or chapter",
    },
    {
      name: "panLen",
      type: "number",
      default: "100",
      description: "Frames the camera pans across the last letters.",
    },
    {
      name: "pullLen",
      type: "number",
      default: "34",
      description: "Frames of the pull-back to the full headline.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color (any valid CSS color)",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme's sunrise gradient on the headline.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Fraunces\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark palettes",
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
      description: "Playback speed multiplier",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
  ]}
/>