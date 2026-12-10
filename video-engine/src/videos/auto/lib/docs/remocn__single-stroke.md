## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SingleStroke } from "../lib/remocn/remocn/single-stroke";

const SingleStrokeScene = () => (
  <SingleStroke
    value="27"
    unit="Mar"
    label="Demo day. Every team shows a film."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SingleStroke"
    component={SingleStrokeScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A coloured panel slides in and the number is drawn as one continuous stroke with a bright pen tip. As the stroke finishes, the unit text appears on the panel and the label fades in word by word. Pass `value` as digits only, plus `unit` and `label`. It ships light and dark through the `theme` prop; `accent` recolours the panel in dark and the stroke in light.

<PropsTable title="Props"
  rows={[
    {
      name: "value",
      type: "string",
      default: "\"27\"",
      description: "The number to draw. Digits only; other characters are skipped.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"Mar\"",
      description: "Short word on the panel, such as a month abbreviation.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Demo day. Every team shows a film.\"",
      description: "Caption under the unit; words fade in one by one.",
    },
    {
      name: "drawDuration",
      type: "number",
      default: "46",
      description: "Frames the stroke takes to write the number.",
    },
    {
      name: "stagger",
      type: "number",
      default: "3",
      description: "Frames between label words.",
    },
    {
      name: "accent",
      type: "string",
      description: "Overrides the panel colour in dark, or the stroke colour in light.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Overrides the background colour of the stage.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Archivo\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "scale",
      type: "number",
      default: "1",
      description: "Size of the number and of the panel copy, each around its own center; the background and panel stay put.",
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