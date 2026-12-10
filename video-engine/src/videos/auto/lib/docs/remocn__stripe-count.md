## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { StripeCount } from "../lib/remocn/remocn/stripe-count";

const StripeCountScene = () => <StripeCount value={184} accent="#FF4F00" label="scenes that take your brand colour from one prop" />;

export const RemotionRoot = () => (
  <Composition
    id="StripeCount"
    component={StripeCountScene}
    durationInFrames={260}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The frame floods with the accent color and a dark caption band sits at the top. The figure counts up as an outline while horizontal stripes sweep across and thicken until the digits are solid dark; the caption rises in word by word. Pass `value`, `from` and `label`; `stripes` sets the stripe count and `accent` the frame color. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "number",
      default: "184",
      description: "The number the count lands on.",
    },
    {
      name: "from",
      type: "number",
      default: "0",
      description: "Starting number of the count.",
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
      default: "\"scenes that take your brand colour from one prop\"",
      description: "Caption in the top band, rising word by word.",
    },
    {
      name: "stripes",
      type: "number",
      default: "12",
      description: "How many horizontal stripes fill the figure.",
    },
    {
      name: "paintDuration",
      type: "number",
      default: "60",
      description: "Frames the stripes take to paint the figure in and count it up.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between label words.",
    },
    {
      name: "accent",
      type: "string",
      description: "Full-bleed frame color; defaults to orange.",
    },
    {
      name: "ink",
      type: "string",
      description: "Color of the striped figure; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Fill of the caption band; defaults to the theme field.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Familjen Grotesk\"",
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