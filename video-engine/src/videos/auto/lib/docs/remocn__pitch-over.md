## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PitchOver } from "../lib/remocn/remocn/pitch-over";

const PitchOverScene = () => <PitchOver value={7200} label="Frames rendered, T+04:00" />;

export const RemotionRoot = () => (
  <Composition
    id="PitchOver"
    component={PitchOverScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A large number counts up while a ruler of major and minor ticks draws beneath it; at the end a marker turns and slides along the ruler, then a caption fades in below. Pass `value` with `decimals`, `prefix` or `suffix` as needed, and `label`; `accent` colors the marker. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "7200",
      description: "The number the count lands on.",
    },
    {
      name: "from",
      type: "number",
      default: "0",
      description: "Starting number of the count.",
    },
    {
      name: "decimals",
      type: "number",
      default: "0",
      description: "Decimal places shown while counting.",
    },
    {
      name: "countLength",
      type: "number",
      default: "46",
      description: "Frames the count runs; the ruler turns flat as it lands and the label follows.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"\"",
      description: "Text before the number.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"\"",
      description: "Text after the number.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Frames rendered, T+04:00\"",
      description: "Caption that fades in under the ruler.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the ruler marker; defaults to the theme ink.",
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
      default: "\"Space Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "ticks",
      type: "number",
      default: "10",
      description: "Major ticks on the ruler, with four minor ticks between each pair.",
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