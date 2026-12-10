## Usage

```tsx
// src/Root.tsx
import { Composition } from "remotion";
import { SpellOut } from "../lib/remocn/remocn/spell-out";

const SpellOutScene = () => (
  <SpellOut
    name="remocn"
    line="Say it once. Remember it."
    speed={1}
  />
);

export const RemotionRoot = () => (
  <Composition
    id="SpellOut"
    component={SpellOutScene}
    durationInFrames={300}
    fps={60}
    width={1280}
    height={720}
  />
);
```

Each letter of `name` drops in with a small impact and a hyphen between, holds spelled out, then closes up into the finished word while `line` rises beneath. Pass `name` and `line`; `speed` retimes it. Ships light and dark.

<PropsTable title="Props"
  rows={[
    {
      name: "name",
      type: "string",
      default: "\"remocn\"",
      description: "Word spelled out letter by letter.",
    },
    {
      name: "line",
      type: "string",
      default: "\"Say it once. Remember it.\"",
      description: "Slogan that rises under the finished word.",
    },
    {
      name: "stagger",
      type: "number",
      default: "8",
      description: "Frames between letters as they drop in.",
    },
    {
      name: "hold",
      type: "number",
      default: "14",
      description: "Frames the spelled-out word holds before the letters close up.",
    },
    {
      name: "accent",
      type: "string",
      description: "Colour of the hyphens between letters.",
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
      default: "\"Nunito\"",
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