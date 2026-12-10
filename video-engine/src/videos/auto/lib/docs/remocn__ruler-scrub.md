## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RulerScrub } from "../lib/remocn/remocn/ruler-scrub";

const RulerScrubScene = () => (
  <RulerScrub
    from={2012}
    to={2026}
    label="The year launch videos became code"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="RulerScrub"
    component={RulerScrubScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A ruler fades in and scrubs quickly past its ticks, decelerating with a small settle until the final value sits under the centre mark with a flash. The ruler then drops lower and the value enlarges into a gradient numeral with a label fading in beneath. Pass `from`, `to`, `step`, `format` and `label`. It ships light and dark through the `theme` prop.

<PropsTable title="Props"
  rows={[
    {
      name: "from",
      type: "number",
      default: "2012",
      description: "Value the scrub starts from.",
    },
    {
      name: "to",
      type: "number",
      default: "2026",
      description: "Value the ruler lands on.",
    },
    {
      name: "step",
      type: "number",
      default: "1",
      description: "Value difference between neighbouring ticks.",
    },
    {
      name: "format",
      type: "string | ((value: number) => string)",
      default: "\"{value}\"",
      description: "Template with {value}, or a function, to format each number.",
    },
    {
      name: "label",
      type: "string",
      default: "\"The year launch videos became code\"",
      description: "Line under the final value.",
    },
    {
      name: "scrubLength",
      type: "number",
      default: "70",
      description: "Frames the ruler takes to scrub to the final value.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Colour of the centre marker and lit ticks.",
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
      name: "grain",
      type: "boolean",
      default: "true",
      description: "Film grain over the scene.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier; 1 is the designed pace.",
    },
  ]}
/>