## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SlopeChart } from "../lib/remocn/remocn/slope-chart";

const SlopeChartScene = () => (
  <SlopeChart
    highlight={{ before: 6, after: 41 }}
    value="6.8×"
    label="more launch videos shipped"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SlopeChart"
    component={SlopeChartScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Grey lines draw between a before and an after axis, then the hero line starts low, climbs steeply with a dot and ring, and the multiplier stat and label land. Pass `lines` for the grey context, `highlight` for the hero line, and `value`, `label`, `beforeLabel` and `afterLabel`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "lines",
      type: "SlopeLine[]",
      default: "DEFAULT_LINES",
      description: "Grey context lines, each with a before and after value.",
    },
    {
      name: "highlight",
      type: "SlopeLine",
      default: "DEFAULT_HIGHLIGHT",
      description: "The hero line with before and after values.",
    },
    {
      name: "value",
      type: "string",
      default: "\"6.8×\"",
      description: "The hero stat that lands, such as 6.8x.",
    },
    {
      name: "label",
      type: "string",
      default: "\"more launch videos shipped\"",
      description: "Line under the hero stat.",
    },
    {
      name: "beforeLabel",
      type: "string",
      default: "\"Before\"",
      description: "Heading over the before axis.",
    },
    {
      name: "afterLabel",
      type: "string",
      default: "\"After\"",
      description: "Heading over the after axis.",
    },
    {
      name: "stagger",
      type: "number",
      default: "4",
      description: "Frames between grey lines as they draw in.",
    },
    {
      name: "climbAt",
      type: "number",
      default: "60",
      description: "Frame the hero line starts to climb; the stat lands as it arrives.",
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