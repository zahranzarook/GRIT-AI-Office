## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { BassDrop } from "../lib/remocn/remocn/bass-drop";

const BassDropScene = () => (
  <BassDrop
    build="THIS FALL"
    title="REMOCN"
    line="LAUNCH FILMS"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="BassDrop"
    component={BassDropScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A widely tracked `build` line breathes in under rising tension, the frame cuts to silence, then the logo (or your own `title` word) slams in on the hit with a flash and a line cuts in beneath. Pass `build`, and optionally `title` and `line`. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "build",
      type: "string",
      default: "\"THIS FALL\"",
      description: "Tracked line that breathes in during the build-up.",
    },
    {
      name: "title",
      type: "string",
      description: "Word that lands on the hit; the Remocn logo when omitted.",
    },
    {
      name: "line",
      type: "string",
      description: "Line that cuts in under the title; defaults to build, empty hides it.",
    },
    {
      name: "buildLength",
      type: "number",
      default: "66",
      description: "Frames of the build before the cut to black.",
    },
    {
      name: "flash",
      type: "boolean",
      default: "true",
      description: "One frame of light between the silence and the hit.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour for the mark and highlights; any CSS colour.",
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
      default: "\"Instrument Serif\"",
      description: "Typeface for the copy. Load the font in your project first.",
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
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
  ]}
/>