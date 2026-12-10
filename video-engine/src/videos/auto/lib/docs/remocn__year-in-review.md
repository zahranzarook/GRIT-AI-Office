## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { YearInReview } from "../lib/remocn/remocn/year-in-review";

const YearInReviewScene = () => (
  <YearInReview
    stats={{ year: "2026", product: "Kitebase", videos: 42, percentile: 3 }}
    device="phone"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="YearInReview"
    component={YearInReviewScene}
    durationInFrames={960}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A phone (or flat card) plays five slides with a chapter rail: your year, videos shipped, top component, builder rank and a share card whose button gets tapped. Override any field of `stats` (year, product, videos, topComponent, runnersUp, percentile, minutes, crew, url) and rename the chapters with `chapters`. It has a single look and no `theme` prop.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "stats",
      type: "Partial<YearInReviewStats>",
      description: "Partial stats to override: year, product, videos, topComponent and more.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color.",
    },
    {
      name: "ink",
      type: "string",
      description: "Color of the chapter titles and progress; overrides the default cream.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid fill in place of the gradient ground; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Hanken Grotesk\"",
      description: "Typeface for the body copy; headlines keep Bricolage Grotesque. Load the font in your project first.",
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
      name: "device",
      type: "\"phone\" | \"card\"",
      default: "\"phone\"",
      description: "Show the story in a phone frame or as a flat card.",
    },
    {
      name: "chapters",
      type: "string[]",
      description: "Five chapter titles shown on the progress rail.",
    },
    {
      name: "rail",
      type: "boolean",
      default: "true",
      description: "Chapter list beside the device; false leaves the device alone.",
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
  ]}
/>