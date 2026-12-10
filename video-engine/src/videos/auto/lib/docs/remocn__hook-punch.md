## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { HookPunch } from "../lib/remocn/remocn/hook-punch";

const HookPunchScene = () => (
  <HookPunch
    stop="Stop"
    scroll="scrolling."
    lead="This video took"
    payoff="1 day."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="HookPunch"
    component={HookPunchScene}
    durationInFrames={210}
    fps={60}
    width={1280}
    height={720}
  />
);
```

"Stop" and a serif italic "scrolling." slam in with a camera kick, a whip zoom wipes the first line away, and a lead-in plus a huge payoff slam in with a shake. Pass `stop`, `scroll`, `lead` and `payoff` to rewrite both beats; it ships dark and light via `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "stop",
      type: "string",
      default: "\"Stop\"",
      description: "First beat, set in the grotesk.",
    },
    {
      name: "scroll",
      type: "string",
      default: "\"scrolling.\"",
      description: "Second word of the first beat, in serif italic.",
    },
    {
      name: "lead",
      type: "string",
      default: "\"This video took\"",
      description: "Lead-in of the second beat.",
    },
    {
      name: "payoff",
      type: "string",
      default: "\"1 day.\"",
      description: "The payoff, slammed huge.",
    },
    {
      name: "hold",
      type: "number",
      default: "30",
      description: "Frames the first beat holds before the whip to the payoff.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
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