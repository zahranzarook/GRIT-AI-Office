## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { HeatTrace } from "../lib/remocn/remocn/heat-trace";

const HeatTraceScene = () => (
  <HeatTrace
    name="remocn"
    tagline="Launch-video scenes for Remotion. Copy, paste, render."
    eyebrow="New"
  />
);

export const RemotionRoot = () => (
  <Composition
    id="HeatTrace"
    component={HeatTraceScene}
    durationInFrames={240}
    fps={60}
    width={1280}
    height={720}
  />
);
```

A heat line is traced along the name in warm-to-cool gradient colours, then the glow cools and the tagline rises word by word, with an optional `eyebrow` above. Pass `name` or your own `logo`, plus `tagline` and `accent`. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Name that the heat line traces; Remocn renders the real logo.",
    },
    {
      name: "logo",
      type: "React.ReactNode",
      description: "Mark set before the name, replacing the default.",
    },
    {
      name: "tagline",
      type: "string",
      default: "\"Launch-video scenes for Remotion. Copy, paste, render.\"",
      description: "Line that rises under the name.",
    },
    {
      name: "eyebrow",
      type: "string",
      default: "\"\"",
      description: "Small line above the name; empty by default.",
    },
    {
      name: "accent",
      type: "string",
      default: "\"#3B5BFD\"",
      description: "Accent colour that tints the heat gradient.",
    },
    {
      name: "ink",
      type: "string",
      description: "Text color; overrides the theme ink.",
    },
    {
      name: "background",
      type: "string",
      description: "Stage fill colour; overrides the theme background.",
    },
    {
      name: "fontFamily",
      type: "string",
      default: "\"Geist\"",
      description: "Typeface for the tagline and eyebrow. Load the font in your project first.",
    },
    {
      name: "pass",
      type: "number",
      default: "56",
      description: "Frames the heat takes to cross the name.",
    },
    {
      name: "stagger",
      type: "number",
      default: "2",
      description: "Frames between tagline words as they rise in.",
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
    {
      name: "theme",
      type: "\"dark\" | \"light\"",
      default: "\"dark\"",
      description: "Dark or light palette and ground.",
    },
  ]}
/>