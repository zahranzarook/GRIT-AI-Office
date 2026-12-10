## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SlimCount } from "../lib/remocn/remocn/slim-count";

const SlimCountScene = () => <SlimCount value={0} from={100} label="Keyframes left to set by hand" />;

export const RemotionRoot = () => (
  <Composition
    id="SlimCount"
    component={SlimCountScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A tall condensed numeral counts from `from` down to `value` while a wavy fill drains out of its outline like a tank; a bold caption rises in word by word beside it at the start. Pass `value`, `from` and `label`, with `prefix`, `suffix` or `decimals` if needed; `accent` colors the fill. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "0",
      description: "The number the count lands on.",
    },
    {
      name: "from",
      type: "number",
      default: "100",
      description: "Starting number; the fill starts full here.",
    },
    {
      name: "decimals",
      type: "number",
      default: "0",
      description: "Decimal places shown.",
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
      default: "\"Keyframes left to set by hand\"",
      description: "Caption that rises in word by word.",
    },
    {
      name: "countDuration",
      type: "number",
      default: "60",
      description: "Frames the count takes to run from `from` to `value`.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between label words.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the fill; defaults to the theme ink.",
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
      default: "\"Anton\"",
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