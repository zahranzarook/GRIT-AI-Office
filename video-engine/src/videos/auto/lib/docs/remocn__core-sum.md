## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CoreSum } from "../lib/remocn/remocn/core-sum";

const CoreSumScene = () => <CoreSum value={2097152} parts={8} label="frames per night, every core busy" />;

export const RemotionRoot = () => (
  <Composition
    id="CoreSum"
    component={CoreSumScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A column of partial figures counts up row by row, each labelled like 'core 01'. They then merge pairwise, level by level, until a single total remains, which fills with the accent colour and shows the main caption. Pass `value`, `parts`, `label` and `partLabel`. The length shown is for the default of 8 parts. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "2097152",
      description: "The final total the parts add up to.",
    },
    {
      name: "parts",
      type: "number",
      default: "8",
      description: "Number of partial rows, rounded to a power of two from 2 to 16.",
    },
    {
      name: "prefix",
      type: "string",
      default: "\"\"",
      description: "Text placed before every number, such as a currency sign.",
    },
    {
      name: "suffix",
      type: "string",
      default: "\"\"",
      description: "Text placed after every number, such as a unit.",
    },
    {
      name: "label",
      type: "string",
      default: "\"frames per night, every core busy\"",
      description: "Caption beside the final total.",
    },
    {
      name: "partLabel",
      type: "string",
      default: "\"core\"",
      description: "Word used to label the partial rows, e.g. 'core 01'.",
    },
    {
      name: "accent",
      type: "string",
      description: "Colour the final total fills with.",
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
      name: "fontFamily",
      type: "string",
      default: "\"Saira\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between the partial rows as they count in.",
    },
    {
      name: "mergeGap",
      type: "number",
      default: "16",
      description: "Frames between one merge step and the next.",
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