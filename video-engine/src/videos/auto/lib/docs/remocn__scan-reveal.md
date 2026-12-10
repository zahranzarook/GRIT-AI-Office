## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ScanReveal } from "../lib/remocn/remocn/scan-reveal";

const ScanRevealScene = () => (
  <ScanReveal title="Built frame by frame" subtitle="Launch films from components you own." />
);

export const RemotionRoot = () => (
  <Composition
    id="ScanReveal"
    component={ScanRevealScene}
    durationInFrames={284}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Guide marks appear, a scan line travels down to reveal the headline, then it moves up and parks while the subtitle fades in beneath. Pass `title` and `subtitle`; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Built frame by frame\"",
      description: "The headline revealed by the scan.",
    },
    {
      name: "subtitle",
      type: "string",
      default: "\"Launch films from components you own.\"",
      description: "One-line subtitle under the headline.",
    },
    {
      name: "scan",
      type: "number",
      default: "56",
      description: "Frames the scan line takes to sweep down the title.",
    },
    {
      name: "guides",
      type: "boolean",
      default: "true",
      description: "Baseline guides and dot grid behind the type.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour (any CSS colour).",
    },
    {
      name: "ink",
      type: "string",
      description: "Color of the halftone title before it develops; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Space Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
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
      description: "Colour scheme; ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier; above 1 plays faster.",
    },
  ]}
/>