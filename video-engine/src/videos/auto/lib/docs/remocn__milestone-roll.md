## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { MilestoneRoll } from "../lib/remocn/remocn/milestone-roll";

const MilestoneRollScene = () => (
  <MilestoneRoll milestones={[100, 1000, 10000, 50000]} unit="signups" />
);

export const RemotionRoot = () => (
  <Composition
    id="MilestoneRoll"
    component={MilestoneRollScene}
    durationInFrames={360}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A big counter races up to each milestone in turn; every hit flashes, shakes and shrinks the ring behind it. On the last milestone the number becomes a poster with the `unit` in serif italic and a wordmark. Pass ascending `milestones` and a `unit`; it ships dark and light via `theme`. The closing wordmark is the Remocn logo, swap `RemocnLogo` in the copied file.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "milestones",
      type: "number[]",
      default: "[1000, 10000, 100000, 1000000]",
      description: "Milestones the counter races through, ascending. The last is the poster.",
    },
    {
      name: "unit",
      type: "string",
      default: "\"renders\"",
      description: "What is being counted; shown on the poster and in the top label.",
    },
    {
      name: "run",
      type: "number",
      default: "15",
      description: "Frames the counter races to each milestone.",
    },
    {
      name: "hold",
      type: "number",
      default: "14",
      description: "Frames each milestone holds before the next race.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Space Grotesk\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
    {
      name: "accent",
      type: "string",
      description: "Accepted for API consistency; the color comes from the ground.",
    },
  ]}
/>