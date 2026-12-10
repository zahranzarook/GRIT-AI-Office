## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { DotGlobe } from "../lib/remocn/remocn/dot-globe";

const DotGlobeScene = () => <DotGlobe count={142} prefix="Live in" suffix="countries" />;

export const RemotionRoot = () => (
  <Composition
    id="DotGlobe"
    component={DotGlobeScene}
    durationInFrames={420}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A dotted globe fades in and keeps rotating while accent arcs lift off one city and land on another along great circles; each landing pulses a ring, drops a labeled pin and ticks the counter up by one, ending on the final count in big type. Pass `count`, `prefix`, `suffix` and `routes` (pairs of `{ name, lat, lon }` cities). It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "count",
      type: "number",
      default: "142",
      description: "Final counter value; it ticks up once per landed route.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"Live in\"",
      description: "Text before the counter.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"countries\"",
      description: "Text after the counter.",
    },
    {
      name: "routes",
      type: "GlobeRoute[]",
      default: "DEFAULT_ROUTES",
      description: "Arcs to draw; each has a from city and a to city with name, lat and lon.",
    },
    {
      name: "stagger",
      type: "number",
      default: "20",
      description: "Frames between one route taking off and the next.",
    },
    {
      name: "flight",
      type: "number",
      default: "32",
      description: "Frames each arc takes to fly from city to city.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the arcs, pins and rings.",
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
      default: "\"Instrument Sans\"",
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