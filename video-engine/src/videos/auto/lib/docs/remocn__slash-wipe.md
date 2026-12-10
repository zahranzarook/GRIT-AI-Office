## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SlashWipe } from "../lib/remocn/remocn/slash-wipe";

const SlashWipeScene = () => (
  <SlashWipe sections={[{ title: "captions", sub: "Styles that follow every word." }, { title: "transitions", sub: "Cuts that land on the beat." }]} />
);

export const RemotionRoot = () => (
  <Composition
    id="SlashWipe"
    component={SlashWipeScene}
    durationInFrames={220}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A gradient slash sweeps across the frame and reveals the first title, then another slash wipes in the next, each with a one-line sub. Pass `sections` (title and optional sub) and your own `logo`; it ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "sections",
      type: "SlashSection[]",
      default: "DEFAULT_SECTIONS",
      description: "Titles with optional sub, each revealed by a slash.",
    },
    {
      name: "every",
      type: "number",
      default: "56",
      description: "Frames between one section and the next.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Custom logo node shown in place of the built-in mark.",
    },
    {
      name: "fontWeight",
      type: "number",
      default: "500",
      description: "Weight of the section titles.",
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
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Overrides the theme background colour.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Bricolage Grotesque\"",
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
      description: "Playback multiplier; above 1 plays faster.",
    },
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Colour scheme; ships light and dark.",
    },
  ]}
/>