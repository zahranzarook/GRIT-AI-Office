## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SankeyFlow } from "../lib/remocn/remocn/sankey-flow";

const SankeyFlowScene = () => (
  <SankeyFlow
    target="remocn"
    label="videos rendered"
    sources={[
      { label: "Marketing", value: 4100 },
      { label: "Product", value: 3200 },
      { label: "Docs", value: 2400 },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SankeyFlow"
    component={SankeyFlowScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Source nodes appear on the left, then flows of different widths draw one by one into a single target block that lands with the combined total and label. Pass `sources` (label and value), `target`, and `label`; the total is the sum unless you set `total`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "sources",
      type: "SankeySource[]",
      default: "DEFAULT_SOURCES",
      description: "Source nodes on the left, each with a label and value.",
    },
    {
      name: "target",
      type: "string",
      default: "\"remocn\"",
      description: "Name on the merged target block.",
    },
    {
      name: "total",
      type: "number",
      description: "Number shown on the target; defaults to the sum of sources.",
    },
    {
      name: "label",
      type: "string",
      default: "\"videos rendered\"",
      description: "Caption under the total.",
    },
    {
      name: "stagger",
      type: "number",
      default: "6",
      description: "Frames between flows starting.",
    },
    {
      name: "flowLength",
      type: "number",
      default: "34",
      description: "Frames for one flow to reach the target.",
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
      default: "\"Geist\"",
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