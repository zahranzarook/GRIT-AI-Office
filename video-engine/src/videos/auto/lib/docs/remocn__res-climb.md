## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ResClimb } from "../lib/remocn/remocn/res-climb";

const ResClimbScene = () => <ResClimb value="200+" eyebrow="Component registry" label="components, ready to drop in" />;

export const RemotionRoot = () => (
  <Composition
    id="ResClimb"
    component={ResClimbScene}
    durationInFrames={230}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A big number first appears as a coarse block grid, then re-renders through a few sharper resolutions in quick snaps until it lands crisp in a blue gradient. A small eyebrow sits above and a caption fades in below. Pass `value` as a string such as "200+", plus `label` and `eyebrow`; `steps` sets the grid resolutions. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"200+\"",
      description: "The figure to resolve, as a string such as 200+.",
    },
    {
      name: "label",
      type: "string",
      default: "\"components, ready to drop in\"",
      description: "Caption under the figure.",
    },
    {
      name: "eyebrow",
      type: "string",
      default: "\"remocn registry\"",
      description: "Small line above the figure.",
    },
    {
      name: "steps",
      type: "number[]",
      default: "[7, 14, 28]",
      description: "Pixel-grid rows per cap height for each coarse stage; up to 4.",
    },
    {
      name: "snapAt",
      type: "number",
      default: "28",
      description: "Frame of the first sharpening step.",
    },
    {
      name: "build",
      type: "number",
      default: "12",
      description: "Frames for the coarsest grid to fill in, left to right.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Main color of the figure gradient.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage background color; overrides the theme ground.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Onest\"",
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
      description: "Playback speed multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>