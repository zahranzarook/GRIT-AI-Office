## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { ShardsToGrid } from "../lib/remocn/remocn/shards-to-grid";

const ShardsToGridScene = () => (
  <ShardsToGrid
    images={["/shots/one.jpg", "/shots/two.jpg", "/shots/three.jpg"]}
    title="Launch v1"
    headline="Every frame, written in code."
  />
);

export const RemotionRoot = () => (
  <Composition
    id="ShardsToGrid"
    component={ShardsToGridScene}
    durationInFrames={288}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Shards of your `images` drift through 3D space, converge and snap into a five-cell grid inside a window with a `title` and `status`. The hero cell writes in the `headline` word by word and the other cells show their `labels`. Pass your own `images`; the defaults are `staticFile` images from the Remocn repo. It ships light and dark through `theme`.

The ground is a live gradients.sh shader (`GshGround`), installed with the component as `@remocn/gsh`. Pick another look with the `ground` preset prop.

<PropsTable title="Props"
  rows={[
    {
      name: "images",
      type: "string[]",
      description: "Image URLs used for the shards and cells. Defaults to repo-only files.",
    },
    {
      name: "title",
      type: "string",
      default: "\"Launch v1\"",
      description: "Title in the window header.",
    },
    {
      name: "status",
      type: "string",
      default: "\"Assembling\"",
      description: "Status text next to the title.",
    },
    {
      name: "headline",
      type: "string",
      default: "\"Every frame, written in code.\"",
      description: "Headline written into the hero cell.",
    },
    {
      name: "labels",
      type: "string[]",
      description: "Captions for the cells, in order.",
    },
    {
      name: "ctaLabel",
      type: "string",
      default: "\"Publish\"",
      description: "Label of the window's primary button.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Color scheme. Ships light and dark.",
    },
    {
      name: "background",
      type: "string",
      description: "Solid background color for the ground.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color of the window highlights.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color of the window title; overrides the theme ink.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark in the window toolbar.",
    },
    {
      name: "blooms",
      type: "string[]",
      description: "Colors for the ground shader. Overrides the preset colors.",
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