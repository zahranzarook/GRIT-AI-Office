## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ToggleOn } from "../lib/remocn/remocn/toggle-on";

const ToggleOnScene = () => (
  <ToggleOn
    label="Auto-captions"
    state="On"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ToggleOn"
    component={ToggleOnScene}
    durationInFrames={210}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A big switch presses and flips on, the surrounding stage brightens, and the `label` and `state` words write in beside it. Pass your own `label` and `state` text; it ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "label",
      type: "string",
      default: "\"Auto-captions\"",
      description: "Feature name written in beside the switch.",
    },
    {
      name: "state",
      type: "string",
      default: "\"On\"",
      description: "State word written in after the label, such as On.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "400",
      description: "Weight of the label and state.",
    },
    {
      name: "stagger",
      type: "number",
      default: "8",
      description: "Frames between the label and the state word.",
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
      description: "Color of the switch track when on.",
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