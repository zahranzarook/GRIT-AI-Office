## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CutStat } from "../lib/remocn/remocn/cut-stat";

const CutStatScene = () => (
  <CutStat
    value={44}
    label="less time to a finished cut"
    caption="vs. keyframing every scene by hand"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="CutStat"
    component={CutStatScene}
    durationInFrames={230}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A bar graph wipes up, then a cut sweeps it down with a flash as the big minus percentage words in and the caption follows. Pass `value` (the percent cut, 5 to 95), `label` for the claim, and `caption` for the comparison. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "44",
      description: "Percent cut; also sets how far the bar drops, from 5 to 95.",
    },
    {
      name: "decimals",
      type: "number",
      default: "0",
      description: "Digits after the decimal point.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"−\"",
      description: "Text before the number, a minus sign by default.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"%\"",
      description: "Text after the number.",
    },
    {
      name: "label",
      type: "string",
      default: "\"less time to a finished cut\"",
      description: "Main claim shown beside the number.",
    },
    {
      name: "caption",
      type: "string",
      default: "\"vs. keyframing every scene by hand\"",
      description: "Small line comparing against the old way.",
    },
    {
      name: "fromLabel",
      type: "string",
      default: "\"Before\"",
      description: "Label on the full bar.",
    },
    {
      name: "toLabel",
      type: "string",
      default: "\"With remocn\"",
      description: "Label on the shortened bar.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the number.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between the claim's words as they rise in.",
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
      description: "Optional CSS background replacing the theme ground.",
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
      description: "Dark or light palette.",
    },
  ]}
/>