## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { NumberMosaic } from "../lib/remocn/remocn/number-mosaic";

const NumberMosaicScene = () => <NumberMosaic value="10,000" name="acme" label="launch videos rendered" />;

export const RemotionRoot = () => (
  <Composition
    id="NumberMosaic"
    component={NumberMosaicScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A dim field of ticking digits fills the frame while the cells that form the number light up into a gradient and the rest fall back; a lockup of mark, product name and label then appears under the figure. Pass `value` as a string such as "10,000" or "2.4M", plus `name` and `label`, or `logo` to swap the mark. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"10,000\"",
      description: "The number that emerges from the field. Supports digits and `, . + % k K M x`;\nother characters leave a gap.",
    },
    {
      name: "label",
      type: "string",
      default: "\"launch videos rendered\"",
      description: "Text after the lockup, under the number.",
    },
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Product name in the lockup.",
    },
    {
      name: "sweep",
      type: "number",
      default: "26",
      description: "Frames for the light to sweep across the number, left to right.",
    },
    {
      name: "cellSize",
      type: "number",
      default: "12",
      description: "Width of one counter in the field, in pixels at 720p; smaller packs the field denser.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the default Remocn mark in the lockup.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Gradient accent for the lit cells.",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Light or dark palette.",
    },
  ]}
/>