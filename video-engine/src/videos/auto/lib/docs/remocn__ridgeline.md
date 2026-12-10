## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { Ridgeline } from "../lib/remocn/remocn/ridgeline";

const RidgelineScene = () => (
  <Ridgeline
    labels={["2022", "2023", "2024", "2025"]}
    highlightLabel="With remocn"
    value="2.6×"
    caption="more videos per team"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="Ridgeline"
    component={RidgelineScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Grey ridgelines for each period draw in one after another, then a lit gradient ridge rises to the right and shifts the peak while the multiplier stat and caption land. Pass `labels` for the period rows, `highlightLabel` for the lit row, and `value`, `caption`, `axisLabel` and `ticks` for the text. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "labels",
      type: "string[]",
      default: "DEFAULT_LABELS",
      description: "Row labels for the grey ridgelines, oldest first.",
    },
    {
      name: "highlightLabel",
      type: "string",
      default: "\"With remocn\"",
      description: "Label on the lit gradient ridge.",
    },
    {
      name: "value",
      type: "string",
      default: "\"2.6×\"",
      description: "The hero stat that lands, such as 2.6x.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"more videos per team\"",
      description: "Line under the hero stat.",
    },
    {
      name: "axisLabel",
      type: "string",
      default: "\"videos per team, per month\"",
      description: "Caption under the x axis.",
    },
    {
      name: "ticks",
      type: "string[]",
      default: "DEFAULT_TICKS",
      description: "Tick labels along the x axis.",
    },
    {
      name: "stagger",
      type: "number",
      default: "7",
      description: "Frames between grey ridges rising.",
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
      description: "Dark or light palette.",
    },
  ]}
/>