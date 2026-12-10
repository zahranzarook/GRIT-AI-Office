## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { DotMap } from "../lib/remocn/remocn/dot-map";

const DotMapScene = () => <DotMap count={142} label="countries" />;

export const RemotionRoot = () => (
  <Composition
    id="DotMap"
    component={DotMapScene}
    durationInFrames={270}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A dotted world map fades in and cities light up from west to east, each with a ripple ring, while the count rises with them to its final value and a label sits beneath. Pass `count`, `label` and `cities` as `{ lon, lat }` points. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "count",
      type: "number",
      default: "142",
      description: "Final number shown once every city is lit.",
    },
    {
      name: "label",
      type: "string",
      default: "\"countries\"",
      description: "Word shown beside the count.",
    },
    {
      name: "cities",
      type: "DotMapCity[]",
      default: "DEFAULT_CITIES",
      description: "Points that light up, each with lon and lat.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the ripple rings.",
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
      default: "\"Manrope\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the count.",
    },
    {
      name: "sweep",
      type: "number",
      default: "66",
      description: "Frames for the lights to sweep across the map, west to east.",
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
      description: "Light or dark palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier.",
    },
  ]}
/>