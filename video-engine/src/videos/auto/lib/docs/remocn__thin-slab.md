## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ThinSlab } from "../lib/remocn/remocn/thin-slab";

const ThinSlabScene = () => (
  <ThinSlab
    title="Time to your first launch video"
    before={{ value: 14, label: "By hand", unit: "days" }}
    after={{ value: 1, label: "With remocn", unit: "day" }}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ThinSlab"
    component={ThinSlabScene}
    durationInFrames={270}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A title and the old value appear above a thick slab, then a dashed ghost of that slab holds its place while the slab squeezes to the new thickness and the number counts across. A callout such as '14x faster' fades in last, followed by a light sheen. Pass `before` and `after` as value, label and unit, and `title`; `callout` is computed unless you set it. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Time to your first launch video\"",
      description: "Small heading above the numbers.",
    },
    {
      name: "before",
      type: "ThinSlabSide",
      default: "DEFAULT_BEFORE",
      description: "The starting side: value, label and optional unit. Drawn as the thick slab.",
    },
    {
      name: "after",
      type: "ThinSlabSide",
      default: "DEFAULT_AFTER",
      description: "The ending side: value, label and optional unit. The slab squeezes to this.",
    },
    {
      name: "callout",
      type: "string",
      description: "Text shown after the squeeze. Auto-computed from the two values if omitted.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Highlight colour used in the slab and callout.",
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
      default: "\"Inter Tight\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "radius",
      type: "number",
      default: "14",
      description: "Corner radius of the slab, in px at 1280 wide.",
    },
    {
      name: "squeezeDuration",
      type: "number",
      default: "36",
      description: "Frames the slab takes to squeeze to its new thickness.",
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