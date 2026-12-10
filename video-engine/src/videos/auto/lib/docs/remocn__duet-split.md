## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { DuetSplit } from "../lib/remocn/remocn/duet-split";

const DuetSplitScene = () => (
  <DuetSplit
    beforeLabel="Before"
    afterLabel="With us"
    rows={[
      { before: "3 weeks", after: "1 day" },
      { before: "$12K", after: "$0" },
    ]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="DuetSplit"
    component={DuetSplitScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Two slabs slide in, labelled by `beforeLabel` and `afterLabel`. The grey side types out wobbly serif values row by row; the after side then pushes in and shows the crisp replacements, and a wordmark rises at the bottom. Pass `rows` as `{ before, after }` pairs; it ships dark and light via `theme`. The closing wordmark is the Remocn logo, swap `RemocnLogo` in the copied file.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "beforeLabel",
      type: "string",
      default: "\"Before\"",
      description: "Label above the grey before side.",
    },
    {
      name: "afterLabel",
      type: "string",
      default: "\"With remocn\"",
      description: "Label above the gradient after side.",
    },
    {
      name: "rows",
      type: "DuetRow[]",
      description: "Paired values, one row each: the old way and the new way.",
    },
    {
      name: "stagger",
      type: "number",
      default: "16",
      description: "Frames between rows.",
    },
    {
      name: "hold",
      type: "number",
      default: "24",
      description: "Frames the last row holds before the after side takes over.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color of the dot beside the after label.",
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
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships dark and light.",
    },
    {
      name: "ground",
      type: "GshPresetId",
      description: "gradients.sh preset id for the animated ground.",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the ground shader parameters.",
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