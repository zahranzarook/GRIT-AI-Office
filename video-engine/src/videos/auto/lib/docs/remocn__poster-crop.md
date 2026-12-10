## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { PosterCrop } from "../lib/remocn/remocn/poster-crop";

const PosterCropScene = () => (
  <PosterCrop title={"Ship the film,\nnot the deck."} kicker="Acme 3.0" meta="Oct 24, 2026" />
);

export const RemotionRoot = () => (
  <Composition
    id="PosterCrop"
    component={PosterCropScene}
    durationInFrames={280}
    fps={60}
    width={1280}
    height={720}
  />
);
```

The camera pulls out from a tight crop of the headline, line by line, while ruled grid lines and corner labels (kicker, date, note) fade in. Pass `title` (use `\n` for line breaks), `kicker`, `meta`, `note` and your own `logo`; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"Launch films,\\nas code.\"",
      description: "Headline; use \\n for line breaks.",
    },
    {
      name: "kicker",
      type: "string",
      default: "\"remocn 3.0\"",
      description: "Small label above the headline.",
    },
    {
      name: "meta",
      type: "string",
      default: "\"Oct 24, 2026\"",
      description: "Date or secondary label in the corner.",
    },
    {
      name: "note",
      type: "string",
      default: "\"Production-ready motion for launch videos. Install a component, drop in your words, render.\"",
      description: "Short paragraph beneath the headline.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Custom logo node shown in place of the built-in mark.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour (any CSS colour).",
    },
    {
      name: "ink",
      type: "string",
      description: "Color of the kicker and logo; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Background fill; pass \"transparent\" to drop it.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "pull",
      type: "number",
      default: "96",
      description: "Frames the camera takes to pull back from the first letter to the full poster.",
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
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Colour scheme; ships light and dark.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier; above 1 plays faster.",
    },
  ]}
/>