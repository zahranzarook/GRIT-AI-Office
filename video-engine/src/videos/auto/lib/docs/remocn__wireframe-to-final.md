## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { WireframeToFinal } from "../lib/remocn/remocn/wireframe-to-final";

const WireframeToFinalScene = () => (
  <WireframeToFinal
    captions={["Idea", "Product"]}
    measurements={["1440", "900", "288"]}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="WireframeToFinal"
    component={WireframeToFinalScene}
    durationInFrames={450}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A blueprint-style stage draws the outline, dimension lines and gray wireframe blocks of a dashboard, then a light sweep fills it into the finished product UI while the caption swaps from `captions[0]` to `captions[1]`. Pass `src` with a screenshot of your product (a built-in dashboard shows if omitted), `captions` and `measurements`. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "src",
      type: "string",
      description: "Final screenshot; a built-in dashboard shows when omitted",
    },
    {
      name: "theme",
      type: "\"light\" | \"dark\"",
      default: "\"light\"",
      description: "Light or dark palette",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent color for highlights, buttons and progress",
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
      default: "\"IBM Plex Mono\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "sweep",
      type: "number",
      default: "48",
      description: "Frames the diagonal fill takes to sweep across the screen.",
    },
    {
      name: "glow",
      type: "number",
      default: "1",
      description: "Strength of the colour bloom behind the finished screen; 0 turns it off.",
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
      description: "Playback speed multiplier for the whole timeline",
    },
    {
      name: "captions",
      type: "[string, string]",
      default: "[\"Idea\", \"Product\"]",
      description: "Captions before and after the fill; empty strings hide them",
    },
    {
      name: "measurements",
      type: "[string, string, string]",
      default: "[\"1440\", \"900\", \"288\"]",
      description: "Numbers on the measurement lines: width, height, sidebar",
    },
  ]}
/>