## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { StatInline } from "../lib/remocn/remocn/stat-inline";

const StatInlineScene = () => (
  <StatInline value="12,480" text="Builders shipped {value} launch videos this year." label="Launch videos shipped" />
);

export const RemotionRoot = () => (
  <Composition
    id="StatInline"
    component={StatInlineScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The value appears large with a label, then moves into its slot in the sentence while the surrounding words rise in around it. Put `{value}` in `text` where the number belongs. Pass `value`, `text`, `label` and `align`; it ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"12,480\"",
      description: "The number that gets highlighted, as text.",
    },
    {
      name: "text",
      type: "string",
      default: "\"Builders shipped {value} launch videos with remocn this year.\"",
      description: "Sentence containing the {value} placeholder where the number lands.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Launch videos shipped\"",
      description: "Small label shown while the number is still alone.",
    },
    {
      name: "align",
      type: "\"left\" | \"center\"",
      default: "\"left\"",
      description: "Align the sentence to the left or the center.",
    },
    {
      name: "hold",
      type: "number",
      default: "52",
      description: "Frames the number holds alone before it flies into the sentence.",
    },
    {
      name: "moveDuration",
      type: "number",
      default: "28",
      description: "Frames the number takes to fly into its slot.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for highlights and small marks.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background color override. Pass \"transparent\" to composite over other layers.",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color theme, \"dark\" or \"light\".",
    },
  ]}
/>