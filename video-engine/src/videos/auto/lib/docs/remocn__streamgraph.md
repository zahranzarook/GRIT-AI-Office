## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { Streamgraph } from "../lib/remocn/remocn/streamgraph";

const StreamgraphScene = () => (
  <Streamgraph
    highlight={2}
    label="of new projects"
    series={[
      { label: "Kitebase", values: [12, 14, 17, 19, 18, 16, 15, 13] },
      { label: "Lumen", values: [9, 10, 12, 14, 15, 13, 11, 9] },
      { label: "remocn", values: [2, 3, 5, 9, 13, 19, 25, 33] },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="Streamgraph"
    component={StreamgraphScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Stacked layers draw from left to right as a flowing stream, then the highlighted layer takes the gradient while the others dim, and its share counts up with a label. Pass `series` (label and one value per time step), `highlight` and `label`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "series",
      type: "StreamSeries[]",
      default: "DEFAULT_SERIES",
      description: "Layers of the stream, each with one value per time step.",
    },
    {
      name: "highlight",
      type: "number",
      default: "2",
      description: "Index of the layer that gets the gradient.",
    },
    {
      name: "label",
      type: "string",
      default: "\"of new projects\"",
      description: "Line under the final share.",
    },
    {
      name: "landAt",
      type: "number",
      default: "82",
      description: "Frame the stream finishes growing and the share lands.",
    },
    {
      name: "dim",
      type: "number",
      default: "0.38",
      description: "How far the other layers fade when the share lands, from 0 to 1.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for the hero element.",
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
      default: "\"Bricolage Grotesque\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      description: "Dark or light palette.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier.",
    },
  ]}
/>