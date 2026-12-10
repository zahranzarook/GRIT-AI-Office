## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { FlutedGlass } from "../lib/remocn/remocn/fluted-glass";

const FlutedGlassScene = () => <FlutedGlass title="In focus." />;

export const RemotionRoot = () => (
  <Composition
    id="FlutedGlass"
    component={FlutedGlassScene}
    durationInFrames={290}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A sheet of vertical glass flutes covers the frame, refracting an orb and the `title` into stretched slivers while the backdrop drifts. The sheet then slides off to the right, leaving the sharp orb and headline. Pass a short `title`. Ships dark and light via `theme`.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"In focus.\"",
      description: "Headline shown beside the orb.",
    },
    {
      name: "fluteWidth",
      type: "number",
      default: "26",
      description: "Width of one flute of the glass, in pixels at 720p.",
    },
    {
      name: "sweep",
      type: "number",
      default: "46",
      description: "Frames the glass takes to slide across the frame.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Color tint on the orb rim.",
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
      default: "\"Fraunces\"",
      description: "Typeface for the title. Load the font in your project first.",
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
      description: "Color scheme. Ships dark and light.",
    },
    {
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback speed multiplier for the whole timeline.",
    },
  ]}
/>