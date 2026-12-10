## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { TransitLines } from "../lib/remocn/remocn/transit-lines";

const TransitLinesScene = () => (
  <TransitLines
    title="remocn"
    kicker="Next stop"
    accent="#3B5BFD"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="TransitLines"
    component={TransitLinesScene}
    durationInFrames={270}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Coloured line routes draw across a grid, stations pop as the lines pass, and all lines converge on a hub that grows and resolves into `title`, with `kicker` above it. Pass `title`, `kicker` and, to draw your own map, `lines`. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "title",
      type: "string",
      default: "\"remocn\"",
      description: "Name the hub resolves into; Remocn renders the real logo.",
    },
    {
      name: "kicker",
      type: "string",
      default: "\"Next stop\"",
      description: "Small line above the title.",
    },
    {
      name: "lines",
      type: "TransitLine[]",
      default: "DEFAULT_LINES",
      description: "Routes as grid points, with tone, optional stations and labels.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour for the mark and highlights; any CSS colour.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
    {
      name: "stagger",
      type: "number",
      default: "4",
      description: "Frames between one line reaching the hub and the next.",
    },
    {
      name: "draw",
      type: "number",
      default: "38",
      description: "Frames each line takes to draw in.",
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
      default: "\"Instrument Sans\"",
      description: "Typeface for the copy. Load the font in your project first.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Replaces the remocn mark.",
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
      name: "speed",
      type: "number",
      default: "1",
      description: "Playback multiplier for the whole timeline; 1 is normal speed.",
    },
  ]}
/>