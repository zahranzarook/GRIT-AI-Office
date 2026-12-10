## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CarryCount } from "../lib/remocn/remocn/carry-count";

const CarryCountScene = () => (
  <CarryCount
    from={2855}
    value={13580}
    label={"scenes students\nbuilt in week one"}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="CarryCount"
    component={CarryCountScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A large number starts at `from` and adds in `steps` chunks. Each change squashes the changed digit and, where a column overflows, a small disc carries a 1 over to the next column, growing a new digit at the left when needed. A caption of one or more lines slides up beside the number. Pass `value`, `from`, `steps` and `label` with a line break. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "13580",
      description: "The final number the count lands on.",
    },
    {
      name: "from",
      type: "number",
      default: "2855",
      description: "The number the count starts from.",
    },
    {
      name: "steps",
      type: "number",
      default: "5",
      description: "How many additions it takes to get from `from` to `value`.",
    },
    {
      name: "label",
      type: "string",
      default: "\"scenes students\\nbuilt in week one\"",
      description: "Caption beside or below the number; use a line break to split lines.",
    },
    {
      name: "separator",
      type: "string",
      default: "\",\"",
      description: "Thousands separator in the number.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Nunito\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the number and label.",
    },
    {
      name: "accent",
      type: "string",
      description: "Colour of the carry disc.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage colour; pass 'transparent' to layer over other footage.",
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
      description: "Playback speed multiplier; 1 is the designed pace.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
  ]}
/>