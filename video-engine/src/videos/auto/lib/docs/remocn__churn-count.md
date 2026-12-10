## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ChurnCount } from "../lib/remocn/remocn/churn-count";

const ChurnCountScene = () => <ChurnCount value={72960} label="frames played back live, straight from your props" />;

export const RemotionRoot = () => (
  <Composition
    id="ChurnCount"
    component={ChurnCountScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A giant number sits at the bottom right and counts from `from` to `value` with a fast ease-out. Digits that are still changing are drawn thin and in the accent colour, then thicken back to full weight as they settle. A small caption fades in beside it. Pass `value`, `from` and `label`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "72960",
      description: "The final number the count lands on.",
    },
    {
      name: "from",
      type: "number",
      default: "0",
      description: "The number the count starts from.",
    },
    {
      name: "label",
      type: "string",
      default: "\"frames played back live, straight from your props\"",
      description: "Small caption beside the figure.",
    },
    {
      name: "separator",
      type: "string",
      default: "\",\"",
      description: "Thousands separator in the figure.",
    },
    {
      name: "duration",
      type: "number",
      default: "76",
      description: "Frames the count takes from `from` to `value`.",
    },
    {
      name: "accent",
      type: "string",
      description: "Colour of digits while they are still changing. Hex value expected.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink. Hex value expected.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage colour; pass 'transparent' to layer over other footage.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Urbanist\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "600",
      description: "Weight the digits settle to; changing digits drop to 100.",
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