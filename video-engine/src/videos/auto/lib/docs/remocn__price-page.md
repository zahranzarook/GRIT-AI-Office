## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PricePage } from "../lib/remocn/remocn/price-page";

const PricePageScene = () => <PricePage lines={["Starter, Pro, Team, Enterprise", "Per seat, per month", "Overage fees may apply"]} price="Free." />;

export const RemotionRoot = () => (
  <Composition
    id="PricePage"
    component={PricePageScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A small label tops a stack of fine-print pricing lines; the lines drop out one by one in a scrambled order until the list is gone, then a huge price lands and a note fades in beneath it. Pass `lines`, `price` and `note`. The timing stretches to the composition length, so give it about 180 frames. It ships light and dark through `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "label",
      type: "string",
      default: "\"Pricing\"",
      description: "Small label above the list.",
    },
    {
      name: "lines",
      type: "string[]",
      default: "DEFAULT_LINES",
      description: "Fine-print lines that exit one by one.",
    },
    {
      name: "price",
      type: "string",
      default: "\"Free.\"",
      description: "The huge price that remains.",
    },
    {
      name: "note",
      type: "string",
      default: "\"That’s the whole pricing page.\"",
      description: "Closing line under the price.",
    },
    {
      name: "hold",
      type: "number",
      default: "40",
      description: "Frames the full list holds before the lines start leaving.",
    },
    {
      name: "accent",
      type: "string",
      description: "Color of the price; defaults to the theme accent.",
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
      default: "\"Albert Sans\"",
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