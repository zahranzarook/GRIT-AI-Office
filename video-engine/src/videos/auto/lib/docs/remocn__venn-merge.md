## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { VennMerge } from "../lib/remocn/remocn/venn-merge";

const VennMergeScene = () => (
  <VennMerge
    sets={["Design", "Code"]}
    center="Kitebase"
    caption="Motion design, written as code."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="VennMerge"
    component={VennMergeScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Outlined circles draw in, slide together until they overlap, and the shared lens fills with a gradient. The `center` text (or the Remocn logo for the default) fades into the lens and the `caption` appears below. Pass 2 or 3 `sets` labels, a `center` and a `caption`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "sets",
      type: "string[]",
      default: "[\"Design\", \"Code\"]",
      description: "Labels for the circles. Two or three are used.",
    },
    {
      name: "center",
      type: "string",
      default: "\"remocn\"",
      description: "Text in the overlap. \"remocn\" shows the logo instead.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"Motion design, written as code.\"",
      description: "Line shown under the diagram.",
    },
    {
      name: "slide",
      type: "number",
      default: "40",
      description: "Frames the circles take to slide together.",
    },
    {
      name: "ringWidth",
      type: "number",
      default: "2",
      description: "Stroke width of the circles, in pixels at 720p.",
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
      description: "Color of the deep gradient stop in the lens.",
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
      default: "\"Instrument Serif\"",
      description: "Typeface for the set labels. Load the font in your project first.",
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