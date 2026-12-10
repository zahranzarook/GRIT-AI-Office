## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { CrashZoom } from "../lib/remocn/remocn/crash-zoom";

const CrashZoomScene = () => (
  <CrashZoom tease="Wait for it…" reveal="2 HOURS." tagline="to ship the launch video." />
);

export const RemotionRoot = () => (
  <Composition
    id="CrashZoom"
    component={CrashZoomScene}
    durationInFrames={210}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A serif italic tease fades in (a trailing "…" types in dot by dot), then crash-zooms through a blur with speed lines into a huge solid reveal that lands with a flash and shake, followed by a tagline. Pass `tease`, `reveal` and `tagline` to make it yours; it ships dark and light via `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "tease",
      type: "string",
      default: "\"Wait for it…\"",
      description: "The calm tease in serif italic; a trailing \"…\" types in dot by dot.",
    },
    {
      name: "reveal",
      type: "string",
      default: "\"1 DAY.\"",
      description: "The reveal, slammed huge in solid ink.",
    },
    {
      name: "tagline",
      type: "string",
      default: "\"to make this video.\"",
      description: "Line under the reveal. Empty string hides it.",
    },
    {
      name: "windup",
      type: "number",
      default: "36",
      description: "Frames of the tease before the crash zoom hits.",
    },
    {
      name: "streaks",
      type: "number",
      default: "72",
      description: "Number of speed lines in the crash.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Schibsted Grotesk\"",
      description: "Typeface for the reveal. Load the font in your project first.",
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
      name: "ground",
      type: "GshPresetId",
      description: "gradients.sh preset for the ground. Defaults to ember (dark) or paper mist (light).",
    },
    {
      name: "groundParams",
      type: "Partial<GradientParams>",
      description: "Overrides for the ground shader parameters.",
    },
    {
      name: "accent",
      type: "string",
      description: "Accepted for API consistency; the color comes from the ground.",
    },
  ]}
/>