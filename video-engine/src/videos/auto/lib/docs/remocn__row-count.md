## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RowCount } from "../lib/remocn/remocn/row-count";

const RowCountScene = () => <RowCount value={27300000} label="frames rendered in every region, every night" />;

export const RemotionRoot = () => (
  <Composition
    id="RowCount"
    component={RowCountScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The number counts up on a log curve beside a stack of ruled rows; each thousands group gets its own row, and a new row springs in as the count crosses 1,000, 1,000,000 and beyond, with the newest row tinted in the accent. A small label sits to the side. Pass `value`, `from`, `prefix` and `label`. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "27300000",
      description: "The number the count lands on.",
    },
    {
      name: "from",
      type: "number",
      default: "1",
      description: "Starting number; the count climbs on a log curve.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"\"",
      description: "Text before the number.",
    },
    {
      name: "label",
      type: "string",
      default: "\"frames rendered in every region, every night\"",
      description: "Small label beside the stack.",
    },
    {
      name: "countLength",
      type: "number",
      default: "78",
      description: "Frames the count takes to reach the value.",
    },
    {
      name: "accent",
      type: "string",
      description: "Tint for the newest row; defaults to the theme accent.",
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
      default: "\"IBM Plex Sans\"",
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