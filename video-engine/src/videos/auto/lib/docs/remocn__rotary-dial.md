## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { RotaryDial } from "../lib/remocn/remocn/rotary-dial";

const RotaryDialScene = () => (
  <RotaryDial
    from={1}
    to={10}
    unit="×"
    label="Render speed"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="RotaryDial"
    component={RotaryDialScene}
    durationInFrames={250}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A label and value write in, a cursor grabs a metal dial and turns it, and the value counts from `from` to `to` as an arc heats up. The dial clicks into its final detent with a bloom of light. Pass your own `from`, `to`, `unit` and `label`; it ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "from",
      type: "number",
      default: "1",
      description: "Starting value on the dial.",
    },
    {
      name: "to",
      type: "number",
      default: "10",
      description: "Final value the dial lands on.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"×\"",
      description: "Unit shown after the number, such as a multiplication sign.",
    },
    {
      name: "label",
      type: "string",
      default: "\"Render speed\"",
      description: "Caption describing the value.",
    },
    {
      name: "turn",
      type: "number",
      default: "48",
      description: "Frames the knob takes to turn from `from` to `to`.",
    },
    {
      name: "minorTicks",
      type: "number",
      default: "5",
      description: "Minor ticks between labelled steps on the scale.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Space Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the heated arc.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships light and dark.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "Shader preset id for the animated background.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Partial shader parameters that override the ground preset.",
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
  ]}
/>