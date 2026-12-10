## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { AreaCompare } from "../lib/remocn/remocn/area-compare";

const AreaCompareScene = () => (
  <AreaCompare
    label="Bundle size"
    beforeValue={1200}
    afterValue={84}
    unit="KB"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="AreaCompare"
    component={AreaCompareScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Two discs, sized by area, start at the same scale, then the second shrinks to its true ratio while a tag appears and the multiplier settles in large type with the verdict word. Pass `before` and `after` names, `beforeValue` and `afterValue` with a `unit`, and set `shape` to circle or square. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "label",
      type: "string",
      default: "\"Bundle size\"",
      description: "Small heading naming what is measured.",
    },
    {
      name: "before",
      type: "string",
      default: "\"Before\"",
      description: "Name of the original item.",
    },
    {
      name: "after",
      type: "string",
      default: "\"remocn\"",
      description: "Name of the improved item.",
    },
    {
      name: "beforeValue",
      type: "number",
      default: "1200",
      description: "Original measurement.",
    },
    {
      name: "afterValue",
      type: "number",
      default: "84",
      description: "Improved measurement; the ratio sets the multiplier.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"KB\"",
      description: "Unit appended to the values.",
    },
    {
      name: "verdict",
      type: "string",
      default: "\"smaller\"",
      description: "Word after the multiplier, such as smaller.",
    },
    {
      name: "shape",
      type: "\"circle\" | \"square\"",
      default: "\"circle\"",
      description: "Draw the two items as circles or squares.",
    },
    {
      name: "shrink",
      type: "number",
      default: "40",
      description: "Frames the shape takes to shrink to the new value.",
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
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Instrument Serif\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette.",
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
      description: "Playback multiplier.",
    },
  ]}
/>